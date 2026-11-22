"""Verified code + frontend update. Never change gateway, models, data or Compose files."""
import argparse
from datetime import datetime,timezone
import json
from pathlib import Path
import shutil
import uuid
try:
    from cloud_deployment.update_frontend import checked, read_release, sha
except ModuleNotFoundError:
    # Standalone payload carries the exact existing stdlib updater alongside this script.
    from update_frontend import checked, read_release, sha

CODE={'backend/app/main.py','backend/app/robustness_routes.py','backend/requirements-web-runtime.lock.txt'}


def allowed(path):
    return path in CODE or (path.startswith('backend/app/accounts/') and path.endswith('.py')) or path.startswith('frontend/dist/')


def inspect(payload,release):
    payload,release=Path(payload).resolve(),Path(release).resolve()
    old=read_release(release)
    update=json.loads((payload/'accounts_update.json').read_text(encoding='utf8'))
    if update.get('scope')!='accounts-code-and-frontend' or update.get('schema_version')!=1:
        raise ValueError('账户更新清单不兼容')
    files=update['files']
    if not CODE.issubset(files) or not any(p.startswith('frontend/dist/') for p in files):
        raise ValueError('缺少必需代码或前端')
    for p,digest in files.items():
        if not allowed(p) or sha(checked(payload,p))!=digest:
            raise ValueError('更新文件不允许或摘要不同：'+p)
        checked(release,p)
    actual={p.relative_to(payload).as_posix() for folder in ['backend','frontend'] for p in (payload/folder).rglob('*') if p.is_file()}
    if actual!=set(files):raise ValueError('更新含清单外代码')
    return old,update


def restore(release,backup):
    marker=json.loads((backup/'account_backup.json').read_text(encoding='utf8'))
    if marker['release']!=str(release):raise ValueError('备份不属于该发布目录')
    old_bytes=(backup/'genescope2_manifest.json').read_bytes()
    old=json.loads(old_bytes)
    for p,digest in old['files'].items():
        source=checked(backup,'dist/'+p.removeprefix('frontend/dist/')) if p.startswith('frontend/dist/') else checked(backup,'code/'+p) if p in marker['code'] else checked(release,p)
        if not source.is_file() or sha(source)!=digest:raise ValueError('备份摘要不同：'+p)
    target=checked(release,'frontend/dist')
    if target.exists():target.rename(backup/('updated-dist-'+uuid.uuid4().hex[:8]))
    shutil.copytree(backup/'dist',target)
    for p,existed in marker['code'].items():
        dest=checked(release,p)
        if existed:
            dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(checked(backup,'code/'+p),dest)
        elif dest.exists():dest.unlink()
    (release/'genescope2_manifest.json').write_bytes(old_bytes)
    read_release(release)


def apply_update(payload,release,apply=False):
    payload,release=Path(payload).resolve(),Path(release).resolve()
    old,update=inspect(payload,release)
    if not apply:return {'dry_run':True,'files':len(update['files']),'models_data_auth_unchanged':True}
    for p in update['files']:
        if not p.startswith('frontend/dist/') and checked(release,p).exists() and p not in old['files']:
            raise ValueError('拒绝覆盖不在原清单中的代码：'+p)
    backup=release.parent/('accounts-backup-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'-'+uuid.uuid4().hex[:8])
    backup.mkdir()
    code={p:checked(release,p).exists() for p in update['files'] if not p.startswith('frontend/dist/')}
    shutil.copy2(release/'genescope2_manifest.json',backup/'genescope2_manifest.json')
    for p,existed in code.items():
        if existed:
            dest=checked(backup,'code/'+p);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(checked(release,p),dest)
    shutil.copytree(release/'frontend/dist',backup/'dist')
    (backup/'account_backup.json').write_text(json.dumps({'release':str(release),'code':code}),encoding='utf8')
    stage=release/'frontend'/('.accounts-stage-'+uuid.uuid4().hex)
    shutil.copytree(payload/'frontend/dist',stage)
    try:
        (release/'frontend/dist').rename(backup/'replaced-dist')
        stage.rename(release/'frontend/dist')
        for p in code:
            dest=checked(release,p);dest.parent.mkdir(parents=True,exist_ok=True)
            tmp=dest.with_name(dest.name+'.accounts-'+uuid.uuid4().hex)
            shutil.copy2(checked(payload,p),tmp);tmp.replace(dest)
        files={p:d for p,d in old['files'].items() if not p.startswith('frontend/dist/')}
        files.update(update['files'])
        next_manifest={**old,'files':files,'accounts_update':update['release']}
        temp=release/('.accounts-manifest-'+uuid.uuid4().hex)
        temp.write_text(json.dumps(next_manifest,ensure_ascii=False,indent=2),encoding='utf8');temp.replace(release/'genescope2_manifest.json')
        read_release(release)
    except BaseException:
        restore(release,backup)
        raise
    return {'updated':True,'backup':str(backup),'models_data_auth_unchanged':True}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--release',type=Path,required=True);p.add_argument('--payload',type=Path,default=Path(__file__).resolve().parent);p.add_argument('--apply',action='store_true');p.add_argument('--rollback',type=Path)
    args=p.parse_args()
    if args.rollback:
        release=args.release.resolve();read_release(release);restore(release,args.rollback.resolve());result={'rolled_back':True,'database_preserved':True}
    else:result=apply_update(args.payload,args.release,args.apply)
    print(json.dumps(result,ensure_ascii=False))
