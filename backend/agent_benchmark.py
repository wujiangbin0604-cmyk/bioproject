"""Matched real-data research benchmark: python -m backend.agent_benchmark --run-id ..."""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import shutil
import statistics
import time

import joblib
import numpy as np
from sklearn.metrics import balanced_accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedShuffleSplit
from threadpoolctl import threadpool_limits

from backend.app.agent.orchestrator import AgentOrchestrator
from backend.app.agent.provider import OpenAICompatibleProvider
from backend.app.agent.schemas import ResearchRequest
from backend.app.lab_config import atomic_json, read_json, limits
from backend.app.platform2.data import Datasets, digest
from backend.app.platform2.engine import runtime
from backend.app.platform2.jobs import Jobs
from backend.app.platform2.models import Models
from backend.app.services.lab_jobs import LabJobs
from backend.agent_reference import reference_modules, SNAPSHOT
from backend.benchmark_resources import BenchmarkJobs

ROOT = Path(__file__).resolve().parents[1]
ARMS = ('fixed', 'adaptive', 'llm', 'llm_reference')
METHODS = ['anova', 'variance', 'srg_v2', 'mrmr']
SEEDS = [7, 42, 2026]
BUDGETS = [2, 4]
DATASETS = ['gse4290', 'gse44076', 'gse45827']
TERMINAL = {'completed', 'failed', 'budget_exhausted', 'cancelled', 'paused'}


