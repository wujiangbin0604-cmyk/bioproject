"""Bounded subprocess analysis. Selection, scaling and missing-value replacement fit training only."""
from collections import defaultdict
import numpy as np
from sklearn.metrics import f1_score
from threadpoolctl import threadpool_limits
from backend.app.lab_config import read_json, atomic_json
from backend.app.platform2.engine import pipeline
from .schemas import AgentExperimentConfig

def run_analysis(config, datasets, project, folder, publish):
    dataset=datasets.load(config['dataset_id'],config['dataset_version'])
    kind=config['analysis']
    if kind=='select_features':
        from backend.app.platform2.engine import FoldSelector
        from .selectors import ResearchSelector
        cls=ResearchSelector if config['selection'] in {'srg','srg_v2','mrmr'} else FoldSelector
        with threadpool_limits(limits=1):
            selector=cls(config['selection'],config['k'],config['seed']).fit(dataset.X,dataset.y)
        output={'features':[n for n,b in zip(dataset.feature_names,selector.get_support()) if b],
                'scope':'全部允许开发样本上的探索性选择；不作为验证性能证据'}
    elif kind=='evaluate_robustness':
        source=project/'experiment_runs'/config['experiment_id']
        result=read_json(source/'results.json')
        cfg=AgentExperimentConfig(**result['configuration'])
        split=read_json(source/'split_indices.json')
        rows=[]
        total=len(split)*len(cfg.algorithms)
        for algorithm in cfg.algorithms:
            for item in split:
                tr,va=np.asarray(item['train']),np.asarray(item['validation'])
                with threadpool_limits(limits=1):
                    model=pipeline(cfg,algorithm).fit(dataset.X[tr],dataset.y[tr])
                    clean=float(f1_score(dataset.y[va],model.predict(dataset.X[va]),average='macro',zero_division=0))
                    cols=np.flatnonzero(model.named_steps['select'].get_support())
                    # Paired conditions share full-feature noise/priorities across methods on identical folds.
                    rng=np.random.default_rng(cfg.seed+item['repeat']*1000+item['fold'])
                    noise=rng.standard_normal((len(va),dataset.X.shape[1]))
                    priorities=rng.random(dataset.X.shape[1])
                    std=np.std(dataset.X[tr],axis=0)
                    median=np.median(dataset.X[tr],axis=0)
                    for strength in config['strengths']:
                        for mechanism in ['noise','missing']:
                            altered=dataset.X[va].copy()
                            if mechanism=='noise':
                                altered[:,cols]+=strength*noise[:,cols]*std[cols]
                            else:
                                dropped=cols[np.argsort(priorities[cols])[:max(1,int(np.ceil(len(cols)*strength)))]]
                                altered[:,dropped]=median[dropped]
                            value=float(f1_score(dataset.y[va],model.predict(altered),average='macro',zero_division=0))
                            rows.append(dict(algorithm=algorithm,repeat=item['repeat'],fold=item['fold'],
                                mechanism=mechanism,strength=strength,clean_macro_f1=clean,macro_f1=value,drop=clean-value))
                done=(cfg.algorithms.index(algorithm)*len(split)+split.index(item)+1)
                publish(progress=95*done/total,current_stage=f'真实扰动评价 {done}/{total}',completed_folds=done)
                atomic_json(folder/'perturbation_folds.json',rows)
        grouped=defaultdict(list)
        for row in rows:
            grouped[(row['algorithm'],row['mechanism'],row['strength'])].append(row)
        curves=[dict(algorithm=a,mechanism=m,strength=s,macro_f1=float(np.mean([r['macro_f1'] for r in rr])),
                     drop=float(np.mean([r['drop'] for r in rr]))) for (a,m,s),rr in grouped.items()]
        output={'experiment_id':config['experiment_id'],'curves':curves,'folds':rows,
                'worst_mean_drop':max(c['drop'] for c in curves),
                'scope':'相同开发集CV划分；仅扰动验证折选中特征；噪声按训练标准差缩放；缺失整列用训练中位数替换；不读取保留集',
                'split_sha256':result['split_sha256']}
    else:
        raise ValueError('未知分析任务')
    output.update(dataset_id=config['dataset_id'],dataset_version=config['dataset_version'])
    atomic_json(folder/'results.json',output)
    return output
