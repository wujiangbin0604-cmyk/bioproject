"""Contract tests use marked synthetic fixtures, never experimental evidence."""
import json

from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.app.robustness_routes import ARTIFACT, router


def client_for(root):
    app = FastAPI()
    app.state.robustness_root = root
    app.include_router(router)
    return TestClient(app)


def test_absent_artifact_is_not_fabricated(tmp_path):
    response = client_for(tmp_path).get('/api/v1/robustness/results')
    assert response.status_code == 200
    assert response.json()['status'] == 'unavailable'
    assert response.json()['data'] == {}


def test_artifact_values_filter_without_changing_source(tmp_path):
    path = tmp_path / ARTIFACT
    path.parent.mkdir(parents=True)
    artifact = {'status': 'complete', 'protocol': {'fixture': True},
                'summary': [{'method': 'B3', 'k': 20, 'macro_f1': 0.1234}],
                'folds': [{'method': 'B3', 'k': 20, 'seed': 42, 'fold': 0, 'macro_f1': 0.1234},
                          {'method': 'B0', 'k': 20, 'seed': 42, 'fold': 0, 'macro_f1': 0.9876}],
                'robustness': [], 'features': [], 'raw_matrix': [[123]], 'patient_ids': ['private']}
    path.write_text(json.dumps(artifact), encoding='utf-8')
    (path.parent / 'completion.json').write_text(json.dumps({'status': 'complete', 'models_fitted': 300, 'metrics': 3900, 'reserved_excluded': 161}), encoding='utf-8')
    (path.parent / 'verification.json').write_text(json.dumps({'status': 'PASS', 'independently_recomputed_metric_rows': 3900}), encoding='utf-8')
    client = client_for(tmp_path)
    payload = client.get('/api/v1/robustness/results?method=B3&k=20&seed=42&fold=0').json()
    assert payload['status'] == 'available'
    assert payload['data']['folds'] == artifact['folds'][:1]
    assert payload['data']['summary'] == artifact['summary']
    assert 'raw_matrix' not in payload['data']
    assert 'patient_ids' not in payload['data']
    assert json.loads(path.read_text(encoding='utf-8')) == artifact
    assert client.get('/api/v1/robustness/results?k=999').status_code == 422
    assert client.get('/api/v1/robustness/results?method=M9').status_code == 422
    (path.parent / 'completion.json').unlink()
    assert client.get('/api/v1/robustness/results').json()['status'] == 'partial'


def test_invalid_artifact_never_looks_complete(tmp_path):
    path = tmp_path / ARTIFACT
    path.parent.mkdir(parents=True)
    path.write_text('broken', encoding='utf-8')
    assert client_for(tmp_path).get('/api/v1/robustness/results').status_code == 503


def test_correlation_uses_chosen_training_artifact_and_budget(tmp_path):
    import numpy as np
    path = tmp_path / ARTIFACT.parent / 'checkpoints' / '137_2_B0.npz'
    path.parent.mkdir(parents=True)
    matrix = np.eye(20)
    matrix[0, 1] = matrix[1, 0] = .25
    order = np.arange(19, -1, -1)
    np.savez(path, candidate=np.arange(20)+100, order=order, correlation=matrix)
    client = client_for(tmp_path)
    payload = client.get('/api/v1/robustness/correlation?method=B0&k=10&seed=137&fold=2').json()
    assert payload['data']['labels'] == [f'gene_{i}' for i in range(119, 109, -1)]
    assert len(payload['data']['matrix']) == 10
    assert np.allclose(payload['data']['matrix'], matrix[np.ix_(order[:10], order[:10])])
    assert client.get('/api/v1/robustness/correlation?seed=999').status_code == 422
    assert client.get('/api/v1/robustness/correlation?method=B1').json()['status'] == 'unavailable'
