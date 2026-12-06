# GeneScope 3.0 Agent 系统架构

默认首页为 `/`，原总览迁移至 `/overview`。React、TypeScript、Arco 和 ECharts 沿用原技术栈。原账户、预测、实验室、档案与基因猎手路由保留。

```mermaid
flowchart TD
 U[研究者的自然语言目标与硬约束] --> W[三栏 Agent 工作台]
 W --> A[Agent API / SSE]
 A --> O[AgentOrchestrator 生命周期与预算]
 O --> P[任务理解 / AdaptivePlanner]
 O --> L[OpenAI-compatible 流式工具调用提供商]
 P --> T[ToolRegistry 参数验证]
 L --> T
 T --> X[ToolExecutor]
 X --> D[原 Datasets 官方适配器]
 X --> J[原 Jobs 受监督子进程与共享计算锁]
 J --> E[原 train / 折内 Pipeline]
 J --> R[验证侧扰动分析]
 E --> V[ResultEvaluator]
 R --> V
 V --> O
 O --> M[ResearchMemory SQLite WAL]
 X --> G[EvidenceManager 摘要与引用]
 G --> F[ReportGenerator Markdown / ZIP]
 M --> A
```

## 组件与边界

|组件|源码|职责|
|---|---|---|
|主控|`backend/app/agent/orchestrator.py`|单研究任务执行租约、状态迁移、时间/拟合/工具/实验预算、停机清理|
|理解和计划|`planner.py`|识别数据集、特征预算、部分明确数值要求；固定工作流和可复现自适应策略|
|搜索议程|`search_policy.py`|多约束缺口、剩余预算、合法候选、紧凑方案与结束条件|
|模型提供商|`provider.py`|环境配置；流式 chat/completions 函数选择；一次仅接受一个工具调用|
|注册与执行|`tools.py`、`schemas.py`|18 个白名单工具、Pydantic 严格参数、真实服务适配|
|评价|`evaluator.py`|按实测 Macro-F1、K、训练折 Jaccard、相关冗余和扰动退化核对硬目标|
|记忆|`memory.py`|会话消息、项目任务、计划修订、调用状态与持久事件游标|
|证据|`evidence.py`|工件绑定、SHA-256、受限下载、配置指纹|
|报告|`report.py`|从实际工具结果生成 Markdown；ZIP 含 manifest 与任务快照|
|研究方法|`srg_original.py`、`research_methods.py`、`selectors.py`|从本地离线实现迁入的原 SRG、修订 SRG、经验互信息 MID mRMR|
|扰动|`analysis.py`|重用实验的固定开发 CV 划分，重新拟合折内 Pipeline 后只扰动验证特征|

## 生命周期

`queued → running → completed / failed / budget_exhausted`。
运行中可 `pause_requested → paused → queued`，或 `cancel_requested → cancelled`。暂停/取消会停止当前任务拥有的计算子进程，保留已完成实验和折工件。已完成实验可在恢复后复用；被终止的单次拟合没有模型级检查点，不承诺从某个优化迭代继续。未完成的配置仍可由模型重新提交，消耗新实验预算。离线策略不会无限重试同一失败配置。

进程重启把未终结任务标记为暂停，不自动发起训练或模型请求。恢复时核对已有子实验状态。必须采用单 API worker 部署；同一项目的手动实验、Agent 实验和扰动共享现有 OS 计算锁。

预算中的 `used_fits` 是保守预留的分类器拟合次数：CV 折拟合 + 注册模型拟合，扰动重新拟合单独计入；选择器内部重采样不等同分类器拟合。墙钟预算覆盖活动运行与工具等待，暂停时间不计。现有 worker 继续约束内存和单作业超时。模型每次响应最多 1500 tokens；本版不提供供应商账单金额上限。

## 验证和搜索

