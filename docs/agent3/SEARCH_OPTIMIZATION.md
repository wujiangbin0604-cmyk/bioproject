# 剩余预算与多约束规划优化

2026年12月6日。

## 执行层改动

`search_policy.py` 根据真实开发结果生成当前阶段、未达目标、剩余预算、建议实验和结束条件。Agent 在发现数据、绑定版本、检查质量、搜索、扰动评价、报告和导出之间推进；每轮把这些字段送给模型，工具参数 Schema 同步显示可用方法、K、种子和折数。

性能、稳定性、冗余和任务要求的鲁棒性全部合格后，再探索更少特征。较小 K 失败时，在失败与合格 K 之间二分探索。当前合格方案持续保留，分类器、筛选器和标准化器继续由训练折内管线拟合。

冗余待改善时，优先建议 Variance、mRMR、SRG-R；稳定性待改善时，优先建议 Variance、SRG-R、mRMR。建议按任务允许的方法集合生成，模型在合法配置中选择。实验、拟合、工具及时间预算共同约束下一步。

结束判断由执行层核对。还有可执行的目标改进或紧凑候选实验时，模型继续规划；连续三次偏离允许计划会保存反馈并结束为失败。计划拒绝、模型提议、工具调用、停止原因和紧凑候选均保存于科研记忆与证据报告。

## 冻结验证设计

|因素|设置|
|---|---|
|队列|GSE4290、GSE44076、GSE45827|
|新种子|13、101、2027|
|新实验预算|2、4|
|策略|固定流程、优化后规则、f4668af 的 DeepSeek、优化后 DeepSeek|
|规模|18 个匹配单元，72 个搜索任务|
|开发目标|Macro-F1≥0.85、Jaccard≥0.25、平均绝对相关≤0.65、K≤20|
|模型与参数|LinearSVC，C=1.0；3 折开发 CV|
|最终重算|新旧 DeepSeek 的 36 个最终实验配置|

参考 Agent 从上一轮保存的源码 ZIP 加载，校验源码与数据库迁移摘要，在独立模块命名空间及科研目录运行。两版调用同一模型服务，执行相同分类引擎，并使用相同的新划分和任务预算。

每个队列、种子预先固定约四分之一的保留样本，GSE44076 按患者隔离。模型搜索访问开发分区，72 个状态冻结后统一计算保留结果。队列与上一轮相同，本轮属于新种子下的同来源重复留出对照。

主要指标为新旧模型的开发目标达成数、剩余预算下的提前结束数和配对保留 F1。另记录紧凑候选、实验次数、工具次数、模型 token 用量、活动时间及精确复现情况。规划改动使用上一轮诊断及既有种子 7 的功能检查；新矩阵的保留结果在完整搜索结束后计算。

## 资源队列与恢复

所有组共享资源队列与原计算锁。保留 512 MiB 可用内存门槛，增加 64 MiB 余量；资源等待上限 90 秒，期间响应任务暂停、取消与时间预算。Windows 下回收调用进程自身的工作集，API 依据 [Microsoft 文档](https://learn.microsoft.com/en-us/windows/win32/api/psapi/nf-psapi-emptyworkingset)。

资源等待超时的尝试单独保存在 `resource_interruptions/`，批次停止。恢复时创建新的任务与项目 ID，重新计算该单元，原始失败状态与工件继续留存。规划失败按原状态计入正式矩阵。资源等待与作业启动检查的耗时、工作集回收次数另行保存。

## 运行

本轮 ID：`search-v2-20261206-final`。新检出目录使用新的 ID：

```powershell
$env:PYTHONUTF8='1'
$env:GENESCOPE_LAB_MIN_AVAILABLE_MB='512'
.\.venv-local\Scripts\python.exe -m backend.agent_benchmark --run-id search-validation-01 --seeds 13 101 2027 --arms fixed adaptive llm_reference llm
.\.venv-local\Scripts\python.exe scripts/summarize_agent_benchmark.py --run-id search-validation-01
.\.venv-local\Scripts\python.exe scripts/verify_agent_benchmark.py --run-id search-validation-01
```

同一工作区使用相同命令恢复；首次运行自动保存协议，恢复时核对源码摘要。完整记录存于 `reports/agent3/benchmark/<run-id>/`，矩阵、模型、状态和 SQLite 存于 Git 忽略的 `benchmark_runs/`。

## 验证结果

[优化验收报告](../../reports/agent3/benchmark/search-v2-20261206-final/UPGRADE.md) · [逐任务 CSV](../../reports/agent3/benchmark/search-v2-20261206-final/results.csv) · [独立核对](../../reports/agent3/benchmark/search-v2-20261206-final/verification-independent.json)

72 个任务全部完成，搜索产生 198 次真实实验，最终配置另行重算 36 次且全部精确复现。独立核对通过 4,360 项源码、共享分类引擎、开发分区、工件和预测检查。

|指标|优化前 DeepSeek|优化后 DeepSeek|
|---|---:|---:|
|全部开发目标达成|7/18|8/18|
|目标待完成且预算仍有剩余时结束|6|0|
|找到少于20特征的合格候选任务数|0|3|
|搜索实验数|36|54|
|模型 tokens|846,919|546,343|
|平均活动秒数|34.09|38.39|

新旧版本的保留 F1 配对胜/平/负为 4/10/4，等权队列平均差值 +0.00260；按队列分别为 GSE4290 +0.00397、GSE44076 -0.00178、GSE45827 +0.00561。开发目标新增达成 2 个、失去达成 1 个。模型 token 用量减少 35.49%，实验数增加 18 次，平均活动时间增加 4.30 秒。

优化后规则与固定流程均达成 10/18 个开发目标。后续可重点研究小预算下的方法选择；后续比较另建冻结矩阵，保留本轮所有结果。
