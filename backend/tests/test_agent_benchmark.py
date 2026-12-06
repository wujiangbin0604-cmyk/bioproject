import json
import numpy as np
import pytest
from backend.agent_benchmark import make_cases, partition, usage_summary, metric_signature
from backend.app.agent.provider import OpenAICompatibleProvider
from backend.app.agent.orchestrator import AgentOrchestrator
from backend.app.platform2.data import Datasets
from backend.app.platform2.jobs import Jobs
from backend.app.agent.schemas import ResearchRequest
from backend.app.agent.tools import ToolExecutor


def test_outer_partitions_are_stratified_reproducible_and_patient_disjoint():
    # Paired tissues share patients; every patient stays on one side.
    groups = np.repeat(np.arange(40), 2)
    labels = np.tile(['tumor', 'normal'], 40)
    first = partition(labels, groups, 42)
    assert first == partition(labels, groups, 42)
    train, test = first['development'], first['holdout']
    assert set(groups[train]).isdisjoint(groups[test])
    assert set(labels[test]) == set(labels[train]) == set(labels)
    assert sorted(train + test) == list(range(80))
    assert first != partition(labels, groups, 7)


def test_stratified_outer_development_contains_enough_classes():
    labels = np.repeat(['a', 'b', 'c'], [31, 20, 13])
    split = partition(labels, None, 42)
    assert len(split['holdout']) == 16
    assert set(split['development']).isdisjoint(split['holdout'])
    for side in ['development', 'holdout']:
        assert set(labels[split[side]]) == {'a', 'b', 'c'}


def test_matched_matrix_has_every_arm_and_balanced_execution_orders():
    cases = make_cases(['gse4290', 'gse44076', 'gse45827'], [7, 42, 2026], [2, 4], ['fixed', 'adaptive', 'llm'])
    assert len(cases) == len({r['case_id'] for r in cases}) == 54
    for cell in {r['cell'] for r in cases}:
        assert {r['arm'] for r in cases if r['cell'] == cell} == {'fixed', 'adaptive', 'llm'}
    assert [sum(cases[i]['arm'] == arm for i in range(0, 54, 3)) for arm in ['fixed', 'adaptive', 'llm']] == [6, 6, 6]


def test_usage_distinguishes_absent_telemetry_from_zero_requests():
    result = usage_summary([{'seconds': 2, 'usage': None}])
    assert result['requests'] == 1 and result['reported_requests'] == 0
    assert result['total_tokens'] is None
    assert usage_summary([])['total_tokens'] == 0
    reported = usage_summary([{'seconds': 2, 'usage': {'prompt_tokens': 100, 'completion_tokens': 20, 'total_tokens': 120}},
                              {'seconds': 3, 'usage': None}])
    assert reported['requests'] == 2 and reported['reported_requests'] == 1
    assert reported['total_tokens'] == 120


def test_reproduction_signature_excludes_time_and_model_identity():
    row = dict(algorithm='linear_svc', macro_f1=.9, macro_f1_std=.02, n_features=20,
               jaccard_mean=.4, mean_abs_correlation=.5, fit_seconds=10, model_id='old')
    source = dict(configuration={'seed': 42}, split_sha256='split', results=[row])
    replay = json.loads(json.dumps(source))
    replay['results'][0].update(model_id='new', fit_seconds=2)
    assert metric_signature(source) == metric_signature(replay)
    replay['results'][0]['macro_f1'] = .8
    assert metric_signature(source) != metric_signature(replay)


def test_task_candidate_set_is_enforced_before_experiment_creation():
    request = ResearchRequest(goal='compare', dataset_id='gse4290', methods=['anova'], algorithms=['linear_svc'])
    state = {'request': request.model_dump(), 'dataset_id': 'gse4290'}
    class Memory:
        def get(self, key):
            return state
    executor = object.__new__(ToolExecutor)
    executor.memory = Memory()
    for selection, algorithms in [('mrmr', ['linear_svc']), ('anova', ['random_forest'])]:
        with pytest.raises(ValueError, match='候选集合'):
            executor.execute('task', 'create_experiment', dict(selection=selection, algorithms=algorithms, k=20,
                                                               dataset_id='gse4290'), 'call')


