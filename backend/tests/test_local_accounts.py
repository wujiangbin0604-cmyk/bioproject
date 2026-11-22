"""Local HTTP works out of the box without weakening the production factory."""
from fastapi.testclient import TestClient
import pytest
from local_runtime.app import create_local_app
from backend.app.main import create_app


@pytest.fixture
def root(tmp_path,monkeypatch):
    for key in ['GENESCOPE_COOKIE_SECURE','GENESCOPE_ACCOUNT_DB','GENESCOPE_AUTH_ORIGINS','GENESCOPE_ALLOWED_ORIGINS']:
        monkeypatch.delenv(key,raising=False)
    folder=tmp_path/'frontend/dist';folder.mkdir(parents=True)
    (folder/'index.html').write_text('<title>local accounts fixture</title>')
    return tmp_path


@pytest.mark.parametrize('origin',['http://127.0.0.1:8787','http://localhost:18987'])
def test_local_http_registration_login_and_production_cookie_isolation(root,origin):
    local=create_local_app(root)
    c=TestClient(local,base_url=origin)
    response=c.get('/api/auth/me');token=response.json()['data']['csrf_token']
    assert 'HttpOnly' in response.headers['set-cookie'] and 'Secure' not in response.headers['set-cookie']
    payload=dict(username='LocalUser',email='local@example.com',password='LocalScientific2026!',confirm_password='LocalScientific2026!')
    response=c.post('/api/auth/register',json=payload,headers={'Origin':origin,'X-CSRF-Token':token})
    assert response.status_code==201,response.text
    assert c.get('/api/auth/me').json()['data']['user']['username']=='LocalUser'
    production=TestClient(create_app(root),base_url='https://production.example')
    cookie=production.get('/api/auth/me').headers['set-cookie']
    assert '__Host-genescope_session=' in cookie and 'Secure' in cookie and 'HttpOnly' in cookie


@pytest.mark.parametrize('origin',['http://evil.example','http://127.0.0.1:9999','null'])
def test_local_rejects_cross_origin_and_rebinding(root,origin):
    c=TestClient(create_local_app(root),base_url='http://127.0.0.1:8787')
    token=c.get('/api/auth/me').json()['data']['csrf_token']
    response=c.post('/api/games/gene-hunter/start',json={},headers={'Origin':origin,'X-CSRF-Token':token})
    assert response.status_code==403
    response=c.post('/api/games/gene-hunter/start',json={},headers={'Origin':'http://evil.example','Host':'evil.example','X-CSRF-Token':token})
    assert response.status_code==403
