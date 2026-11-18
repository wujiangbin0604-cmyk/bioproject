"""Record installed dependency license metadata without re-licensing third-party files."""
from pathlib import Path
import importlib.metadata as meta
import csv, json
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'final_delivery/20261116'

def main():
    rows=[]
    for d in meta.distributions():
        m=d.metadata
        classifiers='; '.join(x.removeprefix('License :: ') for x in m.get_all('Classifier',[]) if x.startswith('License ::'))
        value=m.get('License-Expression') or classifiers or (m.get('License') or 'UNKNOWN').splitlines()[0]
        rows.append({'ecosystem':'Python','name':m.get('Name',''),'version':d.version,'license_metadata':value[:400]})
    lock=json.loads((ROOT/'frontend/package-lock.json').read_text(encoding='utf-8'))
    for name,p in lock.get('packages',{}).items():
        if name: rows.append({'ecosystem':'npm','name':name.removeprefix('node_modules/'),'version':p.get('version',''),'license_metadata':p.get('license','UNKNOWN')})
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/'dependency_licenses.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['ecosystem','name','version','license_metadata']);w.writeheader();w.writerows(rows)
    mit=(ROOT/'frontend/ARCO_PRO_LICENSE').read_text(encoding='utf-8')
    mit=mit.replace('Copyright (c) 2021 Bytedance, Inc. and its affiliates.', 'Copyright (c) 2026 吴江彬')
    (OUT/'LICENSE_MIT_CANDIDATE.txt').write_text('DRAFT — NOT ACTIVE / 待所有者确认，仅针对有权授权的原创代码。\n许可边界见docs/LICENSE_SCOPE.md。\n\n'+mit,encoding='utf-8')
    print(json.dumps({'dependencies':len(rows),'unknown':sum(r['license_metadata']=='UNKNOWN' for r in rows),'candidate':str(OUT/'LICENSE_MIT_CANDIDATE.txt')},ensure_ascii=False))

if __name__=='__main__':main()
