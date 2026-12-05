# 现有项目审查与工具映射

本地仓库远端为 `https://github.com/wujiangbin0604-cmyk/bioproject.git`，在原 main 基础上建立 `feature/genescope-agent`。开始时存在未跟踪的研究资料、论文、脚本和截图，未删除或纳入本轮源码交付；接入的离线选择器单独复制进 Agent 模块，避免依赖未跟踪目录。

审查覆盖 README、API_GUIDE、DATASET_GUIDE、main.py、platform2、services、lab_routes、lab_worker、robustness_routes、frontend/src 路由/布局/API/图表、registry.json、根科研脚本和 stable_robust_fs 的原版/修订版方法。机器可读源码清单和符号摘要见 `inventory.json`。

## 真实能力

四个官方适配任务为 PANCAN、GSE4290、GSE44076、GSE45827。本机已有导入缓存，缓存版本、来源、矩阵和样本摘要由 data.py 保存。PANCAN 的适配入口校验固定开发指纹并排除 161 例保留样本；GEO Series Matrix 解析官方元数据、平台和标签。GSE44076 必须有患者组，不能按组织样本随机混折。

platform2/engine.py 提供 LinearSVC、Logistic Regression、Random Forest、RBF SVM，原选择方法为全特征/ANOVA/Variance/线性系数；每折重新拟合 Pipeline，记录 CV 指标、模型、选择频率和 Jaccard。原 API 的实验参数、验证错误和 SSE 快照仍兼容。

Jobs 复用 LabJobs 的文件锁、进程树停止、内存/时间监督，原状态包括 queued、preparing、running、completed、failed、cancel_requested、cancelled。`experiment_runs/{id}` 保存 state、results、folds、划分、事件、worker 日志和资源用量，`model_registry/{id}` 保存可信 pipeline 与摘要元数据。本轮额外保存每折选择名单与训练侧相关冗余。

services/results.py 与 robustness_routes.py 读取已完成历史工件。它们不能代表新实验执行器；本轮没有把历史数值当作实时计算。冻结模型继续使用原可信注册和版本合同。

## 工具映射

|Agent Tool|现有或新增实现|主要输出/证据|
|---|---|---|
|list_datasets|platform2.data.Datasets.list|实际状态、类别和版本|
|inspect_dataset|Datasets.info|来源、协议、质量、版本绑定|
|import_dataset|Jobs import / 官方适配器|真实导入任务 ID；上传入口仍用原数据集中心|
|analyze_data_quality|Datasets.load + metadata|完整性复核、真实质量统计|
|analyze_gene_expression|Datasets.summary|真实开发表达热图，探索用途|
|select_features|原 FoldSelector / 新 ResearchSelector|开发集探索名单，不产生验证分数|
|create_experiment|Jobs + 原 train|真实折内分类、模型注册、指标、配置和划分|
|get_experiment_status|Jobs.get|持久任务快照|
|get_experiment_results|results.json|指标摘要与工件引用|
|compare_experiments|原 results 工件|同数据版本、同划分的候选对比|
|analyze_feature_stability|原训练折选择频率和 Jaccard|描述性稳定性；非独立重采样显著性检验|
|analyze_feature_redundancy|训练折选中特征 Pearson|按折平均绝对相关；不使用验证值选择特征|
|evaluate_robustness|新增 analysis.py + 原 Pipeline|训练参数确定噪声尺度/缺失替换，验证折扰动曲线|
|list_registered_models|原 Models.list|通过来源与摘要检查的模型|
|predict_sample|原 Models.predict|同数据集、同尺度、完整特征单样本预测|
|search_research_archive|ResearchMemory 项目级任务|真实历史配置、状态、指标；原历史研究仍由原页面访问|
|generate_research_report|ReportGenerator|真实工件指标、目标检查、决策与证据引用|
|export_research_artifacts|ReportGenerator.export|JSON/Markdown/划分/工件清单 ZIP|

## 离线方法接入依据

`stable_robust_fs/src/selector.py` 的原 SRG 使用 Top-M 候选内的 Top-M 频率，保留为 `srg`，不掩盖稳定性项饱和的局限。`revision_v2/src/methods.py` 的 RevisedSRGSelector 将频率改为训练重采样 Top-K，接入为 `srg_v2`。

同文件的 discretize、empirical_mi、mi_statistics 和 mrmr_greedy 形成明确的三状态经验互信息 MID mRMR，候选由训练侧 ANOVA 限至至多 300（K 更大时扩至 K，最多 500）。原研究 B4 是 MI 相关性减 Pearson 冗余，不能冒称经典 mRMR。

离线 run.py 的噪声与整列缺失实验被审查后接入验证侧分析，保留训练标准差与中位数规则、固定 seed 和相同划分；本版未接入离线重要特征定向缺失、分布漂移及所有论文消融。根目录 baseline/cross_validation/feature_selection/variance_topk/stability/ablation/fusion/voting/arbitration/final_holdout 等脚本继续作为既有研究与复现入口，不允许 Agent 调用 final_holdout 来搜索策略。
