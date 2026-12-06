# GeneScope 3.0 — Autonomous Bioinformatics Research Agent

自然语言科研目标 → 结构化计划 → 真实工具 → 开发集实验 → 反馈调整 → 可追溯科研报告。

默认首页为浅色三栏 Agent 工作台。保留数据集中心、实验工作台、模型预测、科研档案、账户和基因猎手，原平台总览位于 `/overview`。

## 本地启动

```powershell
python genescope.py setup
.\start_agent.cmd
```

Linux/macOS：`sh start_agent.sh`。默认访问 http://127.0.0.1:8787 。已有运行环境与前端成品时直接启动。数据需从合法官方来源另行导入，首次安装不会生成模拟科研结果。

## 3.0 已实现

- Agent 主控、任务理解、结构化工具选择、结果评价、自适应计划、科研记忆、证据与报告模块。
- 18 个严格参数工具，复用原受监督计算进程、四数据集、四分类器和折内验证。
- ANOVA、Variance、线性系数、SRG 原版/修订版、经验互信息 MID mRMR；真实训练侧冗余、验证侧噪声和缺失扰动。
- 性能/特征/稳定性/冗余/鲁棒性约束，实验次数、时间、工具调用和拟合预算；暂停、恢复、取消和历史计划。
- SQLite 会话/项目记忆、按数据版本/配置/源码摘要复用实验、SHA-256 证据、Markdown 报告和 ZIP 工件。
- SSE 真实事件、流式模型决策、实时工具/折状态、ECharts 对比、表达热图、报告预览下载与上下文追问。

## 模型配置

后端支持 OpenAI-compatible `/chat/completions` 流式函数调用。设置 `GENESCOPE_AGENT_PROVIDER=openai`、`GENESCOPE_AGENT_BASE_URL`、`GENESCOPE_AGENT_MODEL`、`GENESCOPE_AGENT_API_KEY`，见 [环境示例](config/agent.env.example)。密钥只放本机环境、项目根目录未跟踪的 `.env.agent.local` 或服务密钥管理。

未配置模型时明确使用 `adaptive-policy (无LLM)`，支持离线真实实验和固定工作流对照。已完成 DeepSeek `deepseek-flash` 真实流式工具调用及完整科研任务联调：6 次工具调用、1 次真实实验、报告和工件均完成，见 [联调记录](reports/agent3/deepseek-live.json)。

## 工程交付与使用

|内容|入口|
|---|---|
|仓库审查与能力映射|[REPOSITORY_AUDIT](docs/agent3/REPOSITORY_AUDIT.md)|
|系统架构与生命周期|[ARCHITECTURE](docs/agent3/ARCHITECTURE.md)|
|Tool Registry|[TOOLS](docs/agent3/TOOLS.md) · [JSON Schema](docs/agent3/tool-registry.json)|
|Agent API|[API](docs/agent3/API.md)|
|数据库迁移/环境/更新|[DEPLOYMENT](docs/agent3/DEPLOYMENT.md)|
|科研与教学指南|[USER_GUIDE](docs/agent3/USER_GUIDE.md)|
|测试和真实运行记录|[VALIDATION](docs/agent3/VALIDATION.md) · [真实场景](reports/agent3/acceptance.json)|
|多数据集 Agent 对照|[设计与运行](docs/agent3/BENCHMARK.md) · [54 任务结果](reports/agent3/benchmark/md-20261206-final/ANALYSIS.md) · [CSV](reports/agent3/benchmark/md-20261206-final/results.csv)|
|预算与多约束规划优化|[策略与设计](docs/agent3/SEARCH_OPTIMIZATION.md) · [72 任务新旧对照](reports/agent3/benchmark/search-v2-20261206-final/UPGRADE.md)|
|完整任务演示|[实际录屏](reports/agent3/GeneScope3_demo.webm)|
|服务器更新 ZIP|[GeneScope3_Agent_20261205.zip](server_updates/GeneScope3_Agent_20261205.zip) · [SHA-256](server_updates/GeneScope3_Agent_20261205.zip.sha256)|

![GeneScope 3.0 工作台](docs/screenshots/genescope3-workbench.png)

自动搜索仅用开发集内部验证，不读取 PANCAN 161 例保留值。搜索后的最优分数仍需冻结方案后的独立评价；不能据此作临床结论。本版是本机单用户科研工作区，沿用现有回环写保护与网关部署边界。

---

## 2.x 原平台说明与历史记录

**面向科研与教学，把基因表达数据、机器学习实验、结果解释与互动学习连成完整流程。**

GeneScope的核心是一条可以实际操作、留存证据并在本地复现的实验链路：导入合法表达数据，检查来源与质量，配置特征选择和模型，执行真实交叉验证，再比较结果、注册模型、完成预测并导出工件。课程项目同时追问：少量特征是否足够，选出的名单是否稳定，干净数据上接近的方案受到扰动后会怎样？

