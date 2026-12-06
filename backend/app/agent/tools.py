"""Explicit tool contracts; all expensive computation uses the existing supervised worker."""
import time
from uuid import uuid4
from backend.app.lab_config import read_json, atomic_json
from backend.app.platform2.models import Models
from backend.app.services.lab_jobs import TaskConflict
from . import schemas as S
from .memory import now

TOOL_SPECS = {
 'list_datasets':(S.Empty,'列出真实数据集及导入状态'),
 'inspect_dataset':(S.DatasetArgs,'读取版本、来源、标签和验证协议'),
 'import_dataset':(S.ImportArgs,'通过已有适配器导入本地官方数据或下载 GEO 矩阵'),
 'analyze_data_quality':(S.DatasetArgs,'核验表达矩阵摘要并返回真实质量统计'),
 'analyze_gene_expression':(S.DatasetArgs,'生成开发集高方差表达热图，仅用于探索'),
 'select_features':(S.SelectArgs,'执行开发集探索性选择；验证性能应使用 create_experiment'),
 'create_experiment':(S.ExperimentArgs,'创建并等待真实开发集CV实验；参数受任务预算和固定数据版本约束'),
 'get_experiment_status':(S.TaskArgs,'读取真实实验任务状态'),
 'get_experiment_results':(S.TaskArgs,'读取已完成实验的真实结果及工件'),
 'compare_experiments':(S.CompareArgs,'比较同数据版本、同CV协议的实验'),
 'analyze_feature_stability':(S.TaskArgs,'返回CV训练折名单频率与Jaccard；折相关，描述性统计'),
 'analyze_feature_redundancy':(S.TaskArgs,'读取各CV训练折选中特征平均绝对Pearson相关'),
 'evaluate_robustness':(S.RobustnessArgs,'相同CV折重新拟合并执行验证侧噪声与缺失扰动'),
 'list_registered_models':(S.Empty,'读取可信注册模型'),
 'predict_sample':(S.PredictArgs,'用可信模型预测同尺度完整特征的单样本CSV'),
 'search_research_archive':(S.SearchArgs,'搜索当前项目历史任务与开发实验'),
 'generate_research_report':(S.Empty,'生成带真实实验与工件摘要引用的Markdown报告'),
 'export_research_artifacts':(S.Empty,'导出绑定工件和SHA-256清单ZIP'),
}

class ToolRegistry:
    def descriptions(self):
        return [{'name':n,'description':desc,'parameters':model.model_json_schema()} for n,(model,desc) in TOOL_SPECS.items()]

    def validate(self,name,args):
        if name not in TOOL_SPECS:
            raise ValueError('未知工具')
        return TOOL_SPECS[name][0].model_validate(args).model_dump()

