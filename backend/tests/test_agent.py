import hashlib
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
import numpy as np
import pytest
from fastapi.testclient import TestClient
from sklearn.datasets import load_iris
from backend.app.main import create_app
from backend.app.agent.schemas import ResearchRequest, AgentExperimentConfig
from backend.app.agent.provider import OpenAICompatibleProvider
from backend.app.agent.evaluator import ResultEvaluator
from backend.app.agent.memory import ResearchMemory
from backend.app.agent.orchestrator import BudgetExceeded
from backend.app.agent.tools import ToolRegistry
from backend.app.platform2.data import Datasets, digest
from backend.app.platform2.engine import pipeline

def fixture(root):
    iris=load_iris()
    data=Datasets(root)
    data.save(data.definition('gse4290'),iris.data,[str(y) for y in iris.target],
              [f'iris_{i}' for i in range(150)],list(iris.feature_names),None,
              {'source_sha256':'measured-iris-test-only','source':'sklearn measured iris; not GEO/bioinformatics acceptance'},[])

def wait(service,key,timeout=120):
    deadline=time.monotonic()+timeout
    while key in service.threads and time.monotonic()<deadline:
        time.sleep(.1)
    assert key not in service.threads,'agent timeout'
    return service.memory.get(key)

def test_registry_exact_tools_and_argument_boundaries():
    registry=ToolRegistry()
    assert len(registry.descriptions())==18
    for name,args in [('list_datasets',{'code':'x'}),('inspect_dataset',{'dataset_id':'../secret'}),
                      ('create_experiment',{'dataset_id':'gse4290','k':501}),('predict_sample',{'model_id':'../x','dataset_id':'gse4290','csv':'a\n1'})]:
        with pytest.raises(ValueError):
            registry.validate(name,args)

@pytest.mark.parametrize('method',['anova','variance','coefficient','srg','srg_v2','mrmr'])
def test_new_selectors_real_fit_training_only(method):
    iris=load_iris(); cfg=AgentExperimentConfig(dataset_id='gse4290',selection=method,k=2)
    fitted=pipeline(cfg,'linear_svc').fit(iris.data[:120],iris.target[:120])
    assert fitted.named_steps['select'].n_samples_seen_==120
    assert fitted.named_steps['select'].get_support().sum()==2
    assert len(fitted.predict(iris.data[120:]))==30