每次实验的选择器和标准化均只拟合当前训练折。GSE44076 沿用官方 individual id 分组；PANCAN 仅加载固定 640 开发样本，Agent 没有保留集评价工具。新实验允许 1–500 个特征；原 `/experiments` 的 K 白名单不变。

离线 adaptive 策略：建立基线；全部任务约束合格后尝试减半或二分 K；其余情况按当前未达目标比较方法；在相同划分中比较候选，再按约束执行扰动和报告。fixed 策略按预置方法、固定 K 运行。LLM 模式根据每轮真实返回和搜索议程选择合法工具与配置，执行层核对预算及结束条件。

候选排序先考虑全部目标是否达到和满足目标数量；Macro-F1 以 0.005 为档，随后比较特征数、平均相关与拟合成本。原始精确指标保留。内部验证被搜索复用，最优分数不能解释为独立泛化性能；重复折和名单重合是相关描述性观测。最终外部/保留集评价应在冻结方案后单独实施，不能回流调参。

## 多约束搜索议程

`SearchPolicy` 使用开发实验评价生成阶段、缺失目标、剩余预算和下一步配置。全部指标合格后进行 K 的减半或区间二分；冗余、稳定性待改善时先比较相应方法。合格方案持续保留，预测性能仍由真实训练管线返回。

模型每轮获得合法工具与参数菜单。主控核对提议、保存拒绝反馈并请求重新规划；连续三次偏离时结束为失败。停止原因与最紧凑的合格候选进入任务 JSON 和报告。固定流程保持预置方法顺序，科研工具注册表与原 API 入口保留。

冻结对照另行加载 `f4668af` 的 Agent 源码快照，使用独立模块、目录、科研记忆及模型注册表。新旧 Agent 运行同一分类引擎，预算和数据分区相同。评测共用计算锁和资源队列，资源中断保存后以新项目重新计算，规划失败保留在矩阵中。

## 记忆、复用与证据

SQLite schema v1 位于 `research_memory/research.sqlite3`，包含 sessions、messages、tasks、events、schema_migrations。首次启动自动迁移。任务 JSON 保存配置、版本、调用、结果、计划和证据，事件 ID 是持久 SSE 游标。

实验复用以当前项目为范围，指纹包括完整标准化配置、数据版本、矩阵/样本 SHA-256、运行库版本和 Agent/实验引擎源码 SHA-256。只复用已完成、工件摘要和可信模型注册检查通过的实验。会话追问继承项目、数据集、约束和历史；新追问生成独立任务，保留原结果。

报告指标由工件读取，不让模型生成科研数值。每个证据包含相对路径、摘要、字节数和实验 ID。下载只接受已经绑定到当前任务、摘要匹配且位于项目内的工件。源表达矩阵和动态模型不会进入服务器更新包。

## 模型与部署范围

`GENESCOPE_AGENT_PROVIDER=openai` 启用 OpenAI-compatible 流式函数调用。未配置模型时为明确标注的 `adaptive-policy (无LLM)`。模型只接收任务约束、数据集元数据和有界工具摘要；表达热图、完整选择频率与原矩阵保留在本地。密钥从环境变量或 Git 忽略的 `.env.agent.local` 读取，从不写入前端、科研记忆或报告；环境变量优先。

沿用原本机研究工具的信任边界：写 API 只接受回环客户端和明确来源。账户功能继续可用；科研任务按本机项目/会话分组，尚未实现账户级多租户隔离。公网部署需保留网关认证和来源限制，不可把本机写权限直接放开。

2026-12-05 交付范围经用户确认：代码、离线真实实验验收和模型接口契约测试；实际供应商 LLM 联调在之后配置服务时进行。

后续联调：2026-12-05 用户提供 DeepSeek 测试凭据后，`deepseek-flash` 真实流式工具调用、一次真实开发集分类实验和报告工件导出均通过。原离线记录仍保留其无 LLM 标签，新增记录见 `reports/agent3/deepseek-live.json`。
