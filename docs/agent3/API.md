# GeneScope 3.0 Agent API

基址 `/api/v1/agent`，OpenAPI `/docs`。现有 `/api/v1` 路由继续保留。模型密钥只由后端环境提供。

|方法|路径|作用|
|---|---|---|
|GET|`/capabilities`|提供商模式、模型名与验证范围，不返回密钥|
|GET|`/tools`|18 个工具及严格 JSON 参数 Schema|
|POST|`/tasks`|创建科研任务，202；本机写保护|
|GET|`/tasks?project_id=default`|任务/历史会话列表|
|GET|`/tasks/{id}`|完整任务、计划、调用、指标、证据|
|POST|`/tasks/{id}/pause`|请求停止当前计算并暂停|
|POST|`/tasks/{id}/resume`|恢复暂停任务|
|POST|`/tasks/{id}/cancel`|取消并保留已完成工件|
|POST|`/tasks/{id}/messages`|`{"content":"追问内容"}`；同会话新任务，202|
|GET|`/sessions/{id}`|会话消息与任务引用|
|GET|`/tasks/{id}/events?after=0`|SSE；支持 Last-Event-ID 重连|
|GET|`/tasks/{id}/report?download=true`|Markdown 预览/附件下载|
|GET|`/tasks/{id}/artifacts?path=...`|仅下载绑定且摘要通过的工件|

创建请求示例：

```json
{
  "goal": "在GSE45827上比较最多20个特征的分类性能与稳定性，并评价噪声与缺失扰动",
  "project_id": "course-research",
  "dataset_id": "gse45827",
  "methods": ["anova", "srg_v2", "mrmr"],
  "algorithms": ["linear_svc", "logistic_regression"],
  "folds": 3,
  "seed": 42,
  "mode": "adaptive",
  "constraints": {
    "target_macro_f1": 0.90,
    "max_features": 20,
    "min_stability": 0.30,
    "max_redundancy": 0.70,
    "max_robustness_drop": 0.15,
    "max_experiments": 4,
    "min_candidates": 2,
    "max_seconds": 900,
    "max_tool_calls": 60,
    "max_fits": 200
  }
}
```

可选 dataset_id 为空时自主选择已导入、计算规模较小的数据集。约束以参数形式表达最精确；离线理解支持明确 accession、特征数、F1、Jaccard、冗余与退化要求，无法可靠理解的复杂要求应使用表单。自然语言只可收紧 API 的数值硬边界。

`mode=fixed` 始终执行固定方法/K 流程；`adaptive` 使用当前选定提供商决策。`min_candidates` 指定最少实际完成候选数，默认 1，上限为 `max_experiments`。模型每轮接收已完成工具和待完成要求，多工具提议按首项执行后重新规划。`session_id` 可继承现有会话，必须匹配 project_id。执行状态与 `evaluation.target_met` 分别表示流程完成和科研目标达成。

SSE 的 `research_event` 包含持久事件 id/kind/时间和修订号；`snapshot` 包含最新完整任务。模型文本分片写入 `assistant_stream` 后触发 `message_delta` 事件；工具启动/完成、真实折进度和计划修订均触发快照。重连首先补持久事件，再发送当前快照；前端不依赖虚构计时进度。

```text
id: 123
event: research_event
data: {"id":123,"kind":"tool_completed", ...}

event: snapshot
data: {"task_id":"...","status":"running","calls":[...], ...}
```

工具调用统一记录：`call_id / name / arguments / status / started_at / elapsed_seconds / experiment_id / artifacts / output / error`。每个工件包含 `path / sha256 / bytes / experiment_id`。工具详情见 [TOOLS.md](TOOLS.md) 与 [tool-registry.json](tool-registry.json)。

任务快照的 `search_guidance` 提供当前阶段、`deficits`、剩余实验/拟合/工具/时间预算、合法实验建议、停止原因及紧凑候选。`planning_rejections` 保存偏离当前议程的模型提议与反馈。模型获得本轮允许的工具及参数范围；执行层核对结束条件，并通过现有 SSE 修订事件通知客户端。搜索策略说明见 [SEARCH_OPTIMIZATION.md](SEARCH_OPTIMIZATION.md)。

错误使用现有应用处理器：422 参数/服务配置不合法，403 非本机或来源不允许，404 任务/绑定工件不存在，409 并发冲突、状态不允许或摘要变化。昂贵工作异步执行，失败记录在任务和工具中，不补造数值。