def test_end_to_end_adaptation_reports_cache_and_artifact_integrity(tmp_path,monkeypatch):
    # The measured iris fixture tests orchestration; admission is covered independently.
    monkeypatch.setattr('backend.app.platform2.jobs.available_memory_bytes',lambda:2*1024**3)
    monkeypatch.setenv('GENESCOPE_AGENT_PROVIDER','adaptive'); fixture(tmp_path)
    with TestClient(create_app(tmp_path),client=('127.0.0.1',123)) as client:
        body={'goal':'建立分类实验','dataset_id':'gse4290','methods':['anova','variance'],
              'constraints':{'max_features':4,'max_experiments':2,'target_macro_f1':.5,'max_robustness_drop':1,'max_seconds':120}}
        response=client.post('/api/v1/agent/tasks',json=body)
        assert response.status_code==202,response.text
        key=response.json()['task_id']; svc=client.app.state.agent
        s=wait(svc,key)
        assert s['status']=='completed',s['error']
        assert len(s['experiments'])==2
        assert [e['configuration']['k'] for e in s['experiments']]==[4,2]
        assert any(c['name']=='evaluate_robustness' and c['status']=='completed' for c in s['calls'])
        for call in s['calls']:
            if call['name']=='evaluate_robustness':
                source=json.loads((tmp_path/'experiment_runs'/call['output']['experiment_id']/'folds.json').read_text(encoding='utf-8'))
                for fold in call['output']['folds']:
                    original=next(f for f in source if f['algorithm']==fold['algorithm'] and f['repeat']==fold['repeat'] and f['fold']==fold['fold'])
                    assert fold['clean_macro_f1']==original['macro_f1']
        assert s['evaluation']['target_met']
        report=client.get(f'/api/v1/agent/tasks/{key}/report')
        assert report.status_code==200 and key in report.text and s['experiments'][0]['experiment_id'] in report.text
        for section in ('Research Objective', 'Data and Methods', 'Experimental Configuration', 'Results', 'Discussion', 'Limitations', 'Conclusion', 'Reproducibility'):
            assert f'## {section}' in report.text
        assert 'SHA-256' in report.text
        for e in s['evidence']:
            assert digest(tmp_path/e['path'])==e['sha256']
        with client.stream('GET',f'/api/v1/agent/tasks/{key}/events') as stream:
            content=''.join(stream.iter_text())
            assert 'event: snapshot' in content and 'research_event' in content
        bad=client.get(f'/api/v1/agent/tasks/{key}/artifacts',params={'path':'../config.py'})
        assert bad.status_code==404
        second=client.post('/api/v1/agent/tasks',json=body).json()
        reused=wait(svc,second['task_id'])
        assert all(e['reused'] for e in reused['experiments'])
        assert reused['experiment_attempts']==0
        follow=client.post(f'/api/v1/agent/tasks/{key}/messages',json={'content':'比较之前结果并生成报告'})
        assert follow.status_code==202
        assert follow.json()['session_id']==s['session_id']
        wait(svc,follow.json()['task_id'])
        # Tampering is rejected at download, not silently presented as evidence.
        ref=s['evidence'][0]; (tmp_path/ref['path']).write_text('{}',encoding='utf-8')
        assert client.get(f'/api/v1/agent/tasks/{key}/artifacts',params={'path':ref['path']}).status_code==409

def test_lifecycle_and_compute_budget(tmp_path,monkeypatch):
    monkeypatch.setattr('backend.app.platform2.jobs.available_memory_bytes',lambda:2*1024**3)
    monkeypatch.setenv('GENESCOPE_AGENT_PROVIDER','adaptive'); fixture(tmp_path)
    app=create_app(tmp_path); svc=app.state.agent
    s=svc.create(ResearchRequest(goal='执行实验',dataset_id='gse4290',constraints={'max_features':2,'max_fits':3}))
    done=wait(svc,s['task_id'])
    assert done['status']=='budget_exhausted'
    assert done['used_fits']==0 and done['report']
    s=svc.create(ResearchRequest(goal='暂停后恢复',dataset_id='gse4290',constraints={'max_features':2,'max_experiments':2}))
    svc.control(s['task_id'],'pause')
    paused=wait(svc,s['task_id'])
    assert paused['status']=='paused'
    svc.resume(s['task_id'])
    finished=wait(svc,s['task_id'])
    assert finished['status']=='completed',finished['error']
    s=svc.create(ResearchRequest(goal='取消实验',dataset_id='gse4290',constraints={'max_features':2}))
    svc.control(s['task_id'],'cancel')
    assert wait(svc,s['task_id'])['status']=='cancelled'
    svc.shutdown(); app.state.platform_jobs.shutdown()

def test_api_security_pending_and_validation(tmp_path,monkeypatch):
    monkeypatch.setenv('GENESCOPE_AGENT_PROVIDER','adaptive')
    with TestClient(create_app(tmp_path),client=('127.0.0.1',123)) as client:
        assert client.post('/api/v1/agent/tasks',json={'goal':'abc','code':'bad'}).status_code==422
        assert client.post('/api/v1/agent/tasks',json={'goal':'abc'},headers={'origin':'https://evil.test'}).status_code==403
        assert client.get('/api/v1/agent/tasks/missing').status_code==404
        s=client.post('/api/v1/agent/tasks',json={'goal':'自行研究'}).json()
        assert wait(client.app.state.agent,s['task_id'])['status']=='failed'

