"""Reaggregate published tasks and confusion matrices, using only Python stdlib.
Usage: python scripts/recompute_submission_statistics.py PATH_TO_EXTRACTED_RELEASE_OR_REPOSITORY
This verifies public aggregates; it does not rerun training or the 36 replays.
"""
from pathlib import Path
from statistics import mean
import json,sys
root=Path(sys.argv[1]);b=root/'reports/agent3/benchmark/search-v2-20261206-final'
r=json.loads((b/'results.json').read_text(encoding='utf8'))
assert len(r)==len({x['case_id'] for x in r})==72
for x in r:
    c=x['outer']['confusion_matrix'];n=len(c)
    f=mean(2*c[i][i]/(sum(c[i])+sum(row[i] for row in c)) for i in range(n))
    assert abs(f-x['outer']['macro_f1'])<1e-12
    v=x['best'];goal=v['macro_f1']>=.85 and v['n_features']<=20 and v['jaccard_mean']>=.25 and v['mean_abs_correlation']<=.65
    assert goal==x['target_met']
arms={}
for a in ['fixed','adaptive','llm_reference','llm']:
    g=[x for x in r if x['arm']==a]
    arms[a]={'tasks':len(g),'goals':sum(x['target_met'] for x in g),'experiments':sum(x['experiment_count'] for x in g),'tokens':sum(sum(q.get('usage',{}).get('total_tokens',0) for q in x['provider_requests']) for x in g),'seconds':mean(x['runtime_seconds'] for x in g)}
paired=[]
for cell in sorted({x['cell'] for x in r}):
    g={x['arm']:x for x in r if x['cell']==cell};d=g['llm']['outer']['macro_f1']-g['llm_reference']['outer']['macro_f1'];paired.append((g['llm']['dataset_id'],d))
out={'scope':'published task records and confusion matrices only','arms':arms,'experiments':sum(x['experiment_count'] for x in r),'equal_weight_delta':mean(mean(d for ds,d in paired if ds==k) for k in sorted({ds for ds,d in paired})),'wins_ties_losses':[sum(d>.005 for _,d in paired),sum(abs(d)<=.005 for _,d in paired),sum(d<-.005 for _,d in paired)]}
print(json.dumps(out,ensure_ascii=False,indent=2))
