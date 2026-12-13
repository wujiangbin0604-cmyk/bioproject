import { api } from '../api/client';
export interface Constraints {
  target_macro_f1: number; max_features: number; min_stability: number | null;
  max_redundancy: number | null; max_robustness_drop: number | null;
  max_experiments: number; max_seconds: number; max_tool_calls: number; max_fits: number;
}
export interface ResearchRequest {
  goal: string; dataset_id: string | null; constraints: Constraints; methods: string[];
  algorithms: string[]; folds: number; seed: number; mode: 'adaptive' | 'fixed';
}
export interface Reference { path: string; sha256: string; bytes: number; experiment_id: string | null }
export interface Measurement {
  algorithm: string; macro_f1: number; macro_f1_std: number; n_features: number;
  jaccard_mean: number | null; mean_abs_correlation: number | null; fit_seconds: number; model_id: string;
}
export interface Experiment {
  experiment_id: string; dataset_id: string; dataset_version: string; reused?: boolean;
  configuration: { selection: string; k: number }; results: Measurement[];
}
export interface Curve { algorithm: string; mechanism: string; strength: number; macro_f1: number; drop: number }
export interface ToolCall {
  call_id: string; name: string; status: string; elapsed_seconds: number; experiment_id: string | null;
  arguments: Record<string, unknown>; error: string | null;
  output: { curves?: Curve[]; experiment_id?: string; heatmap?: import('../api/platform').Dataset['heatmap'] } | null;
}
export interface ResearchTask {
  task_id: string; session_id: string; status: string; request: ResearchRequest; created_at: string;
  revision: number; dataset_id: string | null; dataset_version: string | null; error: string | null;
  progress: number; elapsed_seconds: number; used_fits: number; experiment_attempts: number;
  provider: string | null; assistant_stream?: string;
  experiments: Experiment[]; calls: ToolCall[]; decisions: string[];
  plans: { revision: number; name: string; reason: string; arguments: Record<string, unknown> }[];
  evaluation: { target_met: boolean; best: Measurement & { experiment_id: string; checks: Record<string, boolean> } } | null;
  evidence: Reference[]; report: string | null;
  current_experiment?: { experiment_id: string; progress: number; status: string; stage: string; folds: { macro_f1: number; algorithm: string; fold: number }[] } | null;
}
export const defaults: Constraints = { target_macro_f1: .9, max_features: 50, min_stability: null,
  max_redundancy: null, max_robustness_drop: null, max_experiments: 4, max_seconds: 900, max_tool_calls: 60, max_fits: 200 };
export const stopped = (status: string) => ['completed', 'failed', 'cancelled', 'budget_exhausted', 'paused'].includes(status);
export const stateLabels: Record<string, string> = { queued: '已排队', running: '研究进行中', completed: '已完成',
  failed: '执行失败', cancelled: '已取消', paused: '已暂停', pause_requested: '正在暂停', cancel_requested: '正在取消', budget_exhausted: '预算已用尽' };
export const toolLabels: Record<string, string> = {
  list_datasets: '发现数据集', inspect_dataset: '核对数据来源', import_dataset: '导入官方数据', analyze_data_quality: '检查数据质量',
  analyze_gene_expression: '探索基因表达', select_features: '选择特征', create_experiment: '运行分类实验',
  get_experiment_status: '读取实验状态', get_experiment_results: '读取实验结果', compare_experiments: '比较实验',
  analyze_feature_stability: '分析选择稳定性', analyze_feature_redundancy: '分析特征冗余', evaluate_robustness: '评价噪声与缺失扰动',
  list_registered_models: '读取注册模型', predict_sample: '预测样本', search_research_archive: '检索科研记忆',
  generate_research_report: '生成科研报告', export_research_artifacts: '导出科研工件',
};
export const getTask = async (id: string) => (await api.get<ResearchTask>(`/api/v1/agent/tasks/${id}`)).data;
export const artifactUrl = (id: string, path: string) => `/api/v1/agent/tasks/${id}/artifacts?path=${encodeURIComponent(path)}`;

export const methodNames: Record<string, string> = { anova: 'ANOVA', variance: 'Variance', coefficient: 'SVM 系数', srg: 'SRG 原版', srg_v2: 'SRG 修订版', mrmr: 'mRMR MID' };
