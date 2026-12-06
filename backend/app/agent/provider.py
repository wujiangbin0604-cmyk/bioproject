"""Configurable OpenAI-compatible chat/tool streaming; credentials never enter research memory."""
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from .settings import agent_settings

class OpenAICompatibleProvider:
    name='openai-compatible'

    def __init__(self, project=None):
        settings=agent_settings(project)
        self.model=settings['GENESCOPE_AGENT_MODEL']
        self.base=settings['GENESCOPE_AGENT_BASE_URL'].rstrip('/')
        self.key=settings['GENESCOPE_AGENT_API_KEY']
        self.thinking=settings['GENESCOPE_AGENT_THINKING']
        self.last_usage=None
        self.last_response_model=None
        self.last_proposed_tools=[]
        if self.thinking not in {'','enabled','disabled'}:
            raise ValueError('GENESCOPE_AGENT_THINKING 只支持 enabled/disabled 或留空')
        if not self.model:
            raise ValueError('请设置 GENESCOPE_AGENT_MODEL；离线验收可显式使用 GENESCOPE_AGENT_PROVIDER=adaptive')
        if not self.base.startswith(('https://','http://127.0.0.1:','http://localhost:')):
            raise ValueError('模型地址需为 HTTPS 或本机 HTTP')

    def decide(self,state,tools,history,on_text,timeout):
        self.last_usage=None
        self.last_response_model=None
        self.last_proposed_tools=[]
        guidance=state.get('search_guidance')
        if guidance:
            tools=json.loads(json.dumps(tools))
            tools=[t for t in tools if t['name'] in guidance['allowed_tools']]
            for tool in tools:
                if tool['name']=='create_experiment':
                    props=tool['parameters']['properties']; suggestions=guidance['suggestions']
                    for name in ['selection','k','seed','folds']:
                        props[name]['enum']=list(dict.fromkeys(s['arguments'][name] for s in suggestions))
                        props[name]['default']=props[name]['enum'][0]
                    props['algorithms']['items']['enum']=state['request']['algorithms']
        observations=[{'name':c['name'],'arguments':c['arguments'],'status':c['status'],
                       'output':c['output'],'error':c['error']} for c in state['calls'][-10:]]
        # Heatmaps / feature frequencies stay in local evidence; send compact summaries to the provider.
        for o in observations:
            if o['name'] in {'analyze_gene_expression','analyze_feature_stability','search_research_archive'}:
                o['output']={'notice':'完整输出已保存在本地证据中'}
        completed=[c['name'] for c in state['calls'] if c['status']=='completed']
        required=[]
        minimum=state['request'].get('constraints',{}).get('min_candidates',1)
        if len(state.get('experiments',[]))<minimum:
            required.append(f"需要至少{minimum}个实际完成的候选，目前{len(state.get('experiments',[]))}个")
        if not state.get('report'):
            required.append('调用generate_research_report生成报告')
        if 'export_research_artifacts' not in completed:
            required.append('调用export_research_artifacts导出工件')
        prompt={'request':state['request'],'dataset_id':state['dataset_id'],'dataset_version':state['dataset_version'],
                'evaluation':state['evaluation'],'experiment_attempts':state['experiment_attempts'],
                'used_fits':state['used_fits'],'elapsed_seconds':state['elapsed_seconds'],'observations':observations,
                'completed_tools':completed,'remaining_requirements':required}
        if guidance:
            prompt.update(search_guidance=guidance,planning_feedback=state.get('planning_feedback'))
            required=[] if guidance['finish_allowed'] else [guidance['reason']]
        messages=[{'role':'system','content':
            '你是GeneScope科研规划器。用函数工具执行真实科研，每轮只选择一个工具。所有数值以工具返回为准。'
            '先列出并检查数据集、质量。只在开发集内相同seed/folds/repeats=1比较，禁止读取保留集。'
            '全部指标合格后探索更少特征；稳定性或冗余待改善时优先比较建议的方法；按search_guidance选择当前实验。'
            '任务约束和工具参数是硬边界。不得执行代码、任意路径或网络工具。'
            '最终调用generate_research_report，然后export_research_artifacts；完成后返回简短决策摘要。'
            '每次只给可公开的决策摘要，不给内部思维过程。先前失败工具需要更改参数，不能无限重试。'}]
        messages[0]['content']+='每轮只执行首个工具提议，其余提议尚未执行。以实际工具返回和remaining_requirements为准，逐项完成。'
        messages += [{'role':h['role'],'content':h['content']} for h in history[-8:]]
        messages.append({'role':'user','content':json.dumps(prompt,ensure_ascii=False)})
        force_tools=bool(required) and self.thinking!='enabled' and ('api.deepseek.com' not in self.base or self.thinking=='disabled')
        payload={'model':self.model,'messages':messages,
                 'tool_choice':'required' if force_tools else 'auto','parallel_tool_calls':False,'stream':True,'max_tokens':1500,
                 'stream_options':{'include_usage':True}}
        if tools:
            payload['tools']=[{'type':'function','function':t} for t in tools]
        elif guidance:
            payload.pop('tool_choice',None)
        else:
            payload['tools']=[]
        if self.thinking:
            payload['thinking']={'type':self.thinking}
        headers={'Content-Type':'application/json','Accept':'text/event-stream'}
        if self.key:
            headers['Authorization']='Bearer '+self.key
        request=Request(self.base+'/chat/completions',data=json.dumps(payload).encode(),headers=headers)
        calls={}; content=[]
        try:
            with urlopen(request,timeout=max(1,min(60,timeout))) as response:
                for raw in response:
                    if not raw.startswith(b'data:'):
                        continue
                    data=raw[5:].strip()
                    if data==b'[DONE]':
                        break
                    obj=json.loads(data)
                    if obj.get('usage') is not None:
                        self.last_usage=obj['usage']
                    if obj.get('model'):
                        self.last_response_model=obj['model']
                    delta=(obj.get('choices') or [{}])[0].get('delta',{})
                    if delta.get('content'):
                        content.append(delta['content']); on_text(delta['content'])
                    for item in delta.get('tool_calls',[]):
                        entry=calls.setdefault(item['index'],{'name':'','arguments':''})
                        fun=item.get('function',{})
                        entry['name']+=fun.get('name',''); entry['arguments']+=fun.get('arguments','')
        except HTTPError as exc:
            raise ValueError(f'模型服务返回 HTTP {exc.code}，请检查模型、密钥与服务地址') from None
        except (URLError,TimeoutError,OSError) as exc:
            raise ValueError(f'模型服务连接失败：{type(exc).__name__}') from None
        self.last_proposed_tools=[calls[index]['name'] for index in sorted(calls)]
        if calls:
            # Some compatible services emit several proposals despite parallel_tool_calls=False.
            # Execute only the first: remaining proposals are replanned after its real observation.
            c=calls[min(calls)]
            return {'name':c['name'],'arguments':json.loads(c['arguments'] or '{}'),'reason':''.join(content) or '根据工具结果继续实验计划'}
        return {'name':None,'arguments':{},'reason':''.join(content)}

def configured_provider(project=None):
    mode=agent_settings(project)['GENESCOPE_AGENT_PROVIDER']
    if mode=='adaptive':
        return None
    if mode=='openai':
        return OpenAICompatibleProvider(project)
    raise ValueError('GENESCOPE_AGENT_PROVIDER 只支持 openai/adaptive')
