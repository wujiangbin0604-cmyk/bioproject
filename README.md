# GeneScope 2.0

**基因表达分析与机器学习科研平台，支持在线访问与本机独立运行。**

**2.1.0：GitHub源码可独立本地运行。** 已同步账户、服务端计分、真实排行榜及必要的公开研究资源。[账户与排行榜](docs/ACCOUNTS_AND_LEADERBOARD.md) · [账户API](docs/ACCOUNTS_API.md) · [本地安装](docs/LOCAL_USE.md) · [源码下载验收](docs/SOURCE_DOWNLOAD_VALIDATION_20261122.md)。服务器HTTPS安全设置保持，普通本地启动自动使用仅回环地址的HTTP账户配置；本次未更新线上服务器。

本项目研究高维表达数据中的三个问题：少量特征能保留多少分类信息、入选名单是否稳定、不同选择方法的组合是否带来实际纠错收益。贡献是共享划分与特征预算下的受控比较，以及从真实数据到结果导出的可追溯工程流程。

[课程论文正文](paper/public/README.md) · [完整演示指南](docs/FINAL_DEMO.md) · [2026年11月16日本机验收](docs/FINAL_VALIDATION.md) · [MIT原创代码许可](LICENSE) · [数据/模型/第三方许可范围](docs/LICENSE_SCOPE.md)