def hash_json(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def partition(y, groups, seed):
    """One sealed quarter per seed; related patients remain on the same side."""
    y = np.asarray(y)
    x = np.zeros((len(y), 1))
    if groups is None:
        train, test = next(StratifiedShuffleSplit(n_splits=1, test_size=.25, random_state=seed).split(x, y))
    else:
        groups = np.asarray(groups)
        train, test = next(StratifiedGroupKFold(n_splits=4, shuffle=True, random_state=seed).split(x, y, groups))
        if set(groups[train]) & set(groups[test]):
            raise ValueError('Outer patient overlap')
    if set(y[train]) != set(y) or set(y[test]) != set(y):
        raise ValueError('Outer partition must contain every class')
    if set(train) & set(test) or len(train) + len(test) != len(y):
        raise ValueError('Invalid outer partition')
    return {'development': train.tolist(), 'holdout': test.tolist(), 'seed': seed,
            'group_overlap': 0, 'splitter': 'StratifiedGroupKFold/4' if groups is not None else 'StratifiedShuffleSplit/0.25'}


def make_cases(datasets, seeds, budgets, arms):
    cells = list(itertools.product(datasets, seeds, budgets))
    random.Random(20261206).shuffle(cells)
    cases = []
    for i, (dataset, seed, budget) in enumerate(cells):
        # Counterbalance execution order within matched cells.
        order = list(arms[i % len(arms):]) + list(arms[:i % len(arms)])
        for arm in order:
            cell = f'{dataset}-s{seed}-b{budget}'
            cases.append(dict(case_id=cell + '-' + arm, cell=cell, dataset_id=dataset,
                              seed=seed, budget=budget, arm=arm))
    return cases


def create_protocol(root, datasets, seeds, budgets, arms):
    source = Datasets(root)
    snapshots, partitions = {}, {}
    for key in datasets:
        data = source.load(key)
        meta = data.metadata
        snapshots[key] = {k: meta[k] for k in ['dataset_id', 'version', 'samples', 'features',
                                               'classes', 'class_counts', 'matrix_sha256', 'samples_sha256', 'split_protocol']}
        for seed in seeds:
            partitions[f'{key}-s{seed}'] = partition(data.y, data.groups, seed)
    files = [ROOT / 'backend/agent_benchmark.py', ROOT / 'backend/agent_reference.py', ROOT/'backend/benchmark_resources.py', ROOT/'backend/reference/agent_v1_001.sql', *sorted((ROOT / 'backend/app/agent').glob('*.py')),
             *sorted((ROOT / 'backend/app/platform2').glob('*.py'))]
    return dict(schema_version=1, created_at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                datasets=snapshots, seeds=seeds, budgets=budgets, arms=arms, methods=METHODS,
                model='configured OpenAI-compatible provider', runtime=runtime(), folds=3,
                classifier_parameters={'c':1.0}, worker_limits=limits(),
                reference=dict(commit='f4668af', snapshot_sha256=digest(SNAPSHOT)) if 'llm_reference' in arms else None,
                resource_queue=dict(minimum_available_mb=limits()['minimum_available_memory_mb'],margin_mb=64,
                                    maximum_wait_seconds=90,trim='caller process working set only'),
                constraints=dict(target_macro_f1=.85, min_stability=.25, max_redundancy=.65,
                                 max_features=20, min_candidates=2, max_seconds=360, max_tool_calls=24),
                outer_evaluation='All search tasks are frozen before holdout prediction; quarter holdout per seed',
                evaluation_unit='paired dataset/seed/budget; aggregate within dataset before equal-weight dataset means',
                sources={p.relative_to(ROOT).as_posix(): digest(p) for p in files},
                cases=make_cases(datasets, seeds, budgets, arms), partitions=partitions)


def prepare_workspace(work, protocol, case):
    key, seed = case['dataset_id'], case['seed']
    source = Datasets(ROOT).load(key, protocol['datasets'][key]['version'])
    expected = protocol['datasets'][key]
    if source.metadata['matrix_sha256'] != expected['matrix_sha256'] or source.metadata['samples_sha256'] != expected['samples_sha256']:
        raise ValueError('Source data changed after protocol freeze')
    part = protocol['partitions'][f'{key}-s{seed}']
    cohort = work / 'cohorts' / f'{key}-s{seed}'
    cache = Datasets(cohort)
    if cache.info(key)['status'] != 'ready':
        tr = np.asarray(part['development'])
        spec = cache.definition(key)
        spec['split_protocol'] = 'Benchmark outer-development only; inner 3-fold ' + ('patient-group CV' if source.groups is not None else 'stratified CV')
        provenance = dict(source_sha256=hash_json([expected['matrix_sha256'], expected['samples_sha256'], part]),
                          source_dataset_version=expected['version'], source_matrix_sha256=expected['matrix_sha256'],
                          source_samples_sha256=expected['samples_sha256'], partition='outer-development',
                          partition_sha256=hash_json(part), source=spec['source_url'],
                          official_processing=source.metadata['provenance'].get('official_processing', []))
        cache.save(spec, source.X[tr], source.y[tr].tolist(), [source.sample_ids[i] for i in tr],
                   source.feature_names, source.groups[tr].tolist() if source.groups is not None else None,
                   provenance, [])
    workspace = work / 'workspaces' / case['case_id']
    for path in (cohort / 'datasets').rglob('*'):
        if not path.is_file():
            continue
        dest = workspace / path.relative_to(cohort)
        if not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            try:
                os.link(path, dest)
            except OSError:
                shutil.copy2(path, dest)
    return workspace


class MeteredProvider:
    name = 'openai-compatible'

    def __init__(self, root, reference=False):
        cls=reference_modules()[1] if reference else OpenAICompatibleProvider
        self.inner = cls(root)
        self.requests = []

    def decide(self, *args):
        started = time.monotonic()
        entry = {'request': len(self.requests) + 1, 'requested_model': self.inner.model}
        try:
            state, tools, *rest = args
            tools = json.loads(json.dumps(tools))
            for tool in tools:
                if tool['name'] == 'create_experiment':
                    tool['parameters']['properties']['c']['enum'] = [1.0]
            choice = self.inner.decide(state, tools, *rest)
            entry.update(tool=choice['name'], status='completed')
            return choice
        except Exception as exc:
            entry.update(status='failed', error_type=type(exc).__name__)
            raise
        finally:
            entry.update(seconds=time.monotonic() - started, usage=self.inner.last_usage,
                         response_model=self.inner.last_response_model, proposed_tools=self.inner.last_proposed_tools)
            self.requests.append(entry)


def service(workspace, provider, reference=False):
    jobs = BenchmarkJobs(workspace)
    # Benchmark workers use the same compute lease as the interactive laboratory.
    jobs.shared_runner = LabJobs(ROOT / 'results/lab_experiments')
    cls=reference_modules()[0] if reference else AgentOrchestrator
    engine=cls(workspace, Datasets(workspace), jobs, provider_factory=lambda _: provider)
    jobs.check_wait=lambda:[engine.check(key) for key in list(engine.threads)]
    return engine


def usage_summary(requests):
    result = dict(requests=len(requests), reported_requests=sum(r.get('usage') is not None for r in requests),
                  model_seconds=sum(r['seconds'] for r in requests))
    for key in ['prompt_tokens', 'completion_tokens', 'total_tokens', 'prompt_cache_hit_tokens', 'prompt_cache_miss_tokens']:
        values = [r['usage'][key] for r in requests if r.get('usage') is not None and key in r['usage']]
        result[key] = sum(values) if values else (0 if not requests else None)
    return result


def run_case(work, output, protocol, case):
    workspace = prepare_workspace(work, protocol, case)
    reference=case['arm']=='llm_reference'
    provider = MeteredProvider(ROOT,reference=reference) if case['arm'].startswith('llm') else None
    engine = service(workspace, provider,reference=reference)
    config = dict(protocol['constraints'], max_experiments=case['budget'], max_fits=4 * case['budget'])
    goal = ('在指定基因表达队列的开发样本中比较分类方案，使用任务指定的方法和分类器。'
            '在预算内比较至少两个候选；达到性能与稳定性要求后探索更少特征，结合冗余选择最终方案。'
            '读取真实实验结果并生成带实验引用的报告及工件。所有工具参数中的seed和folds使用任务设定。')
    prior_attempts=len(engine.memory.list())
    project=case['case_id']+(f'-retry{prior_attempts}' if prior_attempts else '')
    request = ResearchRequest(goal=goal, dataset_id=case['dataset_id'], seed=case['seed'],
                              project_id=project, methods=METHODS, algorithms=['linear_svc'],
                              mode='fixed' if case['arm'] == 'fixed' else 'adaptive', constraints=config)
    started = time.monotonic()
    task = engine.create(request)
    key = task['task_id']
    atomic_json(work / 'inflight.json', {**case, 'task_id': key})
    try:
        while key in engine.threads:
            if time.monotonic() - started > config['max_seconds'] + 90:
                engine.control(key, 'cancel')
                raise TimeoutError('Benchmark task exceeded deadline')
            time.sleep(.25)
        state = engine.memory.get(key)
        checks = []
        for ref in state['evidence']:
            path = engine.evidence.resolve(key, ref['path'])
            checks.append({'path': path.relative_to(work).as_posix(), 'sha256': ref['sha256'], 'bytes': ref['bytes']})
        path = work / 'states' / (case['case_id'] + '-' + key + '.json')
        atomic_json(path, state)
        attempts = [e for e in state['experiments'] if not e.get('reused')]
        valid_configs = all(e['configuration']['seed'] == case['seed'] and e['configuration']['folds'] == 3
                            and e['configuration']['repeats'] == 1 and e['configuration']['selection'] in METHODS
                            and e['configuration']['algorithms'] == ['linear_svc']
                            and e['configuration']['c'] == 1.0
                            and e['configuration']['k'] <= 20 for e in state['experiments'])
        paired_splits = len({e['split_sha256'] for e in state['experiments']}) <= 1
        report = (workspace / state['report']).read_text(encoding='utf-8') if state['report'] else ''
        report_ok = bool(report) and all(e['experiment_id'] in report for e in state['experiments'])
        record = dict(**case, task_id=key, status=state['status'], error=state['error'],
                      provider=state['provider'], target_met=state['evaluation']['target_met'],
                      best=state['evaluation']['best'], experiments=state['experiments'],
                      tool_calls=len(state['calls']), failed_tool_calls=sum(c['status'] != 'completed' for c in state['calls']),
                      tools=[{k: c[k] for k in ['name', 'arguments', 'status', 'elapsed_seconds', 'error']} for c in state['calls']],
                      experiment_count=state['experiment_attempts'], candidate_count=len(state['experiments']),
                      used_fits=state['used_fits'], runtime_seconds=state['elapsed_seconds'], wall_seconds=time.monotonic() - started,
                      resource_wait_seconds=engine.jobs.resource_wait_seconds,cache_trims=engine.jobs.cache_trims,
                      decisions=state['decisions'], plan=[{'name': p['name'], 'arguments': p['arguments']} for p in state['plans']],
                      search_guidance=state.get('search_guidance'), planning_rejections=state.get('planning_rejections',[]),
                      protocol_valid=valid_configs and paired_splits and len(attempts) == len(state['experiments']) == state['experiment_attempts'],
                      report_verified=report_ok, artifacts_verified=bool(checks), evidence=checks,
                      state_sha256=digest(path), state_path=path.relative_to(work).as_posix(),
                      provider_requests=provider.requests if provider else [],
                      usage=usage_summary(provider.requests if provider else []))
        record['research_completed'] = (record['status'] == 'completed' and record['candidate_count'] >= 2
                                        and record['report_verified'] and record['protocol_valid'])
        atomic_json(output / 'runs' / (case['case_id'] + '.json'), record)
        return record
    finally:
        engine.shutdown()


def frozen_choice(work, record):
    state = read_json(work / record['state_path'])
    if digest(work / record['state_path']) != record['state_sha256']:
        raise ValueError('Frozen search state changed')
    best = state['evaluation']['best']
    if best is None:
        return None, None
    experiment = next(e for e in state['experiments'] if e['experiment_id'] == best['experiment_id'])
    return best, experiment


def predict_outer(workspace, model_id, source, part):
    meta = Models(workspace).get(model_id)
    path = workspace / 'model_registry' / model_id / 'pipeline.joblib'
    model = joblib.load(path)
    test = np.asarray(part['holdout'])
    with threadpool_limits(limits=1):
        predictions = model.predict(source.X[test])
    truth = source.y[test]
    return dict(macro_f1=float(f1_score(truth, predictions, average='macro', zero_division=0)),
                balanced_accuracy=float(balanced_accuracy_score(truth, predictions)),
                confusion_matrix=confusion_matrix(truth, predictions, labels=sorted(set(source.y))).tolist(),
                labels=sorted(set(source.y)), samples=len(test), prediction_sha256=hash_json(predictions.tolist()),
                model_artifact_sha256=meta['artifact_sha256'])


def evaluate_outer(work, output, protocol, records):
    # Gate the complete search matrix before the first holdout prediction.
    if len(records) != len(protocol['cases']):
        raise ValueError('Complete all search cases before outer evaluation')
    seal = {'states': {r['case_id']: r['state_sha256'] for r in records}, 'protocol_sha256': hash_json(protocol)}
    path = output / 'search-seal.json'
    if path.exists() and read_json(path) != seal:
        raise ValueError('Search seal changed')
    atomic_json(path, seal)
    for record in records:
        result = output / 'outer' / (record['case_id'] + '.json')
        if result.exists():
            record['outer'] = read_json(result)
            continue
        best, _ = frozen_choice(work, record)
        if best is None:
            record['outer'] = None
            atomic_json(result, None)
            continue
        source = Datasets(ROOT).load(record['dataset_id'], protocol['datasets'][record['dataset_id']]['version'])
        part = protocol['partitions'][f"{record['dataset_id']}-s{record['seed']}"]
        outer = predict_outer(work / 'workspaces' / record['case_id'], best['model_id'], source, part)
        outer.update(experiment_id=best['experiment_id'], task_id=record['task_id'],
                     selected_k=best['n_features'], partition_sha256=hash_json(part), source_version=source.metadata['version'])
        record['outer'] = outer
        atomic_json(result, outer)


def metric_signature(experiment):
    return {'configuration': experiment['configuration'], 'split_sha256': experiment['split_sha256'],
            'results': [{k: r[k] for k in ['algorithm', 'macro_f1', 'macro_f1_std', 'n_features',
                                          'jaccard_mean', 'mean_abs_correlation']} for r in experiment['results']]}


def reproduce(work, output, protocol, records):
    replays = []
    for record in records:
        if not record['arm'].startswith('llm') or record['best'] is None:
            continue
        dest = output / 'replays' / (record['case_id'] + '.json')
        if dest.exists():
            replays.append(read_json(dest))
            continue
        best, original = frozen_choice(work, record)
        workspace = work / 'workspaces' / record['case_id']
        engine = service(workspace, None)
        try:
            config = original['configuration']
            state = engine.jobs.start(dict(kind='experiment', agent=True, dataset_id=record['dataset_id'],
                                           dataset_version=original['dataset_version'], experiment_config=config))
            key = state['task_id']
            started = time.monotonic()
            while True:
                state = engine.jobs.get(key)
                if state['status'] in {'completed', 'failed', 'cancelled'} and key not in engine.jobs.processes:
                    break
                if time.monotonic() - started > 600:
                    engine.jobs.cancel(key)
                    raise TimeoutError('Frozen configuration replay exceeded deadline')
                time.sleep(.25)
            if state['status'] != 'completed':
                raise ValueError(state['error'])
            replay = engine.executor.summary(key)
            signature_equal = metric_signature(replay) == metric_signature(original)
            selection_equal = digest(workspace / 'experiment_runs' / key / 'selection_sets.json') == digest(workspace / 'experiment_runs' / original['experiment_id'] / 'selection_sets.json')
            source = Datasets(ROOT).load(record['dataset_id'], protocol['datasets'][record['dataset_id']]['version'])
            part = protocol['partitions'][f"{record['dataset_id']}-s{record['seed']}"]
            outer = predict_outer(workspace, replay['results'][0]['model_id'], source, part)
            exact = signature_equal and selection_equal and outer['prediction_sha256'] == record['outer']['prediction_sha256']
            item = dict(case_id=record['case_id'], source_task_id=record['task_id'],
                        source_experiment_id=original['experiment_id'], replay_experiment_id=key,
                        exact=exact, metrics_and_splits_exact=signature_equal, selections_exact=selection_equal,
                        outer_predictions_exact=outer['prediction_sha256'] == record['outer']['prediction_sha256'],
                        used_fits=4, runtime_seconds=time.monotonic() - started,
                        source_signature=metric_signature(original), replay_signature=metric_signature(replay))
            atomic_json(dest, item)
            replays.append(item)
            print(json.dumps({'replay': record['case_id'], 'exact': exact}), flush=True)
        finally:
            engine.shutdown()
    return replays


def mean(values):
    return statistics.mean(values) if values else None


def summarize(protocol, records, replays):
    groups = []
    for key, budget, arm in itertools.product(protocol['datasets'], protocol['budgets'], protocol['arms']):
        rs = [r for r in records if (r['dataset_id'], r['budget'], r['arm']) == (key, budget, arm)]
        outer = [r['outer']['macro_f1'] for r in rs if r.get('outer')]
        groups.append(dict(dataset_id=key, budget=budget, arm=arm, tasks=len(rs),
                           completion_rate=mean([r['status'] == 'completed' for r in rs]),
                           research_completion_rate=mean([r['research_completed'] for r in rs]),
                           goal_rate=mean([r['target_met'] for r in rs]),
                           outer_f1_mean=mean(outer), outer_f1_std=statistics.stdev(outer) if len(outer) > 1 else None,
                           inner_f1_mean=mean([r['best']['macro_f1'] for r in rs if r['best']]),
                           k_mean=mean([r['best']['n_features'] for r in rs if r['best']]),
                           tool_calls_mean=mean([r['tool_calls'] for r in rs]),
                           experiments_mean=mean([r['experiment_count'] for r in rs]),
                           used_fits_mean=mean([r['used_fits'] for r in rs]),
                           runtime_seconds_mean=mean([r['runtime_seconds'] for r in rs]),
                           model_requests=sum(r['usage']['requests'] for r in rs),
                           total_tokens=sum(r['usage']['total_tokens'] or 0 for r in rs),
                           token_usage_reported_requests=sum(r['usage']['reported_requests'] for r in rs)))
    indexed = {(r['cell'], r['arm']): r for r in records}
    pairs = []
    for r in records:
        fixed = indexed.get((r['cell'], 'fixed'))
        if r['arm'] == 'fixed' or fixed is None or not r.get('outer') or not fixed.get('outer'):
            continue
        pairs.append(dict(case_id=r['case_id'], dataset_id=r['dataset_id'], seed=r['seed'], budget=r['budget'],
                          arm=r['arm'], outer_f1_delta=r['outer']['macro_f1'] - fixed['outer']['macro_f1'],
                          selected_k_delta=r['best']['n_features'] - fixed['best']['n_features'],
                          runtime_seconds_delta=r['runtime_seconds'] - fixed['runtime_seconds']))
    comparisons = []
    for arm in protocol['arms']:
        if arm == 'fixed':
            continue
        ps = [p for p in pairs if p['arm'] == arm]
        dataset_means = {d: mean([p['outer_f1_delta'] for p in ps if p['dataset_id'] == d]) for d in protocol['datasets']}
        comparisons.append(dict(arm=arm, matched_pairs=len(ps), dataset_mean_deltas=dataset_means,
                                equal_weight_dataset_delta=mean([x for x in dataset_means.values() if x is not None]),
                                wins=sum(p['outer_f1_delta'] > .005 for p in ps),
                                ties=sum(abs(p['outer_f1_delta']) <= .005 for p in ps),
                                losses=sum(p['outer_f1_delta'] < -.005 for p in ps)))
    upgrade=[]
    for r in records:
        old=indexed.get((r['cell'],'llm_reference'))
        if r['arm']=='llm' and old is not None:
            upgrade.append(dict(cell=r['cell'],dataset_id=r['dataset_id'],seed=r['seed'],budget=r['budget'],
                old_target=old['target_met'],new_target=r['target_met'],
                old_experiments=old['experiment_count'],new_experiments=r['experiment_count'],
                old_runtime=old['runtime_seconds'],new_runtime=r['runtime_seconds'],
                outer_f1_delta=r['outer']['macro_f1']-old['outer']['macro_f1'] if r.get('outer') and old.get('outer') else None))
    return dict(expected_tasks=len(protocol['cases']), recorded_tasks=len(records),
                completed_tasks=sum(r['status'] == 'completed' for r in records),
                research_completed_tasks=sum(r['research_completed'] for r in records),
                goal_achieved_tasks=sum(r['target_met'] for r in records),
                protocol_valid_tasks=sum(r['protocol_valid'] for r in records),
                artifact_verified_tasks=sum(r['artifacts_verified'] for r in records),
                experiments=sum(r['experiment_count'] for r in records), used_fits=sum(r['used_fits'] for r in records),
                tool_calls=sum(r['tool_calls'] for r in records),
                model_usage=usage_summary([p for r in records for p in r['provider_requests']]),
                replays=len(replays), exact_replays=sum(r['exact'] for r in replays),
                groups=groups, comparisons=comparisons, paired_results=pairs, upgrade_pairs=upgrade)


def write_report(output, protocol, records, summary):
    atomic_json(output / 'results.json', records)
    atomic_json(output / 'summary.json', summary)
    columns = ['case_id', 'dataset_id', 'seed', 'budget', 'arm', 'task_id', 'status', 'research_completed',
               'target_met', 'protocol_valid', 'tool_calls', 'failed_tool_calls', 'experiment_count',
               'used_fits', 'runtime_seconds', 'inner_f1', 'selected_k', 'outer_f1', 'model_requests', 'total_tokens']
    with (output / 'results.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        for r in records:
            row = {k: r[k] for k in columns if k in r}
            row.update(inner_f1=r['best']['macro_f1'] if r['best'] else None,
                       selected_k=r['best']['n_features'] if r['best'] else None,
                       outer_f1=r['outer']['macro_f1'] if r.get('outer') else None,
                       model_requests=r['usage']['requests'], total_tokens=r['usage']['total_tokens'])
            writer.writerow(row)
    lines = ['# 多数据集科研 Agent 对照实验', '',
             f"固定设计：{len(protocol['datasets'])} 个 GEO 队列 × {len(protocol['seeds'])} 个种子 × {len(protocol['budgets'])} 档预算 × {len(protocol['arms'])} 种策略，共 {summary['expected_tasks']} 个搜索任务。", '',
             '固定流程依次比较 ANOVA、Variance、SRG-R、mRMR；动态规则按反馈减少 K 或切换方法；LLM 策略使用配置的真实模型逐轮选择工具。三组共享方法与分类器集合、开发样本、CV 划分、目标、特征上限和计算预算。每个任务采用独立项目，首次搜索重新计算。', '',
             '每个种子预留约四分之一样本，GSE44076 按患者分组。全部搜索状态冻结后统一评价保留样本；保留结果由独立评测程序计算。GEO 官方上游预处理沿用源矩阵。不同种子与预算之间存在样本复用，汇总先在队列内求均值，再等权跨队列汇总。', '',
             f"任务完成 {summary['completed_tasks']}/{summary['recorded_tasks']}，完成至少两个候选及证据报告 {summary['research_completed_tasks']}/{summary['recorded_tasks']}，开发目标达到 {summary['goal_achieved_tasks']}/{summary['recorded_tasks']}。", '',
             '|队列|实验预算|策略|保留 Macro-F1 均值±SD|开发 F1|K|实验数|工具数|秒|',
             '|---|---:|---|---:|---:|---:|---:|---:|---:|']
    def fmt(value, digits=3):
        return f'{value:.{digits}f}' if value is not None else '—'
    for g in summary['groups']:
        lines.append(f"|{g['dataset_id']}|{g['budget']}|{g['arm']}|{fmt(g['outer_f1_mean'])} ± {fmt(g['outer_f1_std'])}|{fmt(g['inner_f1_mean'])}|{fmt(g['k_mean'],1)}|{fmt(g['experiments_mean'],1)}|{fmt(g['tool_calls_mean'],1)}|{fmt(g['runtime_seconds_mean'],2)}|")
    lines += ['', '## 相同任务的配对结果', '', '胜负按保留 Macro-F1 差值 ±0.005 划分，相邻范围计为持平。', '']
    for c in summary['comparisons']:
        lines.append(f"- {c['arm']} 相对 fixed：{c['matched_pairs']} 对，胜/平/负 {c['wins']}/{c['ties']}/{c['losses']}；等权队列平均差 {fmt(c['equal_weight_dataset_delta'],5)}。各队列平均差：" + '，'.join(f'{d} {fmt(v,5)}' for d,v in c['dataset_mean_deltas'].items()) + '。')
    usage = summary['model_usage']
    lines += ['', '## 计算、模型调用与复现', '',
              f"搜索产生 {summary['experiments']} 次新实验，预留 {summary['used_fits']} 次分类器拟合，共 {summary['tool_calls']} 次工具调用。", '',
              f"模型请求 {usage['requests']} 次，服务端返回用量 {usage['reported_requests']} 次；报告的输入 tokens {usage['prompt_tokens']}、输出 tokens {usage['completion_tokens']}、总 tokens {usage['total_tokens']}。用量记录保留缓存命中字段，费用可按实际服务账单核算。", '',
              f"每个 LLM 任务的冻结最终配置重新运行，完成 {summary['replays']} 次独立重算，其中 {summary['exact_replays']} 次精确复现 CV 指标、划分、选择名单与保留预测。重算另行计费量与运行时间保存在 replays/。", '',
              '## 证据入口', '',
              '- protocol.json：执行前固定的设计、数据版本、种子、预算、顺序与源码摘要。',
              '- search-seal.json：所有搜索状态的摘要；生成后进入保留评价阶段。',
              '- results.csv / results.json：逐任务完成情况、指标、调用、成本与实验 ID。',
              '- runs/、outer/、replays/：搜索记录、保留评价和配置重算记录。',
              '- verification.json：数据、工件、预算、配对协议与复现核对。',
              '- 本机 benchmark_runs/：开发矩阵、逐折工件、注册模型、科研记忆和完整状态。', '']
    (output / 'REPORT.md').write_text('\n'.join(lines), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-id', required=True)
    parser.add_argument('--datasets', nargs='+', choices=DATASETS, default=DATASETS)
    parser.add_argument('--seeds', nargs='+', type=int, default=SEEDS)
    parser.add_argument('--budgets', nargs='+', type=int, choices=[2, 4], default=BUDGETS)
    parser.add_argument('--arms', nargs='+', choices=ARMS, default=list(ARMS[:3]))
    parser.add_argument('--plan-only', action='store_true')
    args = parser.parse_args()
    if not args.run_id.replace('-', '').replace('_', '').isalnum():
        parser.error('run-id must contain letters, numbers, hyphens or underscores')
    work, output = ROOT / 'benchmark_runs' / args.run_id, ROOT / 'reports/agent3/benchmark' / args.run_id
    output.mkdir(parents=True, exist_ok=True)
    manifest = work / 'protocol-private.json'
    if not manifest.exists() and any((output/'runs').glob('*.json')):
        parser.error('Published results already exist; use a new run-id for a new workspace')
    if manifest.exists():
        protocol = read_json(manifest)
        if (list(protocol['datasets']), protocol['seeds'], protocol['budgets'], protocol['arms']) != (args.datasets, args.seeds, args.budgets, args.arms):
            parser.error('Resume must use the original experimental axes')
        for path, sha in protocol['sources'].items():
            if digest(ROOT / path) != sha:
                parser.error('Source changed after protocol freeze: ' + path)
    else:
        protocol = create_protocol(ROOT, args.datasets, args.seeds, args.budgets, args.arms)
        atomic_json(manifest, protocol)
    public = {k: v for k, v in protocol.items() if k != 'partitions'}
    public['partitions'] = {k: {'sha256': hash_json(v), 'development_samples': len(v['development']),
                                'holdout_samples': len(v['holdout']), 'group_overlap': v['group_overlap'], 'splitter': v['splitter']}
                            for k, v in protocol['partitions'].items()}
    atomic_json(output / 'protocol.json', public)
    if args.plan_only:
        print(json.dumps({'planned_tasks': len(protocol['cases']), 'protocol': str(output / 'protocol.json')}))
        return
    if 'llm' in args.arms:
        OpenAICompatibleProvider(ROOT)  # Validate configuration without copying credentials.
    records = []
    for case in protocol['cases']:
        record_file = output / 'runs' / (case['case_id'] + '.json')
        record = read_json(record_file) if record_file.exists() else run_case(work, output, protocol, case)
        if any('资源等待超时' in (c.get('error') or '') for c in record['tools']):
            atomic_json(output/'resource_interruptions'/(case['case_id']+'-'+record['task_id']+'.json'),record)
            record_file.unlink()
            raise RuntimeError('资源条件中断评测，使用同一命令可恢复；资源尝试单独归档')
        records.append(record)
        print(json.dumps({'search': len(records), 'total': len(protocol['cases']), 'case': case['case_id'],
                          'status': record['status'], 'experiments': record['experiment_count'],
                          'goal': record['target_met'], 'seconds': round(record['runtime_seconds'], 2)}), flush=True)
    evaluate_outer(work, output, protocol, records)
    replays = reproduce(work, output, protocol, records)
    summary = summarize(protocol, records, replays)
    write_report(output, public, records, summary)
    verification = dict(all_cases_recorded=len(records) == len(protocol['cases']),
                        protocol_valid=all(r['protocol_valid'] for r in records),
                        artifact_digests_verified=all(r['artifacts_verified'] for r in records),
                        report_references_verified=all(r['report_verified'] for r in records),
                        search_sealed_before_outer=(output / 'search-seal.json').is_file(),
                        reproducibility_exact=all(r['exact'] for r in replays),
                        all_llm_choices_replayed=len(replays) == sum(r['arm'].startswith('llm') and r['best'] is not None for r in records),
                        budget_respected=all(r['experiment_count'] <= r['budget'] and r['used_fits'] <= r['budget']*4 and r['tool_calls'] <= 24 for r in records))
    atomic_json(output / 'verification.json', verification)
    print(json.dumps({'finished': str(output), 'verification': verification}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
