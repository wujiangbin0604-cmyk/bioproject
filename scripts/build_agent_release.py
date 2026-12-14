"""Package the reviewed working tree, excluding private runtime data and unrelated untracked files."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parents[1]

def safe(name):
    parts=Path(name).parts
    if not name or Path(name).is_absolute() or '..' in parts:
        return False
    if name=='reports/agent3/release.json':
        return False
    if name in {
        'reports/agent3/benchmark/md-20261206-final/source-snapshot.zip',
        'reports/agent3/benchmark/search-v2-20261206-final/source-snapshot.zip',
    }:
        return True
    if any(p in {'.git','node_modules','__pycache__','research_memory','benchmark_runs','experiment_runs','model_registry','account_data','account_delivery','results','research_extensions'} or p.startswith(('.venv','.vendor','.env')) for p in parts):
        return False
    if name.startswith(('deployment/reports/','final_delivery/','server_updates/GeneScope3')) or name.endswith(('.zip','.log','.pyc','.sqlite3','.sqlite3-wal','.sqlite3-shm','.tar','.tar.gz')):
        return False
    if name.startswith('datasets/') and name!='datasets/registry.json':
        return False
    if name.startswith('data/') and name not in {'data/README.md','data/split_manifest.json'}:
        return False
    if name.startswith('reports/') and not name.startswith('reports/agent3/'):
        return False
    return True

def main(output=None):
    version=(ROOT/'VERSION').read_text(encoding='utf-8').strip()
    target=Path(output or ROOT/'server_updates'/f'GeneScope3_Agent_v{version}.zip').resolve()
    if target.exists():
        raise FileExistsError('请选择新的输出路径，保留已有发布包：'+str(target))
    if subprocess.run(['git','-c',f'safe.directory={ROOT.as_posix()}','diff','HEAD','--quiet'],cwd=ROOT).returncode:
        raise ValueError('正式发布包在源码提交后构建')
    tracked=subprocess.check_output(['git','-c',f'safe.directory={ROOT.as_posix()}','ls-files','-z'],cwd=ROOT).decode('utf-8').split('\0')
    names=set(tracked)
    for relative in ['backend/app/agent','frontend/src/agent','docs/agent3','frontend/dist']:
        names.update(p.relative_to(ROOT).as_posix() for p in (ROOT/relative).rglob('*') if p.is_file())
    names.update(p.relative_to(ROOT).as_posix() for p in (ROOT/'docs/screenshots').glob('genescope3-*.png'))
    names.update(p.relative_to(ROOT).as_posix() for p in (ROOT/'reports/agent3').glob('*') if p.is_file() and p.suffix in {'.md','.json','.txt','.webm','.xml'})
    names.update(['backend/tests/test_agent.py','config/agent.env.example','start_agent.cmd','start_agent.sh'])
    names.update(f'scripts/{name}.py' for name in ['agent_live_acceptance','agent_browser_acceptance','agent_inventory','build_agent_release','verify_agent_release'])
    content={}
    for name in sorted(names):
        path=ROOT/name
        if safe(name) and path.is_file():
            if path.is_symlink() or not path.resolve().is_relative_to(ROOT.resolve()):
                raise ValueError('Unsafe package path: '+name)
            data=path.read_bytes()
            if name.endswith('.cmd'):
                data=data.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
            content[name]=data
    manifest={'schema_version':1,'version':version,'created_at':datetime.now(timezone.utc).isoformat(),
        'source_commit':subprocess.check_output(['git','-c',f'safe.directory={ROOT.as_posix()}','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
        'source_branch':subprocess.check_output(['git','-c',f'safe.directory={ROOT.as_posix()}','branch','--show-current'],cwd=ROOT).decode().strip(),'source_kind':'reviewed-working-tree','raw_data_included':False,
        'dynamic_models_included':False,'prebuilt_frontend':True,
        'files':{name:hashlib.sha256(data).hexdigest() for name,data in content.items()}}
    encoded=json.dumps(manifest,ensure_ascii=False,indent=2).encode('utf-8')
    content['genescope3_manifest.json']=encoded
    content['local_bundle_manifest.json']=encoded
    target.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for name,data in content.items():
            info=zipfile.ZipInfo(name)
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=(0o100755 if name.endswith('.sh') else 0o100644)<<16
            archive.writestr(info,data)
    checksum=hashlib.sha256(target.read_bytes()).hexdigest()
    target.with_suffix('.zip.sha256').write_text(f'{checksum}  {target.name}\n',encoding='ascii')
    record={'archive':str(target),'files':len(manifest['files']),'bytes':target.stat().st_size,'sha256':checksum,'source_commit':manifest['source_commit']}
    records=ROOT/'local_dist'
    records.mkdir(parents=True,exist_ok=True)
    (records/(target.stem+'.release.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(record,ensure_ascii=False))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path)
    main(parser.parse_args().output)