**线上网址：[https://47.243.232.201/](https://47.243.232.201/)** · [基因猎手](https://47.243.232.201/games/gene-hunter) · [服务器更新与免登录配置](cloud_deployment/FINAL_SERVER_UPDATE_20261109.md)

[下载服务器更新包](server_updates/GeneScope2_Final_20261109_v1.zip) · [SHA-256 校验文件](server_updates/GeneScope2_Final_20261109_v1.zip.sha256)

上述链接为**2026-11-09历史服务器包**，包含新版医疗科研仪表盘及当时的免登录配置，不包含2026-11-22账户与数据库升级。该历史包的前端文件本身无法取消服务器网关验证；新的账户更新方案保留现有网关配置。

数据集管理 → 模型配置 → 真实CV训练 → 实时监控 → 结果比较 → 单样本预测。React / TypeScript / Arco / ECharts 前端，FastAPI 与受监督Python计算进程。

[下载本地运行包](https://github.com/wujiangbin0604-cmyk/bioproject/releases/latest) · [本地安装与使用](docs/LOCAL_USE.md) · [数据集指南](DATASET_GUIDE.md) · [命令行/API](API_GUIDE.md) · [科研复现](docs/RESEARCH_REFERENCE.md)

![GeneScope实际运行截图](docs/screenshots/genescope2-research-dashboard.png)

截图来自已导入数据的实际环境。首次下载不携带原始表达矩阵、其他人的实验记录或动态注册模型；这些内容由你在本机导入和生成。

新安装的空缓存状态见[首次启动截图](docs/screenshots/genescope2-first-open.png)。

## 最快开始：下载后在本地打开

1. 安装 **Python 3.14.0** 和 **Node.js 24 LTS**（源码首次构建需要npm）。
2. 下载 [当前main源码ZIP](https://github.com/wujiangbin0604-cmyk/bioproject/archive/refs/heads/main.zip)，完整解压到较短的可写目录（Windows建议 `D:\GeneScope`），进入包含 `genescope.py` 的文件夹。
3. Windows双击 **`start_local.cmd`**；或执行下方命令。首次自动创建 `.venv-local`、安装锁定依赖、构建前端，再启动本地工作台。
4. 浏览器访问 **http://127.0.0.1:8787**。可注册本机账户、试玩或正式挑战；关闭启动终端或按 `Ctrl+C` 停止服务。

源码首次安装需要网络和Node/npm，完成构建后运行不需要Node、Docker或云服务器。旧 [Release 2.0.1](https://github.com/wujiangbin0604-cmyk/bioproject/releases/latest) 为历史成品包，不包含本次账户升级；需要新功能请下载上面的main源码。依赖和前端构建完成后可离线启动；数据集按需另行导入，首次空缓存不会伪造分析结果。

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

仓库自带的`sample_input.csv`是**合成格式示例**，用于验证完整列名和调用流程，预测输出不具有生物学意义。正式推理需使用与模型相同数据集、相同表达尺度的真实单样本CSV。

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

正式研究采用[UCI Gene Expression Cancer RNA-Seq](https://doi.org/10.24432/C5R88H)：801例、20531个匿名表达特征、五癌种，固定640例开发与161例同来源回顾性保留划分。数据由上游处理，本仓库不含原始表达矩阵。GSE4290、GSE44076、GSE45827分别支持不同GEO任务，来源、标签、预处理和患者分组见[数据指南](DATASET_GUIDE.md)，它们不是PANCAN冻结模型的外部验证。

| 正式研究观察 | 保存结果 |
|---|---|
| 全特征LinearSVC开发集5×20 CV Macro-F1折均值 | 0.99988 |
| ANOVA Top50开发集同协议折均值 | 0.99888 |
| M1在161例回顾性保留集的Macro-F1 | 0.98475，159/161例正确 |
| Top50子采样Jaccard：Variance / ANOVA / SVM系数 | 0.87795 / 0.83597 / 0.67533 |
| ANOVA50补充30个高方差特征的重复OOF变化 | 纠正16次、引入5次新错误事件 |

相关折和重复预测事件不是独立患者。原研究有早期全队列探索接触，保留集不具备完全未接触的外部独立性；没有健康对照、可靠基因标识映射或临床验证。少量输入维度不意味着上游测量成本下降，冻结M1推理仍需完整20531列。融合并非普遍优于单模型，近满分也不等于临床能力。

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

日常使用采用同端口本地工作台；开发时可分别启动FastAPI与Vite，见[双终端开发说明](WEB_DEVELOPMENT.md)。启动、导入、训练、预测和导出均有独立错误状态，不以随机数据填充空缓存。

## 本轮真实演示

2026年11月16日，官方GSE45827矩阵经校验纳入130例、29873个探针特征、4类亚型；ANOVA20 + LinearSVC实际完成3折CV，Macro-F1折均值为0.95168±0.04595。同来源实测样本GSM1116084返回Basal/TN，导出的CSV/JSON与任务工件一致。该样本参与过开发训练，此演示用于验证功能；GEO源批次校正及表达过滤已在整队列执行，内部CV属于探索性评价。这组结果单独保存，不并入上述五癌种研究。

![本机真实训练完成](docs/screenshots/final-20261116/04_training_completed.png)

![本机实测样本预测](docs/screenshots/final-20261116/08_measured_prediction.png)

## 开发检查与复现边界

```powershell
python genescope.py setup
.\.venv-local\Scripts\python.exe -m pip install -r backend/requirements-test.txt
.\.venv-local\Scripts\python.exe -m pytest backend/tests deployment/tests -q -rs
npm --prefix frontend ci
npm --prefix frontend test
npm --prefix frontend run build
```

2026年11月16日历史验收为165项后端/部署测试通过、1项因Docker引擎不可用跳过；前端26项通过。最新源码下载验收另见[下载验收记录](docs/SOURCE_DOWNLOAD_VALIDATION_20261122.md)。完整研究复现命令见[RESEARCH_REFERENCE](docs/RESEARCH_REFERENCE.md)；一次性保留集评价已完成，不应为提高成绩反复评测或据其重新选模。本轮只复核原结果与工件摘要，另跑独立软件演示。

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

科研与教学用途。模型输出是特定数据集中的类别预测，不是患癌风险、早筛或临床诊断。原创代码采用MIT；数据、模型与素材范围见`docs/LICENSE_SCOPE.md`，依赖声明保留在前端与部署目录。2.1.0同步当前实现源码；既有线上部署未因源码推送自动更新。