def test_provider_usage_only_chunk_is_parsed(monkeypatch):
    import io
    monkeypatch.setenv('GENESCOPE_AGENT_MODEL', 'test-model')
    monkeypatch.setenv('GENESCOPE_AGENT_BASE_URL', 'https://example.org/v1')
    monkeypatch.setenv('GENESCOPE_AGENT_API_KEY', 'test-key')
    monkeypatch.setenv('GENESCOPE_AGENT_THINKING', '')
    frames = [{'choices': [{'delta': {'tool_calls': [{'index': 0, 'function': {'name': 'list_datasets', 'arguments': '{}'}}]}}]},
              {'choices': [{'delta': {'tool_calls': [{'index': 1, 'function': {'name': 'inspect_dataset', 'arguments': '{"dataset_id":"gse4290"}'}}]}}]},
              {'choices': [], 'model': 'test-model-revision', 'usage': {'prompt_tokens': 100, 'completion_tokens': 20, 'total_tokens': 120}}]
    stream = io.BytesIO((''.join('data: ' + json.dumps(v) + '\n\n' for v in frames) + 'data: [DONE]\n\n').encode())
    def respond(request, **kwargs):
        body = json.loads(request.data)
        assert body['stream_options']['include_usage'] is True
        assert body['tool_choice'] == 'required'
        return stream
    monkeypatch.setattr('backend.app.agent.provider.urlopen', respond)
    provider = OpenAICompatibleProvider()
    state = dict(request={}, dataset_id=None, dataset_version=None, evaluation=None, experiment_attempts=0,
                 used_fits=0, elapsed_seconds=0, calls=[])
    assert provider.decide(state, [], [], lambda _: None, 10)['name'] == 'list_datasets'
    assert provider.last_usage['total_tokens'] == 120
    assert provider.last_response_model == 'test-model-revision'
    assert provider.last_proposed_tools == ['list_datasets', 'inspect_dataset']


def test_minimum_candidate_requirement_must_fit_budget():
    with pytest.raises(ValueError, match='最少候选数'):
        ResearchRequest(goal='compare', constraints={'min_candidates': 3, 'max_experiments': 2})


def test_fixed_arm_uses_fixed_policy_even_with_configured_provider(tmp_path, monkeypatch):
    def unexpected(project):
        raise AssertionError('Fixed workflow must not request an LLM')
    engine = AgentOrchestrator(tmp_path, Datasets(tmp_path), Jobs(tmp_path), provider_factory=unexpected)
    monkeypatch.setattr(engine, '_launch', lambda key, lease, provider: lease.close())
    state = engine.create(ResearchRequest(goal='compare', mode='fixed'))
    assert state['provider'] == 'adaptive-policy (无LLM)'
    with pytest.raises(AssertionError, match='Fixed workflow'):
        engine.create(ResearchRequest(goal='compare', mode='adaptive'))


@pytest.mark.parametrize('thinking,complete,expected', [('enabled', False, 'auto'), ('disabled', True, 'auto')])
def test_tool_choice_respects_thinking_and_finished_requirements(monkeypatch, thinking, complete, expected):
    import io
    for key, value in {'GENESCOPE_AGENT_MODEL':'test', 'GENESCOPE_AGENT_BASE_URL':'https://api.deepseek.com',
                       'GENESCOPE_AGENT_API_KEY':'test-key', 'GENESCOPE_AGENT_THINKING':thinking}.items():
        monkeypatch.setenv(key, value)
    def respond(request, **kwargs):
        assert json.loads(request.data)['tool_choice'] == expected
        return io.BytesIO(b'data: {"choices":[{"delta":{"content":"done"}}]}\n\ndata: [DONE]\n\n')
    monkeypatch.setattr('backend.app.agent.provider.urlopen', respond)
    calls = [dict(name='export_research_artifacts', status='completed', arguments={}, output={}, error=None)] if complete else []
    state = dict(request={'constraints':{'min_candidates':1}}, dataset_id=None, dataset_version=None,
                 evaluation=None, experiment_attempts=1 if complete else 0, used_fits=0, elapsed_seconds=0,
                 calls=calls, experiments=[{}] if complete else [], report='report.md' if complete else None)
    provider = OpenAICompatibleProvider()
    assert provider.decide(state, [], [], lambda _: None, 10)['reason'] == 'done'


@pytest.mark.parametrize('path', ['benchmark_runs/run/cohorts/gse4290/datasets/gse4290/version/matrix.npy',
                                  'benchmark_runs/run/workspaces/case/datasets/gse4290/version/samples.json',
                                  'benchmark_runs/run/protocol-private.json'])
def test_benchmark_workspaces_are_excluded_from_both_publishers(path):
    from scripts.build_agent_release import safe
    from scripts.build_local_bundle import public_path
    assert not safe(path)
    assert not public_path(path)
