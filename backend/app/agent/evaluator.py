class ResultEvaluator:
    def evaluate(self, state):
        c=state['request']['constraints']
        candidates=[]
        robustness={}
        for call in state['calls']:
            if call['name']=='evaluate_robustness' and call['status']=='completed':
                out=call['output']
                for algorithm in {p['algorithm'] for p in out['curves']}:
                    robustness[(out['experiment_id'],algorithm)]=max(p['drop'] for p in out['curves'] if p['algorithm']==algorithm)
        for e in state['experiments']:
            for r in e['results']:
                drop=robustness.get((e['experiment_id'],r['algorithm']))
                checks={'performance':r['macro_f1']>=c['target_macro_f1'], 'features':r['n_features']<=c['max_features'],
                    'stability':c['min_stability'] is None or r['jaccard_mean'] is not None and r['jaccard_mean']>=c['min_stability'],
                    'redundancy':c['max_redundancy'] is None or r['mean_abs_correlation'] is not None and r['mean_abs_correlation']<=c['max_redundancy'],
                    'robustness':c['max_robustness_drop'] is None or drop is not None and drop<=c['max_robustness_drop']}
                candidates.append({**r,'experiment_id':e['experiment_id'],'checks':checks,'target_met':all(checks.values()),'worst_mean_drop':drop})
        candidates.sort(key=lambda r:(not r['target_met'],-sum(r['checks'].values()),-round(r['macro_f1']/0.005),r['n_features'],r['mean_abs_correlation'] or 0,r['fit_seconds']))
        return {'target_met':bool(candidates and candidates[0]['target_met']), 'best':candidates[0] if candidates else None,
                'candidates':candidates,'scope':'开发集内部验证；0.005 F1 档内按特征数、冗余和成本排序；无独立保留集分数'}
