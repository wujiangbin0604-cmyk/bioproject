import copy
import time
import numpy as np
import pytest
from sklearn.datasets import load_iris
from backend.app.agent.schemas import ResearchRequest
from backend.app.agent.search_policy import SearchPolicy
from backend.app.agent.evaluator import ResultEvaluator
from backend.app.agent.orchestrator import AgentOrchestrator
from backend.app.platform2.data import Datasets
from backend.app.platform2.jobs import Jobs


def state(rows, budget=4, **constraints):
    req=ResearchRequest(goal='policy test',dataset_id='gse4290',
        constraints=dict(max_features=20,target_macro_f1=.85,min_stability=.25,max_redundancy=.65,
                         max_experiments=budget,**constraints)).model_dump()
    exps=[dict(experiment_id=str(i)*32,configuration={'selection':m,'k':k},
               results=[dict(algorithm='linear_svc',model_id=str(i)*32,n_features=k,
                             macro_f1=f,jaccard_mean=j,mean_abs_correlation=r,fit_seconds=1.)])
          for i,(m,k,f,j,r) in enumerate(rows,1)]
    calls=[dict(name='analyze_data_quality',status='completed',arguments={})]
    calls += [dict(name='create_experiment',status='completed',arguments=e['configuration']) for e in exps]
    result=dict(request=req,experiments=exps,calls=calls,dataset_id='gse4290',dataset_version='a'*16,
                experiment_attempts=len(exps),used_fits=4*len(exps),elapsed_seconds=1.)
    result['evaluation']=ResultEvaluator().evaluate(result)
    return result


def test_redundancy_failure_prioritizes_diverse_method_before_shrinking():
    s=state([('anova',20,.90,.40,.80)])
    g=SearchPolicy().advise(s)
    assert g['phase']=='search' and g['deficits']==['redundancy']
    assert g['suggestions'][0]['arguments']['selection']=='variance'
    assert all(p['arguments']['k']==20 for p in g['suggestions'])
    assert not SearchPolicy().validate(g,dict(name='generate_research_report',arguments={}))
    assert not SearchPolicy().validate(g,dict(name=None,arguments={}))
    assert not SearchPolicy().validate(g,dict(name='create_experiment',arguments={'selection':'anova','k':10}))


def test_feasible_incumbent_is_preserved_while_bracketing_feature_count():
    s=state([('anova',20,.90,.40,.50),('anova',10,.82,.40,.50)])
    original=copy.deepcopy(s)
    g=SearchPolicy().advise(s)
    assert g['suggestions'][0]['arguments']['k']==15
    assert g['suggestions'][0]['arguments']['selection']=='anova'
    assert s==original


def test_remaining_fit_budget_and_report_export_phases():
    s=state([('anova',20,.90,.40,.80)],max_fits=4)
    g=SearchPolicy().advise(s)
    assert g['phase']=='report' and g['stop_reason']=='fit_budget'
    s['calls'].append(dict(name='generate_research_report',status='completed',arguments={}))
    assert SearchPolicy().advise(s)['phase']=='export'
    s['calls'].append(dict(name='export_research_artifacts',status='completed',arguments={}))
    assert SearchPolicy().advise(s)['finish_allowed']


def test_robustness_is_evaluated_before_claiming_feasible_compact_search():
    s=state([('anova',20,.90,.40,.50)],max_robustness_drop=.2)
    g=SearchPolicy().advise(s)
    assert g['phase']=='robustness'
    assert g['suggestions'][0]['arguments']['experiment_id']==s['experiments'][0]['experiment_id']


def test_outer_scores_have_no_effect_on_search_decisions():
    s=state([('anova',20,.90,.40,.80)])
    original=SearchPolicy().advise(s)
    s['outer']={'macro_f1':1.0,'preferred_method':'mrmr'}
    assert SearchPolicy().advise(s)==original


def test_exhausted_experiment_budget_produces_report_instead_of_new_fit():
    s=state([('anova',20,.90,.40,.80),('variance',20,.80,.80,.20)],budget=2)
    g=SearchPolicy().advise(s)
    assert g['phase']=='report' and g['stop_reason']=='experiment_budget'


def test_reference_source_is_frozen_and_separate():
    from backend.agent_reference import reference_modules
    old_engine,old_provider=reference_modules()
    assert old_engine.__module__.startswith('genescope_reference_f4668af')
    assert old_provider.__module__.startswith('genescope_reference_f4668af')
    assert old_engine is not AgentOrchestrator


def test_premature_model_stop_is_replanned_with_real_measurements(tmp_path,monkeypatch):
    # The tiny measured fixture tests planning semantics; resource admission has separate tests.
    monkeypatch.setattr('backend.app.platform2.jobs.available_memory_bytes',lambda:2*1024**3)
    measured=load_iris(); datasets=Datasets(tmp_path)
    datasets.save(datasets.definition('gse4290'),measured.data,[str(x) for x in measured.target],
                  [f'iris_{i}' for i in range(150)],list(measured.feature_names),None,
                  {'source_sha256':'measured-iris-policy-test','source':'sklearn iris; integration test'},[])
    class EarlyStop:
        name='scripted-test-provider'
        first=True
        def decide(self,s,*args):
            if self.first:
                self.first=False
                return dict(name=None,arguments={},reason='premature test stop')
            g=s['search_guidance']
            if g['suggestions']:
                return g['suggestions'][0]
            name=g['allowed_tools'][0] if g['allowed_tools'] else None
            return dict(name=name,arguments={'dataset_id':s['dataset_id']} if name in ['inspect_dataset','analyze_data_quality'] else {},reason='scripted next step')
    provider=EarlyStop(); engine=AgentOrchestrator(tmp_path,datasets,Jobs(tmp_path),provider_factory=lambda _:provider)
    try:
        s=engine.create(ResearchRequest(goal='policy integration',dataset_id='gse4290',methods=['anova','variance'],
                       constraints={'max_features':4,'max_experiments':3,'target_macro_f1':.5}))
        deadline=time.monotonic()+90
        while s['task_id'] in engine.threads and time.monotonic()<deadline:
            time.sleep(.1)
        result=engine.memory.get(s['task_id'])
        assert result['status']=='completed',result['error']
        assert result['experiment_attempts']==3
        assert len(result['planning_rejections'])==1
        assert [e['configuration']['k'] for e in result['experiments']]==[4,2,1]
    finally:
        engine.shutdown()