class ToolExecutor:
    def __init__(self, service):
        self.service=service
        self.memory=service.memory
        self.datasets=service.datasets
        self.jobs=service.jobs
        self.evidence=service.evidence
        self.registry=ToolRegistry()

    def result(self,key):
        state=self.jobs.get(key)
        if state['status']!='completed':
            raise ValueError('实验未完成')
        return read_json(self.jobs.directory(key)/'results.json')

    def summary(self,key):
        r=self.result(key)
        if 'results' not in r:
            return r
        return {'experiment_id':key,'dataset_id':r['dataset_id'],'dataset_version':r['dataset_version'],
                'configuration':r['configuration'],'split_sha256':r['split_sha256'],
                'results':[dict(algorithm=x['algorithm'],macro_f1=x['metrics']['macro_f1']['mean'],
                    macro_f1_std=x['metrics']['macro_f1']['std'],n_features=x['n_features'],jaccard_mean=x['jaccard_mean'],
                    mean_abs_correlation=x.get('mean_abs_correlation'),fit_seconds=x['fit_seconds'],model_id=x['model_id']) for x in r['results']]}

    def wait(self,key,experiment_id):
        while True:
            self.service.check(key)
            state=self.jobs.get(experiment_id)
            self.memory.patch(key,'experiment_progress',current_experiment={'experiment_id':experiment_id,'status':state['status'],
                              'progress':state['progress'],'stage':state['current_stage'],'folds':state.get('folds',[])})
            if state['status'] in {'completed','failed','cancelled'}:
                # Monitor holds the shared OS lock briefly after terminal publication.
                while experiment_id in self.jobs.processes:
                    self.service.check(key)
                    time.sleep(.05)
                if state['status']!='completed':
                    raise ValueError(state.get('error') or f"实验状态：{state['status']}")
                return self.result(experiment_id)
            time.sleep(.5)

    def bind(self,key,paths):
        def change(s):
            for ref in paths:
                s['evidence']=[e for e in s['evidence'] if e['path']!=ref['path']]
                s['evidence'].append(ref)
        self.memory.update(key,'evidence',change)

    def check_source(self,key,experiment_id):
        s=self.memory.get(key)
        r=self.result(experiment_id)
        if r.get('dataset_id')!=s['dataset_id'] or r.get('dataset_version')!=s['dataset_version']:
            raise ValueError('引用实验必须匹配任务数据集版本')
        return r

    def invoke(self,key,name,arguments):
        self.service.check(key)
        state=self.memory.get(key)
        if len(state['calls'])>=state['request']['constraints']['max_tool_calls']:
            from .orchestrator import BudgetExceeded
            raise BudgetExceeded('工具调用预算已用尽')
        call_id=uuid4().hex
        row={'call_id':call_id,'name':name,'arguments':arguments,'status':'running','started_at':now(),
             'elapsed_seconds':0.,'experiment_id':None,'artifacts':[],'output':None,'error':None}
        self.memory.update(key,'tool_started',lambda s:s['calls'].append(row))
        started=time.monotonic()
        try:
            args=self.registry.validate(name,arguments)
            output=self.execute(key,name,args,call_id)
            refs=[]
            for exp in [output.get('experiment_id'),output.get('analysis_id')]:
                if exp:
                    refs+=self.evidence.artifacts(exp)
            folder=self.memory.root/'artifacts'/key
            folder.mkdir(parents=True,exist_ok=True)
            path=folder/f'{call_id}.json'
            atomic_json(path,output)
            refs.append(self.evidence.reference(path,output.get('experiment_id')))
            self.bind(key,refs)
            def finish(s):
                call=next(c for c in s['calls'] if c['call_id']==call_id)
                call.update(status='completed',output=output,artifacts=refs,experiment_id=output.get('experiment_id'),elapsed_seconds=time.monotonic()-started)
            self.memory.update(key,'tool_completed',finish)
            return output
        except Exception as exc:
            def fail(s):
                call=next(c for c in s['calls'] if c['call_id']==call_id)
                call.update(status='failed',error=str(exc),elapsed_seconds=time.monotonic()-started)
            self.memory.update(key,'tool_failed',fail)
            raise

    def execute(self,key,name,args,call_id):
        s=self.memory.get(key)
        req=s['request']; budget=req['constraints']
        if 'dataset_id' in args and s['dataset_id'] and args['dataset_id']!=s['dataset_id']:
            raise ValueError('任务固定数据集，切换数据集请创建新任务')
        if 'k' in args and args['k']>budget['max_features']:
            raise ValueError('特征数超过任务预算')
        if name=='list_datasets':
            return {'items':self.datasets.list()}
        if name=='inspect_dataset':
            meta=self.datasets.info(args['dataset_id'])
            if s['dataset_version'] and meta['version']!=s['dataset_version']:
                raise ValueError('数据版本已变化，请创建新任务')
            self.memory.patch(key,dataset_id=args['dataset_id'],dataset_version=meta['version'])
            return meta
        if name=='import_dataset':
            task=self.jobs.start({'kind':'import',**args})
            self._attach(key,call_id,task['task_id'])
            out=self.wait(key,task['task_id'])
            self.memory.patch(key,dataset_id=args['dataset_id'],dataset_version=out['dataset']['version'])
            return {'experiment_id':task['task_id'],**out}
        if name=='analyze_data_quality':
            data=self.datasets.load(args['dataset_id'],s['dataset_version'])
            return {'dataset_id':args['dataset_id'],'version':data.metadata['version'],'quality':data.metadata['quality'],
                    'provenance':data.metadata['provenance'],'matrix_sha256':data.metadata['matrix_sha256']}
        if name=='analyze_gene_expression':
            if self.datasets.info(args['dataset_id'])['version']!=s['dataset_version']:
                raise ValueError('数据版本已变化')
            return self.datasets.summary(args['dataset_id'])
        if name=='create_experiment':
            if args['selection'] not in req['methods'] or not set(args['algorithms']).issubset(req['algorithms']):
                raise ValueError('实验方法和分类器必须来自任务指定的候选集合')
            if args['folds']!=req['folds'] or args['seed']!=req['seed'] or args['repeats']!=1:
                raise ValueError('自动搜索必须使用同一折数、种子与单次CV重复协议')
            meta=self.datasets.load(args['dataset_id'],s['dataset_version']).metadata
            fp=self.evidence.fingerprint(args,meta)
            # Cache is project-scoped, completed-only, validates model and data artifacts.
            for old in self.memory.list(req['project_id']):
                for exp in old['experiments']:
                    if exp.get('fingerprint')==fp:
                        try:
                            for ref in old['evidence']:
                                if ref.get('experiment_id')==exp['experiment_id']:
                                    self.evidence.resolve(old['task_id'],ref['path'])
                            out=self.summary(exp['experiment_id'])
                            for model in out['results']:
                                Models(self.jobs.project).get(model['model_id'])
                            self.bind(key,self.evidence.artifacts(exp['experiment_id']))
                            out.update(reused=True,fingerprint=fp)
                            self._remember(key,out)
                            return out
                        except (OSError,ValueError,KeyError):
                            continue
            if s['experiment_attempts']>=budget['max_experiments']:
                raise ValueError('实验次数预算已用尽')
            self.service.reserve_fits(key,(args['folds']+1)*len(args['algorithms']))
            self.memory.update(key,'experiment_reserved',lambda v:v.update(experiment_attempts=v['experiment_attempts']+1))
            task=self.jobs.start({'kind':'experiment','agent':True,'dataset_id':args['dataset_id'],
                                  'dataset_version':s['dataset_version'],'experiment_config':args})
            self._attach(key,call_id,task['task_id'])
            self.wait(key,task['task_id'])
            out=self.summary(task['task_id']); out.update(reused=False,fingerprint=fp)
            self._remember(key,out)
            return out
        if name in {'get_experiment_status','get_experiment_results','analyze_feature_stability','analyze_feature_redundancy','evaluate_robustness'}:
            exp=args['experiment_id']
            if name=='get_experiment_status':
                return {'experiment_id':exp,**self.jobs.get(exp)}
            result=self.check_source(key,exp)
            if name=='get_experiment_results':
                out=self.summary(exp)
                self.bind(key,self.evidence.artifacts(exp))
                self._remember(key,out)
                return out
            if name=='analyze_feature_stability':
                return {'experiment_id':exp,'items':[{'algorithm':r['algorithm'],'jaccard_mean':r['jaccard_mean'],
                        'selection_frequency':r['selection_frequency']} for r in result['results']]}
            if name=='analyze_feature_redundancy':
                return {'experiment_id':exp,'items':[{'algorithm':r['algorithm'],'mean_abs_correlation':r.get('mean_abs_correlation')} for r in result['results']],
                        'scope':'各CV训练折选中特征的平均绝对Pearson相关，再按折取均值'}
            if any(not 0<v<=1 for v in args['strengths']):
                raise ValueError('扰动强度必须在(0,1]')
            self.service.reserve_fits(key,len(result['results'])*result['configuration']['folds']*result['configuration']['repeats'])
            task=self.jobs.start({'kind':'agent_analysis','analysis':name,'dataset_id':s['dataset_id'],
                                  'dataset_version':s['dataset_version'],**args})
            self._attach(key,call_id,task['task_id'])
            out=self.wait(key,task['task_id']); out['analysis_id']=task['task_id']
            return out
        if name=='select_features':
            self.service.reserve_fits(key,1)
            task=self.jobs.start({'kind':'agent_analysis','analysis':name,'dataset_version':s['dataset_version'],**args})
            self._attach(key,call_id,task['task_id'])
            return {'analysis_id':task['task_id'],**self.wait(key,task['task_id'])}
        if name=='compare_experiments':
            results=[self.check_source(key,x) for x in args['experiment_ids']]
            if len({r['split_sha256'] for r in results})!=1:
                raise ValueError('比较必须使用相同开发划分')
            return {'items':[self.summary(x) for x in args['experiment_ids']]}
        if name=='list_registered_models':
            return {'items':Models(self.jobs.project).list(s['dataset_id'])}
        if name=='predict_sample':
            return Models(self.jobs.project).predict(args['model_id'],args['dataset_id'],args['csv'].encode())
        if name=='search_research_archive':
            q=args['query'].lower()
            return {'items':[{'task_id':t['task_id'],'goal':t['request']['goal'],'status':t['status'],'experiments':t['experiments']}
                             for t in self.memory.list(req['project_id']) if q in (t['request']['goal']+str(t['dataset_id'])).lower()][:20]}
        if name=='generate_research_report':
            self.memory.patch(key,evaluation=self.service.evaluator.evaluate(s))
            path=self.service.reports.generate(key)
            ref=self.evidence.reference(path)
            self.bind(key,[ref]); self.memory.patch(key,report=ref['path'])
            return {'report':ref['path'],'artifact':ref}
        if name=='export_research_artifacts':
            path=self.service.reports.export(key); ref=self.evidence.reference(path)
            self.bind(key,[ref])
            return {'archive':ref['path'],'artifact':ref}
        raise ValueError('工具未实现')

    def _attach(self,key,call_id,experiment_id):
        def change(s):
            next(c for c in s['calls'] if c['call_id']==call_id)['experiment_id']=experiment_id
        self.memory.update(key,'experiment_started',change)

    def _remember(self,key,out):
        def change(s):
            if not any(e['experiment_id']==out['experiment_id'] for e in s['experiments']):
                s['experiments'].append(out)
        self.memory.update(key,'experiment_result',change)
