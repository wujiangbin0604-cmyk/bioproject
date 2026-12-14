"""Shared local workspace boundary; account cookies do not imply tenancy."""
from fastapi.testclient import TestClient
from backend.app.main import create_app
from backend.app.agent.schemas import ResearchRequest
from cloud_deployment.public_gateway import render_caddy


def register(client, name):
    token = client.get('/api/auth/me').json()['data']['csrf_token']
    response = client.post('/api/auth/register', json={
        'username':name, 'email':name+'@example.test',
        'password':'TemporaryAudit2026!', 'confirm_password':'TemporaryAudit2026!',
    }, headers={'origin':'https://testserver', 'x-csrf-token':token})
    assert response.status_code == 201
    return response.json()['data']['user']['id']


def test_two_accounts_share_only_the_documented_local_workspace(tmp_path, monkeypatch):
    monkeypatch.setenv('GENESCOPE_AUTH_ORIGINS','https://testserver')
    monkeypatch.setenv('GENESCOPE_AGENT_PROVIDER','adaptive')
    app = create_app(tmp_path)
    with TestClient(app, base_url='https://testserver', client=('127.0.0.1',1)) as a, \
         TestClient(app, base_url='https://testserver', client=('127.0.0.1',2)) as b:
        aid=register(a,'AuditAlpha');bid=register(b,'AuditBeta')
        assert aid != bid
        assert a.get('/api/auth/me').json()['data']['user']['id'] == aid
        assert b.get('/api/auth/me').json()['data']['user']['id'] == bid
        task=app.state.agent.memory.create(ResearchRequest(goal='Local shared workspace audit'))
        assert a.get('/api/v1/agent/tasks/'+task['task_id']).status_code == 200
        assert b.get('/api/v1/agent/tasks/'+task['task_id']).status_code == 200
        assert b.get('/api/v1/agent/capabilities').json()['single_user_local'] is True
    # Neither cookies nor forged forwarding headers unlock public workspace access.
    with TestClient(create_app(tmp_path), client=('203.0.113.10',3)) as remote:
        for path in ['/api/v1/agent/tasks','/api/v1/agent/tasks/'+task['task_id'],
                     '/api/v1/agent/tasks/'+task['task_id']+'/report',
                     '/api/v1/experiments','/api/v1/models','/api/v1/lab/tasks',
                     '/api/v1/datasets/gse4290/summary']:
            response=remote.get(path,headers={'x-forwarded-for':'127.0.0.1'})
            assert response.status_code == 403, path
        assert remote.get('/api/v1/health').status_code == 200
        assert remote.get('/api/v1/experiments/status').status_code == 200


def test_public_proxy_rejects_workspace_before_loopback_forwarding():
    config=render_caddy('47.243.232.201')
    assert config.index('respond @local_workspace') < config.index('reverse_proxy')
    assert '/api/v1/agent/*' in config
