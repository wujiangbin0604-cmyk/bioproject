"""Reproducible baseline/adaptive policy used for offline execution and comparison tests."""
import json
import re

def understand(request):
    data=request.model_dump()
    goal=request.goal.lower()
    for accession in ['pancan','gse4290','gse44076','gse45827']:
        if not request.dataset_id and accession in goal:
            data['dataset_id']=accession
    match=re.search(r'(?:最多|不超过|上限)\s*(\d+)\s*(?:个)?(?:基因|特征)|top\s*(\d+)',goal)
    if not match:
        match=re.search(r'(\d+)\s*(?:个)?(?:基因|特征)',goal)
    if match:
        value=int(next(g for g in match.groups() if g is not None))
        if 1<=value<=500:
            data['constraints']['max_features']=min(value,request.constraints.max_features)
    match=re.search(r'(?:f1|性能|准确率)\s*(?:达到|>=|≥|目标|为)?\s*(0\.\d+|\d{2,3}%)',goal)
    if match:
        value=float(match[1].rstrip('%'))/(100 if '%' in match[1] else 1)
        data['constraints']['target_macro_f1']=max(value,request.constraints.target_macro_f1)
    for field,pattern in [('min_stability',r'(?:稳定性|jaccard)\s*(?:达到|>=|≥|至少|目标|为)?\s*(0\.\d+|1\.0)'),
                          ('max_redundancy',r'冗余\s*(?:<=|≤|不超过|最多|为)?\s*(0\.\d+|1\.0)'),
                          ('max_robustness_drop',r'退化\s*(?:<=|≤|不超过|最多|为)?\s*(0\.\d+|1\.0)')]:
        found=re.search(pattern,goal)
        if found:
            value=float(found[1]); old=data['constraints'][field]
            data['constraints'][field]=value if old is None else max(old,value) if field=='min_stability' else min(old,value)
    methods=[]
    for pattern,method in [(r'anova','anova'),(r'variance|方差','variance'),(r'coefficient|系数','coefficient'),
                           (r'srg','srg' if '原版' in goal else 'srg_v2'),(r'mrmr','mrmr')]:
        found=re.search(pattern,goal)
        if found:
            methods.append((found.start(),method))
    if methods:
        data['methods']=[method for _,method in sorted(methods)]
    found=re.search(r'(?:最多|不超过)\s*(\d+)\s*次?\s*实验',goal)
    if found and 1<=int(found[1])<=20:
        data['constraints']['max_experiments']=min(int(found[1]),request.constraints.max_experiments)
    # Explicit numerical requirements remain available in the form/API.
    if any(word in goal for word in ['噪声','缺失','鲁棒','robust']):
        if data['constraints']['max_robustness_drop'] is None:
            data['constraints']['max_robustness_drop']=.1
    return type(request).model_validate(data)

class AdaptivePlanner:
    def next(self,s,datasets):
        req=s['request']; calls=s['calls']; c=req['constraints']
        done=lambda n:any(x['name']==n and x['status']=='completed' for x in calls)
        step=lambda n,a,r:dict(name=n,arguments=a,reason=r)
        if not done('list_datasets'):
            return step('list_datasets',{},'检查可用数据集与真实导入状态')
        dataset=s['dataset_id']
        if not dataset:
            ready=[d for d in datasets if d['status']=='ready']
            if not ready:
                raise ValueError('没有已导入数据。请指定数据集并在数据集中心导入官方矩阵')
            dataset=min(ready,key=lambda d:d['samples']*d['features'])['dataset_id']
        if not done('inspect_dataset'):
            return step('inspect_dataset',{'dataset_id':dataset},'绑定来源、版本与验证协议')
        if not s['dataset_version']:
            return step('import_dataset',{'dataset_id':dataset,'download':False},'使用本地官方源文件导入数据')
        for tool,reason in [('analyze_data_quality','核验矩阵完整性与样本质量'),('analyze_gene_expression','查看真实开发集表达结构')]:
            if not done(tool):
                return step(tool,{'dataset_id':dataset},reason)
        attempts=[x for x in calls if x['name']=='create_experiment']
        def candidate(method,k,reason):
            config=dict(dataset_id=dataset,selection=method,k=k,folds=req['folds'],seed=req['seed'],algorithms=req['algorithms'])
            signature=lambda a:(a.get('selection'),a.get('k'))
            if any(signature(x['arguments'])==signature(config) for x in attempts):
                return None
            return step('create_experiment',config,reason)
        if len(attempts)<c['max_experiments']:
            if req['mode']=='fixed':
                for method in req['methods']:
                    choice=candidate(method,c['max_features'],'固定工作流：按预先列出的方法执行相同特征预算')
                    if choice:
                        return choice
            else:
                if not attempts:
                    return candidate(req['methods'][0],c['max_features'],'建立特征预算内的分类基线')
                ev=s.get('evaluation') or {}; best=ev.get('best')
                if best and best['macro_f1']>=c['target_macro_f1'] and best['n_features']>1 and (c['min_stability'] is None or best['checks']['stability']):
                    old=next(e for e in s['experiments'] if e['experiment_id']==best['experiment_id'])
                    choice=candidate(old['configuration']['selection'],max(1,best['n_features']//2),'性能已达到目标，检验更少特征是否仍可满足要求')
                    if choice:
                        return choice
                for method in req['methods']:
                    choice=candidate(method,c['max_features'],'根据已测性能、稳定性与冗余比较另一种选择策略')
                    if choice:
                        return choice
        if s['experiments']:
            ids=[e['experiment_id'] for e in s['experiments']]
            if len(ids)>1 and not done('compare_experiments'):
                return step('compare_experiments',{'experiment_ids':ids[:12]},'在相同开发划分比较所有候选')
            best=(s.get('evaluation') or {}).get('best')
            exp=best['experiment_id'] if best else ids[0]
            for name in ['analyze_feature_stability','analyze_feature_redundancy']:
                if not done(name):
                    return step(name,{'experiment_id':exp},'核对候选的稳定性与冗余证据')
            if c['max_robustness_drop'] is not None:
                for exp in ids:
                    if not any(x['name']=='evaluate_robustness' and x['arguments'].get('experiment_id')==exp for x in calls):
                        return step('evaluate_robustness',{'experiment_id':exp},'按相同验证折比较噪声与缺失条件下的性能退化')
        if not done('generate_research_report'):
            return step('generate_research_report',{},'汇总真实指标、未达目标与工件引用')
        if not done('export_research_artifacts'):
            return step('export_research_artifacts',{},'导出可复核证据与校验清单')
        return None
