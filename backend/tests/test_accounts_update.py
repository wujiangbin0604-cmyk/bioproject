import json
from pathlib import Path
import shutil
import pytest
from cloud_deployment.update_frontend import sha,read_release
from cloud_deployment.update_accounts import apply_update,restore
from backend.app.accounts.manage import backup_existing
from backend.app.accounts.db import Database
from scripts.build_local_bundle import public_path


@pytest.mark.parametrize('path',['account_data/accounts.sqlite3','account_delivery/20261122/reports/key.pem','nested/accounts.sqlite3','nested/accounts.sqlite3-wal','nested/accounts.sqlite3-shm'])
def test_existing_source_export_cannot_leak_accounts_or_tls_test_keys(path):
    assert not public_path(path)


@pytest.fixture
def release(tmp_path):
    root=tmp_path/'release';payload=tmp_path/'payload'
    paths={'backend/app/main.py':b'old-main','backend/app/robustness_routes.py':b'old-routes','backend/requirements-web-runtime.lock.txt':b'old-deps','frontend/dist/index.html':b'old-ui','models/frozen.joblib':b'immutable-model','compose.yaml':b'original-auth-and-volumes'}
    for key,body in paths.items():
        p=root/key;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
    (root/'genescope2_manifest.json').write_text(json.dumps(dict(schema_version=2,pancan_reserved_expression_included=False,files={p:sha(root/p) for p in paths})),encoding='utf8')
    update={p:b'new-'+v for p,v in paths.items() if not p.startswith('models/') and p!='compose.yaml'}
    update['backend/app/accounts/__init__.py']=b'new-account-module'
    for key,body in update.items():
        p=payload/key;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
    (payload/'accounts_update.json').write_text(json.dumps(dict(schema_version=1,scope='accounts-code-and-frontend',release='test',files={p:sha(payload/p) for p in update})),encoding='utf8')
    return root,payload,paths


def test_apply_and_rollback_preserve_models_compose_and_exact_old_files(release):
    root,payload,paths=release
    original=(root/'genescope2_manifest.json').read_bytes()
    assert apply_update(payload,root)['dry_run']
    assert (root/'genescope2_manifest.json').read_bytes()==original
    result=apply_update(payload,root,True)
    assert (root/'models/frozen.joblib').read_bytes()==paths['models/frozen.joblib']
    assert (root/'compose.yaml').read_bytes()==paths['compose.yaml']
    read_release(root)
    restore(root,Path(result['backup']))
    for key,body in paths.items():assert (root/key).read_bytes()==body
    assert not (root/'backend/app/accounts/__init__.py').exists()
    assert (root/'genescope2_manifest.json').read_bytes()==original


@pytest.mark.parametrize('target',['backend/app/main.py','models/frozen.joblib','frontend/dist/index.html'])
def test_tampered_old_release_is_rejected_before_writing(release,target):
    root,payload,_=release
    (root/target).write_bytes(b'changed')
    with pytest.raises(ValueError):apply_update(payload,root,True)
    assert not list(root.parent.glob('accounts-backup-*'))


def test_payload_scope_and_unlisted_files_rejected(release):
    root,payload,_=release
    (payload/'backend/passwords.txt').write_text('not-allowed')
    with pytest.raises(ValueError):apply_update(payload,root,True)


def test_pre_migration_backup_keeps_users_and_rejects_overwrite(tmp_path):
    path=tmp_path/'accounts.sqlite3';Database(path)
    backup=tmp_path/'backup.sqlite3'
    assert backup_existing(path,backup)
    with pytest.raises(FileExistsError):backup_existing(path,backup)
    assert not backup_existing(tmp_path/'missing.sqlite3',tmp_path/'other.sqlite3')
