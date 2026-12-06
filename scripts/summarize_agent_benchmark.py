"""Build an interpretation sheet from completed, sealed benchmark results."""
import argparse
import json
from pathlib import Path
import statistics

ROOT = Path(__file__).resolve().parents[1]
LABELS = {'fixed': '固定流程', 'adaptive': '动态规则', 'llm': 'DeepSeek Agent', 'llm_reference':'优化前 DeepSeek'}


def main(run_id):
    folder = ROOT / 'reports/agent3/benchmark' / run_id
    records = json.loads((folder / 'results.json').read_text(encoding='utf-8'))
    summary = json.loads((folder / 'summary.json').read_text(encoding='utf-8'))
    protocol = json.loads((folder / 'protocol.json').read_text(encoding='utf-8'))
    assert len(records) == len(protocol['cases'])
    mean = statistics.mean
    arms=list(protocol['arms'])
    if 'llm_reference' in arms:
        LABELS['llm']='优化后 DeepSeek'
        LABELS['adaptive']='优化后规则'
    lines = ['# 科研策略的完成情况与选择收益', '',
             f"评测记录：{run_id}。全部 {len(records)} 个搜索状态在保留评价前冻结。", '',
             '各策略共享数据划分、方法集合、C=1.0 的 LinearSVC、目标、特征上限与预算。固定流程按方法顺序比较，动态规则按反馈选择下一配置，DeepSeek Agent 通过实际工具结果规划。预算表示允许的新实验上限，任务另要求至少两个完成候选。', '',
             '## 流程、目标和成本', '',
             '|策略|任务完成|多候选与报告完成|全部开发目标达成|新实验总数|工具总数|平均活动秒数|',
             '|---|---:|---:|---:|---:|---:|---:|']
    for arm in arms:
        rows = [r for r in records if r['arm'] == arm]
        n = len(rows)
        if not rows:
            continue
        lines.append(f"|{LABELS[arm]}|{sum(r['status']=='completed' for r in rows)}/{n}|{sum(r['research_completed'] for r in rows)}/{n}|{sum(r['target_met'] for r in rows)}/{n}|{sum(r['experiment_count'] for r in rows)}|{sum(r['tool_calls'] for r in rows)}|{mean(r['runtime_seconds'] for r in rows):.2f}|")
    lines += ['', '开发目标包括 Macro-F1≥0.85、Jaccard≥0.25、平均绝对相关≤0.65、K≤20。候选排序优先全部目标达成，其次为达成项数；Macro-F1 按 0.005 分档后继续比较特征数、冗余和拟合耗时。平台活动时间记为 runtime_seconds，任务创建至返回的完整耗时另存 wall_seconds。', '',
              '## 冻结方案后的保留评价', '',
              '|队列|策略|有效保留评价数|保留 Macro-F1 均值±种子/预算间SD|平均 K|开发目标达成|',
              '|---|---|---:|---:|---:|---:|']
    for dataset in protocol['datasets']:
        for arm in arms:
            rows = [r for r in records if r['dataset_id'] == dataset and r['arm'] == arm]
            values = [r['outer']['macro_f1'] for r in rows if r.get('outer')]
            if not rows:
                continue
            score = f'{mean(values):.5f} ± {statistics.stdev(values):.5f}' if len(values)>1 else f'{values[0]:.5f}' if values else '—'
            ks = [r['best']['n_features'] for r in rows if r['best']]
            lines.append(f"|{dataset}|{LABELS[arm]}|{len(values)}|{score}|{mean(ks):.2f}|{sum(r['target_met'] for r in rows)}/{len(rows)}|")
    lines += ['', '表中把同队列的种子和预算结果并列汇总，标准差描述这些配置间的变化。不同种子使用同一来源队列的重叠样本。GSE44076 的开发与保留样本按患者分离；GEO 上游处理保留官方矩阵的既有处理。', '',
              '## 与固定流程的逐任务配对', '']
    for item in summary['comparisons']:
        lines.append(f"- {LABELS[item['arm']]}：{item['matched_pairs']} 个匹配单元，保留 F1 胜/平/负为 {item['wins']}/{item['ties']}/{item['losses']}，等权队列平均 F1 差值 {item['equal_weight_dataset_delta']:+.5f}。")
    lines += ['', '胜平负使用相同队列、种子和实验预算进行配对，阈值为 ±0.005。开发目标达成率与保留 F1 分别评估目标约束和冻结后的预测表现。', '',
              '## DeepSeek 的选择过程', '',
              '|队列|种子|预算|实际实验数|最终方法 / K|开发 F1|开发目标|保留 F1|',
              '|---|---:|---:|---:|---|---:|---|---:|']
    llm = sorted([r for r in records if r['arm'] == 'llm'], key=lambda r:(r['dataset_id'],r['seed'],r['budget']))
    causes = {}
    for r in llm:
        best = r['best']
        if best is None:
            lines.append(f"|{r['dataset_id']}|{r['seed']}|{r['budget']}|{r['experiment_count']}|—|—|{r['status']}|—|")
            continue
        exp = next(e for e in r['experiments'] if e['experiment_id'] == best['experiment_id'])
        failed = [k for k,v in best['checks'].items() if not v]
        for field in failed:
            causes[field] = causes.get(field, 0) + 1
        goal = '达到' if r['target_met'] else '、'.join(failed)
        outer = f"{r['outer']['macro_f1']:.5f}" if r.get('outer') else '—'
        lines.append(f"|{r['dataset_id']}|{r['seed']}|{r['budget']}|{r['experiment_count']}|{exp['configuration']['selection']} / {best['n_features']}|{best['macro_f1']:.5f}|{goal}|{outer}|")
    lines += ['', 'DeepSeek 最终候选的未达目标项计数：' + '，'.join(f'{k}={v}' for k,v in causes.items()) + '。', '',
              '## 模型用量与配置复现', '']
    unused = [r for r in llm if not r['target_met'] and r['experiment_count'] < r['budget']]
    lines.insert(lines.index('## 模型用量与配置复现'),
                 f"DeepSeek 有 {len(unused)} 个任务在全部目标达到前结束搜索，同时保留新实验预算；逐任务记录保存了当时的候选与计划。\n")
    compact = []
    c = protocol['constraints']
    for arm in arms:
        feasible = []
        for r in [r for r in records if r['arm'] == arm]:
            ks = [v['n_features'] for e in r['experiments'] for v in e['results']
                  if v['macro_f1'] >= c['target_macro_f1'] and v['jaccard_mean'] >= c['min_stability']
                  and v['mean_abs_correlation'] <= c['max_redundancy']]
            if ks:
                feasible.append(min(ks))
        compact.append(f"{LABELS[arm]} {sum(k<20 for k in feasible)} 个任务")
    lines.insert(lines.index('## 模型用量与配置复现'),
                 '在全部开发目标合格的候选中发现少于 20 个特征的方案：' + '，'.join(compact) + '。\n')
    pairs=summary.get('upgrade_pairs',[])
    if pairs:
        deltas=[p['outer_f1_delta'] for p in pairs if p['outer_f1_delta'] is not None]
        lines += ['','## 新旧 DeepSeek 在相同新划分上的配对', '',
                  f"配对任务 {len(pairs)} 个。开发目标达成由 {sum(p['old_target'] for p in pairs)}/{len(pairs)} 变为 {sum(p['new_target'] for p in pairs)}/{len(pairs)}。", '',
                  f"保留 F1 有效配对 {len(deltas)} 个，平均差值 {format(mean(deltas),'+.5f') if deltas else '无有效配对'}，胜/平/负 {sum(d>.005 for d in deltas)}/{sum(abs(d)<=.005 for d in deltas)}/{sum(d<-.005 for d in deltas)}。", '',
                  '对照使用 f4668af 的源码快照。两版采用相同的新队列划分、种子、分类器参数和预算。GEO 队列为同来源重复留出，搜索结果在统一保留评价前冻结。','']
        for arm in ['llm_reference','llm']:
            rs=[r for r in records if r['arm']==arm]
            early=[r for r in rs if not r['target_met'] and r['experiment_count']<r['budget']]
            lines.append(f"- {LABELS[arm]}：目标待完成且仍有新实验预算的结束任务 {len(early)}/{len(rs)}。")
        lines += ['',f"统一资源等待与作业启动检查耗时共 {sum(r.get('resource_wait_seconds',0) for r in records):.2f} 秒，调用进程工作集回收 {sum(r.get('cache_trims',0) for r in records)} 次。资源中断尝试另存 resource_interruptions/，与正式矩阵分别留存。",'']
    usage = summary['model_usage']
    lines += [f"DeepSeek 发起 {usage['requests']} 次请求，{usage['reported_requests']} 次返回服务端用量：输入 {usage['prompt_tokens']:,} tokens、输出 {usage['completion_tokens']:,} tokens，共 {usage['total_tokens']:,} tokens。模型响应耗时合计 {usage['model_seconds']:.2f} 秒。", '',
              f"冻结最终配置另行完成 {summary['replays']} 次真实重算，{summary['exact_replays']} 次精确复现指标、划分、选择名单及保留预测。源实验与重算实验分别保存独立 ID。", '',
              '执行前设计见 [protocol.json](protocol.json)，逐任务数据见 [results.csv](results.csv)，完整记录见 [results.json](results.json)，独立核对见 [verification-independent.json](verification-independent.json)。接口诊断与小规模检查单独保存在上一级目录的 md-20261206、smoke-20261206-v2 和 smoke-v3-20261206。', '']
    (folder / 'ANALYSIS.md').write_text('\n'.join(lines), encoding='utf-8')
    print(folder / 'ANALYSIS.md')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-id', required=True)
    args = parser.parse_args()
    if not args.run_id.replace('-', '').replace('_', '').isalnum():
        parser.error('Invalid run ID')
    main(args.run_id)
