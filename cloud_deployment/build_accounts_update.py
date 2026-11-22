"""Runtime-only accounts update; never package live DB, test TLS keys, data or models."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile
import re
from cloud_deployment.update_frontend import sha
from cloud_deployment.update_accounts import apply_update

ROOT=Path(__file__).resolve().parents[1]
DELIVERY=ROOT/'account_delivery/20261122'


def build(name, retained_release):
    if not name.replace('_','').isalnum():raise ValueError('发布名不合法')
    stage=DELIVERY/'server'/name
    archive=stage.with_suffix('.zip')
    if stage.exists() or archive.exists():raise FileExistsError('递增版本，不覆盖交付包')
    stage.mkdir(parents=True)
    sources=[ROOT/'backend/app/main.py',ROOT/'backend/app/robustness_routes.py',ROOT/'backend/requirements-web-runtime.lock.txt']
    sources+=list((ROOT/'backend/app/accounts').rglob('*.py'))
    sources+=[p for p in (ROOT/'frontend/dist').rglob('*') if p.is_file()]
    files={}
    for p in sources:
        if p.is_symlink():raise ValueError('拒绝符号链接')
        relative=p.relative_to(ROOT).as_posix()
        dest=stage/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
        files[relative]=sha(dest)
    manifest=dict(schema_version=1,scope='accounts-code-and-frontend',release=name,files=files,models_included=False,live_database_included=False,authentication_gateway_changed=False)
    (stage/'accounts_update.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
    for name_ in ['update_accounts.py','update_frontend.py','deploy_accounts.sh','rollback_accounts.sh']:
        shutil.copy2(ROOT/'cloud_deployment'/name_,stage/name_)
    script=(stage/'deploy_accounts.sh').read_text(encoding='utf8')
    script=re.sub(r'^name=.*$', 'name='+name,script,count=1,flags=re.M)
    (stage/'deploy_accounts.sh').write_text(script,encoding='utf8',newline='\n')
    for source,destination in [('ACCOUNTS_UPDATE.md','UPDATE.md'),('ACCOUNTS_ROLLBACK.md','ROLLBACK.md'),('ACCOUNT_ENV.example','ACCOUNT_ENV.example')]:
        text=(ROOT/'cloud_deployment'/source).read_text(encoding='utf8').replace('{{RELEASE_NAME}}',name)
        (stage/destination).write_text(text,encoding='utf8',newline='\n')
    shutil.copy2(ROOT/'docs/ACCOUNTS_API.md',stage/'API.md')
    retained=Path(retained_release).resolve()
    original=sha(retained/'genescope2_manifest.json')
    dryrun=apply_update(stage,retained)
    assert sha(retained/'genescope2_manifest.json')==original
    # Exercise the standalone payload, outside repo cwd with no PYTHONPATH assumption.
    result=subprocess.run([sys.executable,'-B',str(stage/'update_accounts.py'),'--payload',str(stage),'--release',str(retained)],cwd=stage,capture_output=True,text=True,encoding='utf8')
    assert result.returncode==0,result.stderr
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(stage.rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts:z.write(p,p.relative_to(stage).as_posix())
    checksum=sha(archive)
    archive.with_suffix('.zip.sha256').write_bytes(f'{checksum}  {archive.name}\n'.encode('ascii'))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for name_ in z.namelist():
            assert '..' not in Path(name_).parts and not name_.startswith('/')
            assert not name_.endswith(('.sqlite3','.sqlite3-wal','.sqlite3-shm','.pem','.key','.joblib','.npy','.csv','.docx','.pdf'))
            assert not any(part in name_ for part in ['node_modules/','account_data/','__pycache__/','game_events.json'])
        for name_,digest in files.items():
            import hashlib
            assert hashlib.sha256(z.read(name_)).hexdigest()==digest
    audit=dict(status='PASS',archive=str(archive),bytes=archive.stat().st_size,sha256=checksum,runtime_files=len(files),zip_files=len(z.namelist()),crc='PASS',file_hashes='PASS',sha_file='PASS',actual_retained_release_dry_run=dryrun,standalone_dry_run='PASS',historical_release_unchanged=True,live_db_or_secrets_included=False,server_deployed=False)
    # Each source build keeps its own audit; never overwrite a historical delivered audit.
    (stage.parent/(name+'.audit.json')).write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(audit,ensure_ascii=False,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--name',required=True,help='Unique new artifact name; historical delivery names must not be reused')
    parser.add_argument('--release',type=Path,required=True,help='Existing compatible release used only for read-only dry-run')
    args=parser.parse_args();build(args.name,args.release)
