# GeneScope 3.0 — Autonomous Bioinformatics Research Agent

**用自然语言提出科研目标，让 Agent 规划实验、调用真实算法、比较结果并生成有据可查的科研报告。**

自然语言目标 → 任务理解 → 结构化计划 → 工具调用 → 开发侧实验 → 结果评价 → 动态调整 → 报告与工件。

已发布版本为 **3.0.2**。当前源码中的 Agent 工作台新增自动旋转的 DNA 首页、研究阶段导航、按模型更新的验证曲线和可追溯报告。数据集中心、实验工作台、模型预测、研究档案、用户账户和基因猎手继续提供独立入口。下方历史发布包不含本次界面更新。

3.0.2补齐课程论文公开统计、文件范围明确的SHA-256校验及发布包科研证据。论文附录指向可取得的统计CSV，两个ZIP均支持运行`python scripts/verify_paper_submission.py`核验论文来源与工件。

[下载 3.0 正式版](https://github.com/wujiangbin0604-cmyk/bioproject/releases/tag/v3.0.2) · [版本说明](docs/RELEASE_v3.0.2.md) · [使用指南](docs/agent3/USER_GUIDE.md) · [课程论文](paper/public/README.md) · [实际演示录屏](reports/agent3/GeneScope3_demo.webm)

![GeneScope 科研 Agent 工作台](docs/screenshots/genescope3-agent-home-rotating.png)

[前端回归方案](docs/agent3/UI_REGRESSION.md) · [3.0.2 发布版首页](docs/screenshots/genescope3-workbench.png)

## 3.0 可以做什么

|研究环节|平台能力|
|---|---|
|理解目标|接收自然语言目标，绑定数据集，设置性能、特征数、稳定性、冗余、鲁棒性和计算预算|
|规划与执行|18 个类型约束工具，连接真实数据适配器、特征选择器、分类器及受监督工作进程|
|反馈调整|根据实际约束缺口继续比较筛选方法；全部约束合格后保留候选并探索更少特征|
|多轮决策|支持 OpenAI-compatible 流式工具调用，已完成 DeepSeek `deepseek-flash` 真实任务与匹配对照|
|过程控制|实验、拟合、工具和时间预算，任务暂停、恢复、取消，计划修订与停止原因留存|
|科研记忆|SQLite 会话与项目记忆，数据版本和配置指纹复用，实验 ID 与 SHA-256 工件引用|
|查看与交付|SSE 任务事件、实时 ECharts、表达热图、多模型比较、报告预览和工件 ZIP 下载|

系统复用 FastAPI、React、TypeScript、Arco Design 与 ECharts。原平台总览位于 `/overview`，原数据、模型、账户及教学模块沿用既有服务。

## 下载与本地启动

### 使用带前端成品的发布包

从 [v3.0.2 Release](https://github.com/wujiangbin0604-cmyk/bioproject/releases/tag/v3.0.2) 下载并完整解压：

- [本地运行包](https://github.com/wujiangbin0604-cmyk/bioproject/releases/download/v3.0.2/GeneScope3-local-v3.0.2.zip) · [SHA-256](https://github.com/wujiangbin0604-cmyk/bioproject/releases/download/v3.0.2/GeneScope3-local-v3.0.2.zip.sha256)
- [源码与服务器更新包](https://github.com/wujiangbin0604-cmyk/bioproject/releases/download/v3.0.2/GeneScope3_Agent_v3.0.2.zip) · [SHA-256](https://github.com/wujiangbin0604-cmyk/bioproject/releases/download/v3.0.2/GeneScope3_Agent_v3.0.2.zip.sha256)

推荐 Python **3.14.0**，与原冻结模型运行环境一致；Agent 新实验支持 Python 3.12+。Windows 建议使用 `D:\GeneScope` 等较短的可写目录。

```powershell
python genescope.py setup
.\start_agent.cmd
```

Linux/macOS：安装后执行 `sh start_agent.sh`。默认访问 **http://127.0.0.1:8787**。发布包带有 `frontend/dist`；数据、实验和新模型在本机导入及生成。运行诊断与完整性检查：

```powershell
python genescope.py doctor
python genescope.py verify
```

### 从源码启动

```bash
git clone https://github.com/wujiangbin0604-cmyk/bioproject.git
cd bioproject
python genescope.py setup
python genescope.py
```

首次源码构建使用 Node.js 24 与 npm；`setup` 安装项目虚拟环境并构建前端。端口、离线依赖和数据迁移见[本地使用说明](docs/LOCAL_USE.md)，服务器更新见[部署指南](docs/agent3/DEPLOYMENT.md)。

## 模型服务配置

后端通过 OpenAI-compatible `/chat/completions` 接收流式函数调用。配置示例见 [agent.env.example](config/agent.env.example)。DeepSeek 可在项目根目录的本机文件 `.env.agent.local` 中设置：

```dotenv
GENESCOPE_AGENT_PROVIDER=openai
GENESCOPE_AGENT_BASE_URL=https://api.deepseek.com
GENESCOPE_AGENT_MODEL=deepseek-flash
GENESCOPE_AGENT_THINKING=disabled
GENESCOPE_AGENT_API_KEY=YOUR_API_KEY
```

将 `YOUR_API_KEY` 替换为自己的密钥，再启动平台。密钥保存在本机环境或该私有配置文件中；Git 与发布打包器排除该文件。其他兼容服务通过服务地址和模型名切换。

使用 `GENESCOPE_AGENT_PROVIDER=adaptive` 可运行明确标注为 `adaptive-policy (无LLM)` 的反馈规则策略，执行同一套真实科研工具。未配置模型服务时默认采用这一模式。

## 开始一项科研任务

在数据集中心导入官方表达矩阵，回到 Agent 工作台输入：

> 在 GSE45827 上比较 ANOVA、Variance、SRG-R 和 mRMR。最多使用 20 个特征，目标 Macro-F1 至少 0.85、Jaccard 至少 0.25、平均绝对相关至多 0.65，最多执行 4 次实验。根据结果调整方案，最后生成报告并导出工件。

工作台展示动态计划、实际工具状态、候选结果与决策摘要。追问可以继承会话项目和数据上下文，并引用已有实验。

|数据集|已接入的标签任务|数据与验证安排|
|---|---|---|
|PANCAN|五癌种表达分类，801 个样本、20,531 个特征|固定 640 例开发样本用于搜索；161 例历史保留评价独立管理|
|GSE4290|胶质瘤相关四类，176 个样本、54,613 个探针|分层划分及训练折内完整管线|
|GSE44076|结直肠组织三类，246 个样本、49,386 个探针|按官方患者标识分组划分|
|GSE45827|乳腺癌四亚型，130 个样本、29,873 个探针|保留上游处理表达尺度，分层验证|

特征选择包括 ANOVA、Variance、线性系数、SRG 原版/修订版和经验互信息 MID mRMR；分类器包括 LinearSVC、逻辑回归、随机森林和径向基核 SVM。扰动评价接入高斯噪声与整列缺失。来源、标签、预处理与导入格式见[数据集指南](DATASET_GUIDE.md)。

## 真实实验与验收

### 冻结的 72 项规划对照

3 个 GEO 队列 × 3 个新随机种子 × 2 档实验预算 × 4 种策略，共 **72 项任务全部完成**。联合目标为开发侧 Macro-F1≥0.85、K≤20、Jaccard≥0.25、平均绝对相关≤0.65。所有搜索封存后，统一执行同来源重复保留评价。

|策略|任务完成|联合目标达成|新实验数|平均活动时间|
|---|---:|---:|---:|---:|
|固定流程 Fixed|18/18|10/18|54|19.45 秒|
|反馈规则 Rule|18/18|10/18|54|15.99 秒|
|旧 DeepSeek 策略 LLM-v1|18/18|7/18|36|34.09 秒|
|新 DeepSeek 策略 LLM-v2|18/18|8/18|54|38.39 秒|

新旧 DeepSeek 的未达目标且仍有实验预算的结束任务从 **6 项降至 0 项**，获得少于 20 特征的合格候选任务从 **0 项增至 3 项**。模型 token 总量从 **846,919 降至 546,343（减少 35.49%）**，平均活动时间增加 4.29 秒。

新旧策略的保留 Macro-F1 队列等权差为 **+0.00260**，18 对按 ±0.005 阈值计为 **4 胜、10 平、4 负**；新策略相对 Fixed 的对应差值为 −0.00020。最终排序选中的模型均为 K20，紧凑合格候选按各自配置留存。

主矩阵执行 **198 次真实实验**，两个模型臂的最终配置另行独立重算 **36 次，全部精确复现**。独立核验完成 **4,360 项检查**。不同种子与预算共享来源样本，结果按匹配任务及队列等权汇总。

[完整优化结果](reports/agent3/benchmark/search-v2-20261206-final/UPGRADE.md) · [逐任务 CSV](reports/agent3/benchmark/search-v2-20261206-final/results.csv) · [实验协议与方法](docs/agent3/SEARCH_OPTIMIZATION.md)

### 场景、工程与论文

- 五类真实场景：自主选择数据并分类、特征预算下比较方法、依据性能与稳定性调整、噪声和缺失扰动、引用实验生成报告。
- DeepSeek 初次联调以 6 次工具调用完成 1 次真实分类实验、报告与工件导出；[调用记录](reports/agent3/deepseek-live.json)保存任务及实验 ID。
- 规划优化后 **142 项后端回归通过**；原工作台 **26 项前端测试通过**，桌面与手机浏览器验收记录分别保存。
- 课程论文已写入最新优化实验：**35 页、10 幅图、12 张表、20 条参考文献**，提交修订后 **100 项核验通过**，并完成逐页排版检查。[正文与证据](paper/public/README.md)

2026年12月11日提交修订：**144项后端回归通过**，包含真实子进程训练、预测、重启与取消；PANCAN五份统计CSV共134行，已加入仓库及本地/服务器发布包。[本次回归](reports/agent3/submission-v3.0.2-tests.xml) · [统计来源与校验](paper/public/evidence/manifest.json)。

工程测试、真实科研实验和历史结果按各自协议记录，见[验收汇总](docs/agent3/VALIDATION.md)。原 54 项多数据集对照保存在[历史评测](reports/agent3/benchmark/md-20261206-final/ANALYSIS.md)。

## 架构与开发资料

|资料|入口|
|---|---|
|现有能力与 Agent 工具映射|[仓库审查](docs/agent3/REPOSITORY_AUDIT.md)|
|主控、规划、评价与科研记忆|[系统架构](docs/agent3/ARCHITECTURE.md)|
|18 个工具及参数约束|[Tool Registry](docs/agent3/TOOLS.md) · [JSON Schema](docs/agent3/tool-registry.json)|
|任务、会话、SSE 和工件接口|[Agent API](docs/agent3/API.md) · [原平台 API](API_GUIDE.md)|
|模型配置、数据库与服务器更新|[部署指南](docs/agent3/DEPLOYMENT.md)|
|科研与教学操作|[Agent 使用指南](docs/agent3/USER_GUIDE.md) · [完整演示](docs/FINAL_DEMO.md)|
|账户、正式游戏计分与排行榜|[账户指南](docs/ACCOUNTS_AND_LEADERBOARD.md)|
|原特征选择、融合与稳定性研究|[第二轮研究正文](frontend/public/research/manuscript.md) · [科研复现](docs/RESEARCH_REFERENCE.md)|

常用开发命令：

```bash
npm --prefix frontend test
npm --prefix frontend run build
python -m pytest backend/tests/test_agent.py backend/tests/test_agent_search_policy.py backend/tests/test_agent_benchmark.py backend/tests/test_benchmark_resources.py backend/tests/test_platform2.py -q
python scripts/verify_paper_submission.py
```

平台采用单机科研工作区与单 API worker，公网服务通过 HTTPS 和认证网关部署。候选选择使用开发侧验证；最终评价在方案封存后执行。报告通过数据版本、配置、随机种子、实验 ID 和工件摘要追溯计算依据。

## 许可与版本历史

原创代码采用 [MIT 许可](LICENSE)。数据集、预训练/冻结工件及第三方组件按[许可范围](docs/LICENSE_SCOPE.md)分别管理；原始表达数据通过官方来源导入。

[3.0.2 版本说明](docs/RELEASE_v3.0.2.md) · [历史 v2.0.1](https://github.com/wujiangbin0604-cmyk/bioproject/releases/tag/v2.0.1)