## 从数据到结果的完整流程

```mermaid
flowchart LR
  A["数据导入<br/>来源与质量检查"] --> B["实验配置<br/>特征预算与验证方案"]
  B --> C["训练侧拟合<br/>真实CV与实时监控"]
  C --> D["结果比较<br/>指标与特征分析"]
  D --> E["完成模型注册<br/>同任务单样本预测"]
  E --> F["保存与导出<br/>配置、结果和模型"]
```

| 环节 | 使用者做什么 | 得到什么 |
|---|---|---|
| 1. 导入与质量检查 | 选择数据集，下载或上传支持的官方表达文件，核对标签、来源、版本及患者分组 | 样本/特征统计、类别分布、质量报告和数据来源记录 |
| 2. 配置实验 | 指定分类器、特征选择方法、K、折数、重复次数、随机种子及模型参数 | 可检查和留存的实验配置 |
| 3. 真实训练与监控 | 按数据集的验证策略运行；平台选择器和拟合预处理限定在当前训练侧 | 实际逐折进度、日志、评价指标与失败/资源限制反馈 |
| 4. 比较与解释 | 查看Macro-F1、混淆矩阵、分类别表现及可用的特征结果，比较同一任务的方案 | 分类效果、错误分布和特征名单的差异 |
| 5. 注册与预测 | 复用完成实验后保存的模型，提交同数据集、同尺度、完整特征的单样本输入 | 经过输入和工件检查的类别预测；格式错误会被拒绝 |
| 6. 留存与复现 | 保存任务、配置、数据版本和模型，导出可用的CSV、JSON和图表 | 可追溯的实验记录，便于复核、比较及课程展示 |

新训练从导入表达矩阵开始。预测输入需匹配所选模型的数据集与表达尺度，具体要求见[数据集指南](DATASET_GUIDE.md)。

## 三条相互衔接的课程主线

- **工程主线：把实验做完整。** 数据、配置、训练进度、结果、模型与导出在同一平台衔接；源码支持独立本地启动，并提供空数据、任务失败和输入错误的处理提示。
- **科研主线：用对照解释结果。** 在已完成研究中，使用共享划分和特征预算，比较分类性能、名单稳定性、冗余及模拟扰动退化。原稳定性项饱和、修订未普遍改善性能、部分条件下成熟mRMR更好的结果均保留，见[第二轮公开研究正文](frontend/public/research/manuscript.md)。研究档案展示已保存实验；新上传数据通过新建任务单独评价。
- **教学主线：亲自体验特征选择。** “基因猎手”用合成热图练习观察组内波动和组间差异；试玩可直接体验，账户绑定的正式挑战由服务端计分并保存个人历史与排行榜。游戏成绩用于学习反馈。

**课程展示建议：** 导入数据 → 配置一次实验 → 查看真实训练进度 → 比较指标和特征 → 演示一次同任务预测 → 展示导出记录；再用研究档案说明方法权衡，用游戏让观众体验“选择特征”。[完整演示指南](docs/FINAL_DEMO.md) · [本地安装](docs/LOCAL_USE.md) · [账户与排行榜](docs/ACCOUNTS_AND_LEADERBOARD.md)

**2.1.0：GitHub源码可独立本地运行。** 已同步账户、服务端计分、真实排行榜及必要的公开研究资源。[账户与排行榜](docs/ACCOUNTS_AND_LEADERBOARD.md) · [账户API](docs/ACCOUNTS_API.md) · [本地安装](docs/LOCAL_USE.md) · [源码下载验收](docs/SOURCE_DOWNLOAD_VALIDATION_20261122.md)。服务器采用HTTPS安全配置；本地启动自动使用回环地址的HTTP账户配置。

[课程论文正文](paper/public/README.md) · [完整演示指南](docs/FINAL_DEMO.md) · [2026年11月16日本机验收](docs/FINAL_VALIDATION.md) · [MIT原创代码许可](LICENSE) · [数据/模型/第三方许可范围](docs/LICENSE_SCOPE.md)

