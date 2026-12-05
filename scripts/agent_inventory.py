"""Read and inventory the project source without executing offline experiment CLIs."""
import ast
import hashlib
import json
from pathlib import Path
from backend.app.agent.tools import ToolRegistry

ROOT=Path(__file__).resolve().parents[1]

def main():
    paths=set(ROOT.glob('*.py'))
    paths.update(ROOT/name for name in ['README.md','API_GUIDE.md','DATASET_GUIDE.md','datasets/registry.json'])
    for relative in ['backend/app','frontend/src','research_extensions/stable_robust_fs/src','research_extensions/stable_robust_fs/revision_v2/src']:
        paths.update(p for p in (ROOT/relative).rglob('*') if p.suffix in {'.py','.ts','.tsx','.less','.sql'} and '__pycache__' not in p.parts)
    records=[]
    for path in sorted(paths):
        source=path.read_bytes()
        symbols=[]
        if path.suffix=='.py':
            tree=ast.parse(source.decode('utf-8-sig'))
            symbols=[{'name':n.name,'kind':type(n).__name__,'line':n.lineno} for n in ast.walk(tree) if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))]
        records.append({'path':path.relative_to(ROOT).as_posix(),'bytes':len(source),'sha256':hashlib.sha256(source).hexdigest(),'symbols':symbols})
    out=ROOT/'docs/agent3'
    out.mkdir(parents=True,exist_ok=True)
    (out/'inventory.json').write_text(json.dumps({'files_read':len(records),'files':records},ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'tool-registry.json').write_text(json.dumps({'tools':ToolRegistry().descriptions()},ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Inventoried {len(records)} source files and 18 tools')

if __name__=='__main__':
    main()
