"""Summarize the predeclared paired planning-policy comparison."""
import argparse
import json
from pathlib import Path
from statistics import mean

ROOT=Path(__file__).resolve().parents[1]


def main(run_id):
    folder=ROOT/'reports/agent3/benchmark'/run_id
    protocol=json.loads((folder/'protocol.json').read_text(encoding='utf-8'))
    records=json.loads((folder/'results.json').read_text(encoding='utf-8'))
    summary=json.loads((folder/'summary.json').read_text(encoding='utf-8'))
    pairs=summary['upgrade_pairs']
    names={'fixed':'固定流程','adaptive':'优化后规则','llm_reference':'优化前 DeepSeek','llm':'优化后 DeepSeek'}
    assert len(records)==len(protocol['cases']) and len(pairs)*4==len(records)
    rows=['# 预算与多约束规划优化验收', '',
          f"矩阵 {run_id}：3 个 GEO 队列，种子 {protocol['seeds']}，预算 {protocol['budgets']}，共 {len(records)} 个搜索任务。", '',
          '比较对象为同一新划分上的固定流程、优化后规则、f4668af 源码中的 DeepSeek Agent 与优化后 DeepSeek Agent。模型服务、分类器、方法集合、任务预算和评价器一致。', '',
          '|策略|流程完成|全部开发目标达成|新实验|平均活动秒数|模型请求|tokens|',
          '|---|---:|---:|---:|---:|---:|---:|']
    derived={}
    for arm in protocol['arms']:
        rs=[r for r in records if r['arm']==arm]
        item=dict(tasks=len(rs),completed=sum(r['status']=='completed' for r in rs),
                  targets=sum(r['target_met'] for r in rs),experiments=sum(r['experiment_count'] for r in rs),
                  mean_seconds=mean(r['runtime_seconds'] for r in rs),
                  premature=sum(not r['target_met'] and r['experiment_count']<r['budget'] for r in rs),
                  requests=sum(r['usage']['requests'] for r in rs),
                  tokens=sum(r['usage']['total_tokens'] or 0 for r in rs),
                  policy_rejections=sum(len(r.get('planning_rejections',[])) for r in rs))
        derived[arm]=item
        rows.append(f"|{names[arm]}|{item['completed']}/{item['tasks']}|{item['targets']}/{item['tasks']}|{item['experiments']}|{item['mean_seconds']:.2f}|{item['requests']}|{item['tokens']:,}|")
    deltas=[p['outer_f1_delta'] for p in pairs if p['outer_f1_delta'] is not None]
    dataset_deltas={d:mean(p['outer_f1_delta'] for p in pairs if p['dataset_id']==d and p['outer_f1_delta'] is not None)
                    for d in protocol['datasets'] if any(p['dataset_id']==d and p['outer_f1_delta'] is not None for p in pairs)}
    metrics=dict(arms=derived,matched_tasks=len(pairs),valid_outer_pairs=len(deltas),
                 goal_gains=sum(p['new_target'] and not p['old_target'] for p in pairs),
                 goal_losses=sum(p['old_target'] and not p['new_target'] for p in pairs),
                 outer_dataset_deltas=dataset_deltas,
                 equal_weight_outer_delta=mean(dataset_deltas.values()) if dataset_deltas else None,
                 wins=sum(d>.005 for d in deltas),ties=sum(abs(d)<=.005 for d in deltas),losses=sum(d<-.005 for d in deltas))
    rows+=['', '## 新旧版本直接配对', '',
           f"全部开发目标达成：{derived['llm_reference']['targets']}/{len(pairs)} → {derived['llm']['targets']}/{len(pairs)}；新增达成 {metrics['goal_gains']} 个，失去达成 {metrics['goal_losses']} 个。", '',
           f"目标待完成且仍有新实验预算的结束任务：{derived['llm_reference']['premature']} → {derived['llm']['premature']}。", '',
           f"有效保留 F1 配对 {len(deltas)} 个，胜/平/负 {metrics['wins']}/{metrics['ties']}/{metrics['losses']}。"]
    if dataset_deltas:
        rows+=['',f"等权队列平均差值 {metrics['equal_weight_outer_delta']:+.5f}；"+'，'.join(f'{d} {v:+.5f}' for d,v in dataset_deltas.items())+'。']
    rows+=['', '## 紧凑候选与预算', '',
           '|策略|发现小于20特征的合格候选任务数|计划拒绝次数|', '|---|---:|---:|']
    c=protocol['constraints']
    for arm in protocol['arms']:
        count=0
        for r in records:
            if r['arm']!=arm:
                continue
            count+=any(x['n_features']<20 and x['macro_f1']>=c['target_macro_f1']
                       and x['jaccard_mean']>=c['min_stability'] and x['mean_abs_correlation']<=c['max_redundancy']
                       for e in r['experiments'] for x in e['results'])
        derived[arm]['compact_tasks']=count
        rows.append(f"|{names[arm]}|{count}|{derived[arm]['policy_rejections']}|")
    rows+=['', '分类分数、稳定性和冗余共同决定开发目标；保留 F1 单独评价冻结后的预测表现。更小的合格候选与平台最终排序候选分别记录。每个队列内的种子和预算共享来源样本，汇总采用队列等权均值。', '',
           '## 隔离与复现', '',
           f"全部搜索状态在保留评价前封存；{summary['replays']} 次最终配置重算中，{summary['exact_replays']} 次精确复现指标、划分、选择名单和保留预测。", '',
           '新旧 Agent 的科研记忆、模型和项目独立。分类引擎相同，模型每次选择和执行层拒绝都保存为实际事件。新版本的停止原因、剩余预算和紧凑候选保存于 search_guidance。', '',
           '开发使用上一轮诊断与既有种子 7 的功能检查，新种子为 13、101、2027。队列沿用官方上游处理，结直肠队列按患者隔离，结果对应同来源重复留出。', '',
           '资源中断记录另行保存，原始失败状态与模型用量保留；规划失败按原状态进入正式矩阵。资源等待与作业启动检查耗时已记录在逐任务 JSON。', '',
           '[逐任务CSV](results.csv) · [完整结果](results.json) · [冻结协议](protocol.json) · [独立核对](verification-independent.json) · [逐预算报告](REPORT.md)', '']
    (folder/'UPGRADE.md').write_text('\n'.join(rows),encoding='utf-8')
    (folder/'upgrade-summary.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8')
    print(folder/'UPGRADE.md')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-id',required=True)
    args=parser.parse_args()
    if not args.run_id.replace('-','').replace('_','').isalnum():
        parser.error('Invalid run ID')
    main(args.run_id)
