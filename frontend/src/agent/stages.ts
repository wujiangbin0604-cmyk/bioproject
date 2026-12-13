import type { ResearchTask, ToolCall } from './api';

export const stages = [
  { label: '数据检查', tools: ['list_datasets','inspect_dataset','import_dataset','analyze_data_quality','analyze_gene_expression','search_research_archive'] },
  { label: '特征方案', tools: ['select_features'] },
  { label: '交叉验证', tools: ['create_experiment','get_experiment_status','get_experiment_results','list_registered_models','predict_sample'] },
  { label: '结果分析', tools: ['compare_experiments','analyze_feature_stability','analyze_feature_redundancy','evaluate_robustness'] },
  { label: '生成报告', tools: ['generate_research_report','export_research_artifacts'] },
];

export function atStage(name: string, index: number) {
  // The selected method may be recorded directly on create_experiment without a select_features call.
  return stages[index].tools.includes(name) || (index === 1 && name === 'create_experiment');
}

export function stageStatus(task: Pick<ResearchTask,'calls'|'status'|'report'>, index: number) {
  const calls = task.calls.filter(c => atStage(c.name, index));
  const last = calls.at(-1);
  if (last?.status === 'failed') return 'failed';
  if (index === 1 && last?.name === 'create_experiment' && last.arguments.selection) return 'completed';
  if (last?.status === 'running') {
    if (task.status === 'paused' || task.status === 'cancelled' || task.status === 'budget_exhausted') return 'stopped';
    return task.status === 'failed' ? 'failed' : 'running';
  }
  if (index === 4 && task.report) return 'completed';
  if (last?.status === 'completed') return 'completed';
  return 'pending';
}

export function foldSeries(folds: NonNullable<ResearchTask['current_experiment']>['folds'], count: number) {
  return [...new Set(folds.map(f => f.algorithm))].map(algorithm => ({
    algorithm,
    scores: Array.from({ length: count }, (_, index) =>
      folds.find(f => f.algorithm === algorithm && f.fold === index + 1)?.macro_f1 ?? null),
  }));
}

export function callState(call: ToolCall) {
  return call.status === 'completed' ? call.elapsed_seconds.toFixed(2) + ' 秒'
    : call.status === 'running' ? '执行中' : '执行失败';
}
