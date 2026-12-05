"""Real-data acceptance; never generates synthetic expression or reports historical scores as new runs."""
import argparse
import hashlib
import json
import time
from pathlib import Path
import httpx

ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--base',default='http://127.0.0.1:8793')
    parser.add_argument('--project',default='acceptance-v3')
    args=parser.parse_args()
    output=ROOT/'reports/agent3'
    output.mkdir(parents=True,exist_ok=True)
    records=[]
    with httpx.Client(base_url=args.base,timeout=120,trust_env=False) as client:
        meta=client.get('/api/v1/datasets/gse45827').json()
        assert meta['status']=='ready','Import the official GSE45827 matrix before real acceptance'
        def submit(label,config):
            body={'goal':label,'project_id':args.project,**config}
            response=client.post('/api/v1/agent/tasks',json=body)
            response.raise_for_status()
            key=response.json()['task_id']
            deadline=time.monotonic()+1200
            revisions=set()
            while time.monotonic()<deadline:
                response=client.get(f'/api/v1/agent/tasks/{key}'); response.raise_for_status(); state=response.json()
                revisions.add(state['revision'])
                if state['status'] in {'completed','failed','budget_exhausted','cancelled'}:
                    break
                time.sleep(.5)
            assert state['status']=='completed',(label,state['status'],state['error'])
            assert state['experiments']
            assert all(c['status']=='completed' for c in state['calls']),[(c['name'],c['error']) for c in state['calls'] if c['status']!='completed']
            evidence_check=[]
            for ref in state['evidence']:
                payload=client.get(f'/api/v1/agent/tasks/{key}/artifacts',params={'path':ref['path']})
                payload.raise_for_status()
                assert hashlib.sha256(payload.content).hexdigest()==ref['sha256']
                evidence_check.append(ref)
            report=client.get(f'/api/v1/agent/tasks/{key}/report'); report.raise_for_status()
            assert all(e['experiment_id'] in report.text for e in state['experiments'])
            (output/f'{label.split(":")[0]}.md').write_text(report.text,encoding='utf-8')
            record={'scenario':label,'task_id':key,'provider':state['provider'],'status':state['status'],
                'mode':state['request']['mode'],'request':state['request'],'target_met':state['evaluation']['target_met'],
                'goal_checks':state['evaluation']['best']['checks'],'tool_calls':len(state['calls']),
                'experiment_count':state['experiment_attempts'],'candidate_count':len(state['experiments']),
                'used_fits':state['used_fits'],'runtime_seconds':state['elapsed_seconds'],
                'experiments':state['experiments'],'decisions':state['decisions'],
                'robustness':[c['output'] for c in state['calls'] if c['name']=='evaluate_robustness'],
                'evidence':evidence_check,'observed_revisions':len(revisions),'artifact_sha256_verified':True}
            records.append(record)
            (output/'acceptance.json').write_text(json.dumps({'source':'new runs on imported official expression matrices',
                'llm_live_tested':False,'llm_limitation':'No model endpoint or credentials configured; adaptive policy is explicitly labelled',
                'dataset':{k:meta[k] for k in ['dataset_id','version','samples','features','matrix_sha256','samples_sha256']},
                'records':records},ensure_ascii=False,indent=2),encoding='utf-8')
            print(json.dumps({k:record[k] for k in ['scenario','task_id','target_met','experiment_count','runtime_seconds']},ensure_ascii=False),flush=True)
            return state
        common={'dataset_id':'gse45827','constraints':{'max_features':20,'max_experiments':3,'max_seconds':1000,'target_macro_f1':.85}}
        submit('scenario1:自主选择数据集并建立分类实验',{'constraints':{'max_features':20,'max_experiments':1,'target_macro_f1':.85}})
        compare=submit('scenario2:指定特征预算比较筛选方法',{**common,'mode':'fixed','methods':['anova','srg_v2','mrmr']})
        assert {e['configuration']['selection'] for e in compare['experiments']}=={'anova','srg_v2','mrmr'}
        dynamic=submit('scenario3:根据性能与稳定性调整计划',{**common,'methods':['anova','srg_v2','mrmr'],
            'constraints':{'max_features':20,'max_experiments':3,'max_seconds':1000,'target_macro_f1':.85,'min_stability':.25}})
        assert any('性能已达到' in d or '根据已测' in d for d in dynamic['decisions'])
        robust=submit('scenario4:噪声与缺失扰动比较',{**common,'mode':'fixed','methods':['anova','srg_v2'],
            'constraints':{'max_features':20,'max_experiments':2,'max_seconds':1000,'target_macro_f1':.85,'max_robustness_drop':.2}})
        assert sum(c['name']=='evaluate_robustness' for c in robust['calls'])==2
        # Same-session follow-up must cite/reuse existing versioned evidence.
        response=client.post(f"/api/v1/agent/tasks/{robust['task_id']}/messages",json={'content':'基于已完成实验生成包含真实证据引用的科研报告'})
        response.raise_for_status(); follow=response.json()
        while True:
            state=client.get(f"/api/v1/agent/tasks/{follow['task_id']}").json()
            if state['status'] in {'completed','failed','budget_exhausted','cancelled'}: break
            time.sleep(.5)
        assert state['status']=='completed',state['error']
        assert state['session_id']==robust['session_id'] and state['experiment_attempts']==0
        assert all(e['reused'] for e in state['experiments'])
        submit('scenario5:引用历史实验生成科研报告',{**common,'mode':'fixed','methods':['anova','srg_v2']})
        fixed=submit('baseline_fixed:固定工作流对照',{**common,'project_id':args.project+'-fixed','mode':'fixed','methods':['anova','variance','srg_v2']})
        adaptive=submit('baseline_adaptive:动态策略对照',{**common,'project_id':args.project+'-adaptive','methods':['anova','variance','srg_v2']})
        replay=submit('reproduction:同数据版本配置复用',{**common,'project_id':args.project+'-adaptive','methods':['anova','variance','srg_v2']})
        assert replay['experiment_attempts']==0
        def signature(s):
            return [(e['experiment_id'],[(r['macro_f1'],r['jaccard_mean']) for r in e['results']]) for e in s['experiments']]
        assert signature(replay)==signature(adaptive)
        summary={'task_completion_rate':sum(r['status']=='completed' for r in records)/len(records),
            'goal_achievement_rate':sum(r['target_met'] for r in records)/len(records),'reproduction_exact':True,
            'followup_task_id':follow['task_id'],'followup_zero_new_experiments':True,
            'comparison_scope':'one matched fixed/adaptive task pair; descriptive engineering acceptance, not statistical evidence of LLM superiority'}
        (output/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
        # Fresh independent rerun instead of only cache replay; scores and split hashes must reproduce.
        independent=submit('independent_rerun:相同配置重新执行',{**common,'project_id':args.project+'-rerun','methods':['anova','variance','srg_v2']})
        metrics=lambda s:[(e['configuration'],e['split_sha256'],[(r['macro_f1'],r['jaccard_mean'],r['mean_abs_correlation']) for r in e['results']]) for e in s['experiments']]
        assert metrics(independent)==metrics(adaptive)
        summary['independent_rerun_exact_metrics']=True
        (output/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':
    main()
