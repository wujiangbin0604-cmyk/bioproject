# Tool Registry 接口

所有工具通过 `ToolRegistry.validate(name, arguments)` 进行严格 Pydantic 验证，拒绝额外字段、任意路径、代码和数据集外的模型输入。生产执行入口是 Orchestrator，不提供绕过预算的公开任意工具调用接口。

完整参数 Schema 由 `GET /api/v1/agent/tools` 或随包 `tool-registry.json` 提供，模型接口将其封装为 OpenAI function tools。参数中的数据集白名单固定为 registry.json 的四项。

|工具|核心参数|output 结构|
|---|---|---|
|list_datasets|空对象|items: 数据集元数据数组|
|inspect_dataset|dataset_id|数据集、来源、版本、quality、provenance|
|import_dataset|dataset_id, download=false|experiment_id, dataset|
|analyze_data_quality|dataset_id|version, quality, provenance, matrix_sha256|
|analyze_gene_expression|dataset_id|元数据 + heatmap.samples/features/values/scope|
|select_features|dataset_id, selection, k, seed|analysis_id, features, scope|
|create_experiment|AgentExperimentConfig|experiment_id, configuration, results, split_sha256, fingerprint, reused|
|get_experiment_status|experiment_id|真实 worker 状态与进度|
|get_experiment_results|experiment_id|同 create_experiment 的指标摘要|
|compare_experiments|experiment_ids，1–12 项|items: 同版本/划分的结果|
|analyze_feature_stability|experiment_id|items: algorithm, jaccard_mean, selection_frequency|
|analyze_feature_redundancy|experiment_id|items: algorithm, mean_abs_correlation, scope|
|evaluate_robustness|experiment_id, strengths=[.05,.1,.2]|analysis_id, experiment_id, curves, folds, worst_mean_drop, split_sha256, scope|
|list_registered_models|空对象|items: 可信注册模型|
|predict_sample|dataset_id, model_id, csv|原 Models.predict 的真实类别与版本|
|search_research_archive|query，可空|当前项目真实任务、配置与实验摘要 items|
|generate_research_report|空对象|report: 绑定路径, artifact: 摘要引用|
|export_research_artifacts|空对象|archive: ZIP 路径, artifact: 摘要引用|

AgentExperimentConfig 沿用原 C/gamma/RF 参数边界，新增 selection=srg/srg_v2/mrmr 与 1–500 的 K。工具仍强制任务指定 folds/seed/repeats=1，K 不得超过任务预算。每个 CV 折再次核验有效特征数。

实验摘要 results 的每个元素包含 algorithm、macro_f1、macro_f1_std、n_features、jaccard_mean、mean_abs_correlation、fit_seconds、model_id。完整分类报告、混淆矩阵、逐折指标、排名与名单见 results.json/folds.json/selection_sets.json。没有数据或计算失败时返回失败状态，不返回替代示例指标。

新工具可在 TOOL_SPECS 增加严格参数模型、描述和执行适配，然后补预算/数据版本约束与契约测试。禁止把可执行 Python、任意 URL 或文件路径作为研究工具参数。
