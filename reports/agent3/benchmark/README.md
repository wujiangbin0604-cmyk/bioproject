# 多数据集 Agent 对照记录

2026年12月6日。

|记录|内容|
|---|---|
|[search-v2-20261206-final/UPGRADE.md](search-v2-20261206-final/UPGRADE.md)|规划优化：新种子 13/101/2027，72 任务、36 次重算；新旧 DeepSeek 的直接配对|
|[search-v2-20261206-final/results.csv](search-v2-20261206-final/results.csv)|四组策略逐任务数据|
|[search-v2-20261206/RESOURCE_PREFLIGHT.md](search-v2-20261206/RESOURCE_PREFLIGHT.md)|可用内存下降时的资源诊断记录，保留原失败状态|
|[smoke-policy-v2-20261206/REPORT.md](smoke-policy-v2-20261206/REPORT.md)|既有种子 7 上的新旧规划功能检查|
|[md-20261206-final/ANALYSIS.md](md-20261206-final/ANALYSIS.md)|正式固定矩阵：3 队列、3 种子、2 档预算、3 策略；54 任务及 18 次冻结配置重算|
|[md-20261206-final/REPORT.md](md-20261206-final/REPORT.md)|按队列、预算、策略分组的指标与成本|
|[md-20261206-final/results.csv](md-20261206-final/results.csv)|逐任务结果，可用 Excel 打开|
|[md-20261206-final/verification-independent.json](md-20261206-final/verification-independent.json)|独立证据核对及摘要|
|[md-20261206-final/source-snapshot.zip](md-20261206-final/source-snapshot.zip)|执行时的科研引擎、Agent 和评测源码原始字节快照|
|[md-20261206/PILOT.md](md-20261206/PILOT.md)|初轮 8 个任务的接口诊断，保存多个工具提议触发的失败记录|
|[smoke-20261206-v2/REPORT.md](smoke-20261206-v2/REPORT.md)|串行兼容后的单任务检查，记录模型提前结束现象|
|[smoke-v3-20261206/REPORT.md](smoke-v3-20261206/REPORT.md)|最少候选要求后的完整链路检查和配置重算|

正式对照完成率为 54/54；全部开发目标达成数为 fixed 10/18、adaptive 8/18、DeepSeek 6/18。DeepSeek 相对固定流程的保留 F1 配对胜/平/负为 2/10/6；重算精确复现 18/18。

接口检查也使用过 GSE45827、种子 42 的留出划分。正式矩阵按预先固定的样本与预算执行，科研工具访问开发区；所有搜索状态冻结后由评测程序统一计算保留结果。检查、正式矩阵和重算分别保留各自的任务与实验 ID。

运行方法、统计单位和数据处理见 [BENCHMARK.md](../../../docs/agent3/BENCHMARK.md)。本机矩阵、注册模型、完整状态及逐折证据保存于 `benchmark_runs/`。
