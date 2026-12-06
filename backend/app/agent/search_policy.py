"""Development-result-only search agenda and bounded completion conditions."""


class SearchPolicy:
    def advise(self, state):
        req = state['request']; limits = req['constraints']
        calls = state['calls']; evaluation = state.get('evaluation') or {}
        candidates = evaluation.get('candidates', [])
        best = evaluation.get('best')
        completed = {c['name'] for c in calls if c['status'] == 'completed'}
        attempted = {(c['arguments'].get('selection'), c['arguments'].get('k'))
                     for c in calls if c['name'] == 'create_experiment'
                     and (c['status']=='completed' or c.get('experiment_id'))}
        remaining = dict(experiments=max(0, limits['max_experiments'] - state['experiment_attempts']),
                         fits=max(0, limits['max_fits'] - state['used_fits']),
                         tools=max(0, limits['max_tool_calls'] - len(calls)),
                         seconds=max(0, limits['max_seconds'] - state['elapsed_seconds']))
        deficits = [key for key, value in (best or {}).get('checks', {}).items() if not value]
        result = dict(phase='finalize', remaining=remaining, deficits=deficits,
                      suggestions=[], allowed_tools=[], finish_allowed=False, reason='整理真实实验及证据')

        def phase(name, tools, reason, suggestions=None):
            result.update(phase=name, allowed_tools=tools, reason=reason, suggestions=suggestions or [])
            return result

        if not state['dataset_id']:
            return phase('discover', ['list_datasets', 'inspect_dataset'], '选择并绑定数据集')
        if not state['dataset_version']:
            return phase('bind', ['inspect_dataset'] if 'inspect_dataset' not in completed else ['import_dataset'], '绑定真实数据版本')
        if 'analyze_data_quality' not in completed:
            return phase('quality', ['analyze_data_quality'], '核对当前开发矩阵质量')
        fit_cost = (req['folds'] + 1) * len(req['algorithms'])
        can_fit = remaining['experiments'] > 0 and remaining['fits'] >= fit_cost and remaining['tools'] > 2 and remaining['seconds'] > 0
        suggestions = []

        def propose(method, k, reason):
            if (method, k) not in attempted and (method, k) not in {(p['arguments']['selection'], p['arguments']['k']) for p in suggestions}:
                suggestions.append(dict(name='create_experiment', arguments=dict(dataset_id=state['dataset_id'],
                    selection=method, k=k, algorithms=req['algorithms'], seed=req['seed'], folds=req['folds']), reason=reason))

        feasible = [r for r in candidates if r['target_met']]
        if feasible:
            compact=min(feasible,key=lambda r:(r['n_features'],-r['macro_f1']))
            result['compact_candidate']={key:compact[key] for key in ['experiment_id','n_features','macro_f1']}
            if compact['n_features']==1 and len(state['experiments'])>=limits.get('min_candidates',1):
                can_fit=False
                result['stop_reason']='feature_lower_bound'
        # Robustness is measured before treating a candidate as fully feasible.
        probe_cost = req['folds'] * len(req['algorithms'])
        pending = [r for r in candidates if r.get('worst_mean_drop') is None
                   and all(value for key, value in r['checks'].items() if key != 'robustness')]
        if limits.get('max_robustness_drop') is not None and pending and remaining['fits'] >= probe_cost and remaining['tools'] > 2:
            ids = list(dict.fromkeys(r['experiment_id'] for r in pending))
            return phase('robustness', ['evaluate_robustness'], '评价其余目标合格候选的扰动退化',
                         [dict(name='evaluate_robustness', arguments={'experiment_id':key}, reason='补齐鲁棒性证据') for key in ids])
        if can_fit or not state['experiments'] and remaining['experiments'] > 0:
            if feasible:
                compact = min(feasible, key=lambda r:(r['n_features'], -r['macro_f1']))
                exp = next(e for e in state['experiments'] if e['experiment_id'] == compact['experiment_id'])
                method = exp['configuration']['selection']; upper = compact['n_features']
                failed = [r['n_features'] for r in candidates if not r['target_met'] and r['n_features'] < upper
                          and next(e for e in state['experiments'] if e['experiment_id']==r['experiment_id'])['configuration']['selection']==method]
                lower = max(failed, default=0)
                if upper - lower > 1:
                    propose(method, max(1, (upper + lower)//2), '全部目标合格，保留当前方案并检验更少特征')
            methods = list(req['methods'])
            if not feasible:
                priorities = (['variance', 'mrmr', 'srg_v2'] if 'redundancy' in deficits else
                              ['variance', 'srg_v2', 'mrmr'] if 'stability' in deficits else methods)
                methods.sort(key=lambda m: priorities.index(m) if m in priorities else len(priorities)+req['methods'].index(m))
            for method in methods:
                propose(method, limits['max_features'], '针对当前未达约束比较另一种筛选方法' if deficits else '建立同预算方法比较')
            if not feasible and not suggestions and best:
                exp = next(e for e in state['experiments'] if e['experiment_id']==best['experiment_id'])
                for k in [best['n_features']//2, (best['n_features']+limits['max_features'])//2]:
                    if k >= 1:
                        propose(exp['configuration']['selection'], k, '已覆盖筛选方法，检验特征预算的变化')
            if suggestions:
                return phase('search', ['create_experiment'],
                             '剩余预算可用于未达目标' if deficits else '探索合格的紧凑候选', suggestions)
        result.setdefault('stop_reason', ('experiment_budget' if not remaining['experiments'] else
                                 'fit_budget' if remaining['fits'] < fit_cost else
                                 'tool_budget' if remaining['tools'] <= 2 else 'search_space_covered'))
        if 'generate_research_report' not in completed:
            return phase('report', ['generate_research_report'], '保存当前候选、目标检查和停止原因')
        if 'export_research_artifacts' not in completed:
            return phase('export', ['export_research_artifacts'], '导出真实实验工件')
        result.update(phase='complete', finish_allowed=True, allowed_tools=[], reason='计划完成，研究证据已保存')
        return result

    def validate(self, guidance, choice):
        name = choice.get('name')
        if name is None:
            return guidance['finish_allowed']
        if name not in guidance['allowed_tools']:
            return False
        if guidance['phase'] == 'search':
            args = choice['arguments']
            return any((args.get('selection', 'anova'), args.get('k', 50)) ==
                       (s['arguments']['selection'], s['arguments']['k']) for s in guidance['suggestions'])
        if guidance['phase'] == 'robustness':
            return any(choice['arguments'].get('experiment_id') == s['arguments']['experiment_id'] for s in guidance['suggestions'])
        return True