def test_memory_migration_restart_and_project_scope(tmp_path):
    m=ResearchMemory(tmp_path/'research_memory')
    s=m.create(ResearchRequest(goal='历史实验',project_id='p1'))
    assert ResearchMemory(m.root).get(s['task_id'])['request']['goal']=='历史实验'
    assert len(m.list('p1'))==1 and not m.list('p2')
    with pytest.raises(ValueError):
        m.create(ResearchRequest(goal='其他项目',project_id='p2',session_id=s['session_id']))

def test_natural_language_understanding_tightens_only_relevant_budgets():
    from backend.app.agent.planner import understand
    r=understand(ResearchRequest(goal='GSE45827最多3次实验，20个特征，比较ANOVA和mRMR，稳定性至少0.4，冗余不超过0.6'))
    assert r.dataset_id=='gse45827' and r.constraints.max_features==20
    assert r.constraints.max_experiments==3 and r.constraints.min_stability==.4 and r.constraints.max_redundancy==.6
    assert r.methods==['anova','mrmr']

def test_openai_streaming_tool_arguments_and_error_feedback(monkeypatch):
    received=[]
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            received.append(json.loads(self.rfile.read(int(self.headers['Content-Length']))))
            self.send_response(200); self.send_header('Content-Type','text/event-stream'); self.end_headers()
            for delta in [{'content':'检查真实数据'}, {'tool_calls':[{'index':0,'function':{'name':'list_datasets','arguments':'{'}}]},
                          {'tool_calls':[{'index':0,'function':{'arguments':'}'}}]}]:
                self.wfile.write(('data: '+json.dumps({'choices':[{'delta':delta}]})+'\n\n').encode())
            self.wfile.write(b'data: [DONE]\n\n')
        def log_message(self,*args):
            pass
    server=HTTPServer(('127.0.0.1',0),Handler); thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
    monkeypatch.setenv('GENESCOPE_AGENT_MODEL','contract-test-model')
    monkeypatch.setenv('GENESCOPE_AGENT_BASE_URL',f'http://127.0.0.1:{server.server_port}/v1')
    monkeypatch.setenv('GENESCOPE_AGENT_API_KEY','contract-test-key')
    monkeypatch.setenv('GENESCOPE_AGENT_THINKING','')
    try:
        deltas=[]
        choice=OpenAICompatibleProvider().decide({'request':{},'dataset_id':None,'dataset_version':None,'evaluation':None,
            'experiment_attempts':0,'used_fits':0,'elapsed_seconds':0,'calls':[]},ToolRegistry().descriptions(),[],deltas.append,10)
        assert choice['name']=='list_datasets' and choice['arguments']=={} and deltas==['检查真实数据']
        assert len(received[0]['tools'])==18 and received[0]['stream'] is True
    finally:
        server.shutdown(); server.server_close()

def test_local_settings_are_data_and_environment_overrides(tmp_path, monkeypatch):
    from backend.app.agent.settings import agent_settings, NAMES
    for name in NAMES:
        monkeypatch.delenv(name, raising=False)
    (tmp_path/'.env.agent.local').write_text(
        '# local only\nGENESCOPE_AGENT_MODEL="test-model"\nGENESCOPE_AGENT_API_KEY=local-test-key\n'
        'GENESCOPE_AGENT_BASE_URL=https://api.deepseek.com\nGENESCOPE_AGENT_THINKING=disabled\n'
        'UNRELATED=ignored\n', encoding='utf-8')
    settings=agent_settings(tmp_path)
    assert settings['GENESCOPE_AGENT_PROVIDER']=='openai'
    assert settings['GENESCOPE_AGENT_MODEL']=='test-model'
    assert settings['GENESCOPE_AGENT_API_KEY']=='local-test-key'
    monkeypatch.setenv('GENESCOPE_AGENT_API_KEY','environment-test-key')
    assert agent_settings(tmp_path)['GENESCOPE_AGENT_API_KEY']=='environment-test-key'
    assert agent_settings(tmp_path/'empty')['GENESCOPE_AGENT_MODEL']==''