**线上网址：[https://47.243.232.201/](https://47.243.232.201/)** · [基因猎手](https://47.243.232.201/games/gene-hunter) · [服务器更新与免登录配置](cloud_deployment/FINAL_SERVER_UPDATE_20261109.md)

[下载服务器更新包](server_updates/GeneScope2_Final_20261109_v1.zip) · [SHA-256 校验文件](server_updates/GeneScope2_Final_20261109_v1.zip.sha256)

上述链接为**2026-11-09历史服务器包**。账户与数据库升级请使用[账户部署说明](docs/ACCOUNTS_DEPLOYMENT.md)；服务器访问认证由网关配置管理。

实现采用React / TypeScript / Arco / ECharts前端、FastAPI与受监督Python计算进程；本机账户和正式游戏成绩使用独立SQLite数据库持久保存。

[下载本地运行包](https://github.com/wujiangbin0604-cmyk/bioproject/releases/latest) · [本地安装与使用](docs/LOCAL_USE.md) · [数据集指南](DATASET_GUIDE.md) · [命令行/API](API_GUIDE.md) · [科研复现](docs/RESEARCH_REFERENCE.md)

![GeneScope实际运行截图](docs/screenshots/genescope2-research-dashboard.png)

截图来自已导入数据的实际环境。首次下载不携带原始表达矩阵、其他人的实验记录或动态注册模型；这些内容由你在本机导入和生成。

新安装的空缓存状态见[首次启动截图](docs/screenshots/genescope2-first-open.png)。

## 最快开始：下载后在本地打开

1. 安装 **Python 3.14.0** 和 **Node.js 24 LTS**（源码首次构建需要npm）。
2. 下载 [当前main源码ZIP](https://github.com/wujiangbin0604-cmyk/bioproject/archive/refs/heads/main.zip)，完整解压到较短的可写目录（Windows建议 `D:\GeneScope`），进入包含 `genescope.py` 的文件夹。
3. Windows双击 **`start_local.cmd`**；或执行下方命令。首次自动创建 `.venv-local`、安装锁定依赖、构建前端，再启动本地工作台。
4. 浏览器访问 **http://127.0.0.1:8787**。可注册本机账户、试玩或正式挑战；关闭启动终端或按 `Ctrl+C` 停止服务。

源码首次安装需要网络和Node/npm，完成构建后运行不需要Node、Docker或云服务器。旧 [Release 2.0.1](https://github.com/wujiangbin0604-cmyk/bioproject/releases/latest) 为历史成品包，不包含本次账户升级；需要新功能请下载上面的main源码。依赖和前端构建完成后可离线启动；数据集按需导入。

macOS/Linux在解压目录执行：

```bash
sh start_local.sh
```

也可在已有兼容Python环境中启动：

```bash
python genescope.py setup
python genescope.py
```

## 从GitHub源码运行

源码版第一次需要Node.js/npm构建前端，本项目已在Node24验证。安装Python后执行：

```bash
git clone https://github.com/wujiangbin0604-cmyk/bioproject.git
cd bioproject
python genescope.py setup
python genescope.py
```

`setup`会创建`.venv-local`、安装锁定运行依赖并执行`npm ci`及前端生产构建。后续启动直接使用本地前端成品，不启动Vite开发服务器。

## 首次打开后能做什么

| 功能 | 新下载包的状态 / 下一步 |
|---|---|
| 本地工作台、配置与界面 | 安装并构建后打开；无需访问线上GeneScope |
| 本机账户、基因猎手正式成绩和排行榜 | 本机注册、服务端计分、SQLite持久保存；本地账户与线上账户独立 |
| 第二轮研究汇总和匿名正文 | 已携带允许公开的静态汇总及18张图；不含逐患者预测和私有研究模型 |
| 冻结M0–M5推理 | 包含六个原可信工件；M1同时提供命令行入口；使用精确Python3.14.0和锁定依赖 |
| GEO数据集与新模型训练 | 在数据集中心下载/上传官方Series Matrix，导入后创建实验 |
| PANCAN训练 | 另行准备原始CSV或合法研究数据位置；复用原固定640/161划分 |
| 新实验、模型、结果导出 | 本机运行后生成并持久保存 |
| 原研究历史图表 | 源码包不附带完整`results/`；复现或导入已有合规结果后显示 |

建议先导入 **GSE45827**，创建一个 `LinearSVC + ANOVA Top20 + 3折CV` 实验，完成后查看比较、特征与预测。标签、数据处理和评价范围见[数据集指南](DATASET_GUIDE.md)。

## 不打开浏览器也能使用

```bash
python genescope.py doctor
python genescope.py verify
python genescope.py data gse45827 --download
python genescope.py predict --input deployment/examples/sample_input.csv --output prediction.json
```

仓库自带的`sample_input.csv`是**合成格式示例**，用于验证完整列名和调用流程。正式推理使用与模型相同数据集、相同表达尺度的真实单样本CSV。

## 文档导航

| 目的 | 文档 |
|---|---|
| 本地运行、离线安装、端口、常见错误 | [LOCAL_USE](docs/LOCAL_USE.md) |
| 官方数据来源、纳入规则、特征和分组 | [DATASET_GUIDE](DATASET_GUIDE.md) |
| API和调用示例 | [API_GUIDE](API_GUIDE.md) |
| 前端开发、双终端模式 | [WEB_DEVELOPMENT](WEB_DEVELOPMENT.md) |
| 原始研究和全部复现命令 | [RESEARCH_REFERENCE](docs/RESEARCH_REFERENCE.md) |
| M1命令行输入/模型校验 | [deployment/README](deployment/README.md) |
| 更新记录、贡献、许可状态 | [CHANGELOG](CHANGELOG.md) · [CONTRIBUTING](CONTRIBUTING.md) · [MIT](LICENSE) · [许可范围](docs/LICENSE_SCOPE.md) |
| 自己部署服务器 | [服务器部署](cloud_deployment/GENESCOPE2_SERVER.md) |

## 数据与研究结果

正式研究采用[UCI Gene Expression Cancer RNA-Seq](https://doi.org/10.24432/C5R88H)：801例、20531个匿名表达特征、五癌种，固定640例开发与161例同来源回顾性保留划分。数据由上游处理，本仓库不含原始表达矩阵。GSE4290、GSE44076、GSE45827分别支持不同GEO任务，来源、标签、预处理和患者分组见[数据指南](DATASET_GUIDE.md)，各GEO任务独立报告。

| 正式研究观察 | 保存结果 |
|---|---|
| 全特征LinearSVC开发集5×20 CV Macro-F1折均值 | 0.99988 |
| ANOVA Top50开发集同协议折均值 | 0.99888 |
| M1在161例回顾性保留集的Macro-F1 | 0.98475，159/161例正确 |
| Top50子采样Jaccard：Variance / ANOVA / SVM系数 | 0.87795 / 0.83597 / 0.67533 |
| ANOVA50补充30个高方差特征的重复OOF变化 | 纠正16次、引入5次新错误事件 |

研究采用同来源回顾性评价，早期探索曾接触全队列；重复划分共享患者，统计按相关观测解释。数据包含五类肿瘤、匿名特征，健康对照、可靠基因映射和临床验证仍待补充。融合收益随配置变化；冻结M1推理仍需完整20531列，上游测量成本尚未评估。

## 系统架构

```mermaid
flowchart LR
  A[React / Arco / ECharts] --> B[FastAPI]
  B --> C[数据校验与版本记录]
  B --> D[受监督Python计算进程]
  D --> E[折内选择 / 标准化 / 分类]
  E --> F[任务工件与可信模型注册]
  F --> B
  B --> G[CSV / JSON / 图表导出]
```

日常使用采用同端口本地工作台；开发时可分别启动FastAPI与Vite，见[双终端开发说明](WEB_DEVELOPMENT.md)。启动、导入、训练、预测和导出均提供对应的错误提示。

## 本轮真实演示

2026年11月16日，官方GSE45827矩阵经校验纳入130例、29873个探针特征、4类亚型；ANOVA20 + LinearSVC实际完成3折CV，Macro-F1折均值为0.95168±0.04595。同来源实测样本GSM1116084返回Basal/TN，导出的CSV/JSON与任务工件一致。该样本参与过开发训练，此演示用于验证功能；GEO源批次校正及表达过滤已在整队列执行，内部CV属于探索性评价。这组结果单独保存，不并入上述五癌种研究。

![本机真实训练完成](docs/screenshots/final-20261116/04_training_completed.png)

![本机实测样本预测](docs/screenshots/final-20261116/08_measured_prediction.png)

## 开发检查与研究复现

```powershell
python genescope.py setup
.\.venv-local\Scripts\python.exe -m pip install -r backend/requirements-test.txt
.\.venv-local\Scripts\python.exe -m pytest backend/tests deployment/tests -q -rs
npm --prefix frontend ci
npm --prefix frontend test
npm --prefix frontend run build
```

2026年11月16日历史验收为165项后端/部署测试通过、1项因Docker引擎不可用跳过；前端26项通过。最新源码下载验收另见[下载验收记录](docs/SOURCE_DOWNLOAD_VALIDATION_20261122.md)。完整研究复现命令见[RESEARCH_REFERENCE](docs/RESEARCH_REFERENCE.md)。保留集采用一次性评价，模型选择基于开发集；本轮复核已保存结果与工件摘要，并单独运行软件演示。

## 目录

```text
genescope.py / start_local.*  本地启动、安装、诊断和CLI入口
local_runtime/               同端口前端/API入口及包校验
frontend/                    React工作台；Release附带dist成品
backend/                     原API、导入、真实任务和模型注册
deployment/                  原冻结M1、可信加载器、合成格式示例
datasets/registry.json       四数据集定义；下载内容保存在本机
docs/                       使用指南、研究说明和实际截图
scripts/build_local_bundle.py  从已审查Git内容构建本地运行包
```

源码中的根目录科研脚本继续保留原模块名与接口；详细作用见科研复现文档。

平台面向科研与教学，输出特定数据集中的类别预测。原创代码采用MIT；数据、模型与素材许可见[许可范围](docs/LICENSE_SCOPE.md)。服务器版本通过部署流程更新。
