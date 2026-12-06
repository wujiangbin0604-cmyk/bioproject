"""Independently check a completed benchmark's saved evidence and predictions."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import joblib
import numpy as np
from sklearn.metrics import f1_score
from threadpoolctl import threadpool_limits
from backend.app.lab_config import atomic_json, read_json
from backend.app.platform2.data import Datasets, digest
from backend.app.platform2.models import Models


def hashed(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def verify(run_id):
    work = ROOT / 'benchmark_runs' / run_id
    public = ROOT / 'reports/agent3/benchmark' / run_id
    protocol = read_json(work / 'protocol-private.json')
    published = read_json(public / 'protocol.json')
    records = read_json(public / 'results.json')
    seal = read_json(public / 'search-seal.json')
    checks = []

    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        checks.append(name)

    expected = {c['case_id'] for c in protocol['cases']}
    check('exact_case_matrix', len(records) == len(expected) == len(protocol['cases']) and {r['case_id'] for r in records} == expected)
    check('search_protocol_seal', seal['protocol_sha256'] == hashed(protocol))
    check('search_state_seal', seal['states'] == {r['case_id']: r['state_sha256'] for r in records})
    for path, value in protocol['sources'].items():
        check('source:' + path, digest(ROOT / path) == value)
    if protocol.get('reference'):
        reference=ROOT/'reports/agent3/benchmark/md-20261206-final/source-snapshot.zip'
        check('reference_snapshot',digest(reference)==protocol['reference']['snapshot_sha256'])
        with zipfile.ZipFile(reference) as old:
            for name in old.namelist():
                if name.startswith('backend/app/platform2/'):
                    check('shared_classification_engine:'+name,
                          old.read(name).replace(b'\r\n',b'\n')==(ROOT/name).read_bytes().replace(b'\r\n',b'\n'))
    archive = public / 'source-snapshot.zip'
    if not archive.exists():
        with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED) as stream:
            for name in protocol['sources']:
                stream.writestr(name, (ROOT / name).read_bytes())
    with zipfile.ZipFile(archive) as stream:
        check('source_archive_members', set(stream.namelist()) == set(protocol['sources']))
        for name, value in protocol['sources'].items():
            check('archived_source:' + name, hashlib.sha256(stream.read(name)).hexdigest() == value)
    archive.with_suffix('.zip.sha256').write_text(f'{digest(archive)}  {archive.name}\n', encoding='ascii')
    for dataset_id in protocol['datasets']:
        source = Datasets(ROOT).load(dataset_id, protocol['datasets'][dataset_id]['version'])
        check('source_matrix:' + dataset_id, source.metadata['matrix_sha256'] == protocol['datasets'][dataset_id]['matrix_sha256'])
        for seed in protocol['seeds']:
            name = f'{dataset_id}-s{seed}'
            part = protocol['partitions'][name]
            train, test = np.asarray(part['development']), np.asarray(part['holdout'])
            check('partition_digest:' + name, hashed(part) == published['partitions'][name]['sha256'])
            check('outer_disjoint:' + name, not set(train) & set(test) and len(train) + len(test) == len(source.y))
            if source.groups is not None:
                check('outer_patient_disjoint:' + name, not set(source.groups[train]) & set(source.groups[test]))
            cohort = Datasets(work / 'cohorts' / name).load(dataset_id)
            check('development_labels:' + name, np.array_equal(cohort.y, source.y[train]))
            check('development_ids:' + name, cohort.sample_ids == [source.sample_ids[i] for i in train])
            exact = all(np.array_equal(cohort.X[i:i + 16], source.X[train[i:i + 16]])
                        for i in range(0, len(train), 16))
            check('development_values:' + name, exact)
        for record in [r for r in records if r['dataset_id'] == dataset_id]:
            case = record['case_id']
            workspace = work / 'workspaces' / case
            state_path = work / record['state_path']
            check('state_digest:' + case, digest(state_path) == record['state_sha256'])
            state = read_json(state_path)
            check('original_task:' + case, state['task_id'] == record['task_id'])
            check('budget:' + case, record['experiment_count'] <= record['budget'] and record['used_fits'] <= record['budget'] * 4)
            check('arm_provider:' + case, bool(record['provider_requests']) == record['arm'].startswith('llm'))
            check('recorded_candidates:' + case, record['experiments'] == state['experiments'])
            check('final_choice:' + case, record['best'] == state['evaluation']['best'])
            if record['arm']=='llm' and protocol.get('reference') and record['status']=='completed':
                from backend.app.agent.search_policy import SearchPolicy
                guidance=SearchPolicy().advise(state)
                check('policy_completion:'+case,guidance['finish_allowed'])
                check('stored_policy_completion:'+case,state['search_guidance']['finish_allowed'])
            if record['arm']=='llm_reference':
                check('reference_policy_isolation:'+case,not state.get('search_guidance'))
            for ref in record['evidence']:
                path = (work / ref['path']).resolve()
                check('artifact:' + case + ':' + path.name, path.is_relative_to(work.resolve()) and digest(path) == ref['sha256'])
            cohort = Datasets(workspace).load(dataset_id)
            expected_meta=Datasets(work/'cohorts'/f"{dataset_id}-s{record['seed']}").info(dataset_id)
            check('workspace_development_binding:'+case,
                  all(cohort.metadata[k]==expected_meta[k] for k in ['version','matrix_sha256','samples_sha256']))
            for exp in record['experiments']:
                folder = workspace / 'experiment_runs' / exp['experiment_id']
                check('experiment_development_binding:'+exp['experiment_id'],exp['dataset_version']==expected_meta['version'])
                cfg = exp['configuration']
                check('configuration:' + exp['experiment_id'], cfg['seed'] == record['seed'] and cfg['folds'] == 3
                      and cfg['repeats'] == 1 and cfg['selection'] in protocol['methods']
                      and cfg['algorithms'] == ['linear_svc'] and cfg['c'] == 1.0 and cfg['k'] <= 20)
                check('inner_split_digest:' + exp['experiment_id'], digest(folder / 'split_indices.json') == exp['split_sha256'])
                folds = read_json(folder / 'folds.json')
                for result in exp['results']:
                    scores = [f['macro_f1'] for f in folds if f['algorithm'] == result['algorithm']]
                    check('cv_mean:' + exp['experiment_id'], abs(float(np.mean(scores)) - result['macro_f1']) < 1e-12)
                for split in read_json(folder / 'split_indices.json'):
                    tr, va = split['train'], split['validation']
                    check('inner_disjoint:' + exp['experiment_id'] + ':' + str(split['fold']),
                          not set(tr) & set(va) and sorted(tr + va) == list(range(len(cohort.y))))
                    if cohort.groups is not None:
                        check('inner_patients:' + exp['experiment_id'] + ':' + str(split['fold']),
                              not set(cohort.groups[tr]) & set(cohort.groups[va]))
            if record['best'] is None:
                check('empty_choice_outer:' + case, record.get('outer') is None)
                continue
            best = record['best']
            part = protocol['partitions'][f"{dataset_id}-s{record['seed']}"]
            test = np.asarray(part['holdout'])
            meta = Models(workspace).get(best['model_id'])
            model = joblib.load(workspace / 'model_registry' / best['model_id'] / 'pipeline.joblib')
            with threadpool_limits(limits=1):
                predicted = model.predict(source.X[test])
            outer = record['outer']
            check('outer_frozen_choice:' + case, outer['experiment_id'] == best['experiment_id'])
            check('outer_model:' + case, outer['model_artifact_sha256'] == meta['artifact_sha256'])
            check('outer_prediction_digest:' + case, outer['prediction_sha256'] == hashed(predicted.tolist()))
            check('outer_f1_recomputed:' + case,
                  outer['macro_f1'] == float(f1_score(source.y[test], predicted, average='macro', zero_division=0)))
    for path in public.rglob('*'):
        if path.suffix in {'.json', '.md', '.csv'}:
            check('credential_scan:' + path.relative_to(public).as_posix(), not re.search(r'\bsk-[a-zA-Z0-9]{20,}', path.read_text(encoding='utf-8-sig')))
    summary = read_json(public / 'summary.json')
    check('summary_task_count', summary['recorded_tasks'] == len(records))
    check('summary_completed_count', summary['completed_tasks'] == sum(r['status'] == 'completed' for r in records))
    check('summary_fit_count', summary['used_fits'] == sum(r['used_fits'] for r in records))
    check('summary_token_count', summary['model_usage']['total_tokens'] == sum(r['usage']['total_tokens'] or 0 for r in records))
    replays = [read_json(p) for p in (public / 'replays').glob('*.json')]
    check('replay_count', len(replays) == summary['replays'])
    check('replay_exact_count', sum(r['exact'] for r in replays) == summary['exact_replays'])
    result = dict(run_id=run_id, check_count=len(checks), all_verified=True, checks=checks,
                  verifier_sha256=digest(Path(__file__)), source_archive_sha256=digest(archive),
                  source_protocol_sha256=hashed(protocol), results_sha256=digest(public / 'results.json'),
                  summary_sha256=digest(public / 'summary.json'))
    atomic_json(public / 'verification-independent.json', result)
    print(json.dumps({k: result[k] for k in ['run_id', 'check_count', 'all_verified']}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-id', required=True)
    args = parser.parse_args()
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', args.run_id):
        parser.error('Invalid run ID')
    verify(args.run_id)
