# 基因表达分类的特征选择与自主实验研究

——GeneScope 3.0 平台设计与实现

来源：2026年12月14日最终提交稿 DOCX（基于12月13日格式终稿补齐致谢） 的匿名正文分发镜像。封面个人信息与自动目录省略；图表、参考文献和研究内容保留。公开权威入口为 paper/public/README.md。

## 摘要

基因表达分类涉及数据核对、特征筛选、模型评价和结果解释，分类性能、选择稳定性与特征冗余共同影响实验方案。本文以五癌种表达数据为基础，实现自主生物信息学科研平台 GeneScope 3.0，连接自然语言目标、工具调用、真实计算、反馈规划与证据报告。基础研究沿用640例开发样本和161例同来源回顾性保留样本，完成5折×20次重复交叉验证、30次分层子采样及同预算融合比较。ANOVA Top50开发集Macro-F1为0.99888，主要模型保留集Macro-F1为0.98475；Variance、ANOVA与SVM系数法的Top50子采样Jaccard分别为0.87795、0.83597和0.67533。平台通过18个科研工具实现修订SRG、mRMR、验证侧扰动与预算控制。GSE45827的130例乳腺癌亚型样本中，ANOVA Top20与Top10的3折Macro-F1分别为0.95168和0.92536；20%整列缺失时，Top20为0.76430。真实DeepSeek任务以6次工具调用在30.50秒内完成1次分类实验及报告工件导出。进一步冻结3个GEO队列、3个新种子、2档预算及4种策略，完成72项匹配任务。新旧DeepSeek的开发侧联合目标达成由7/18变为8/18，未达目标且仍有实验预算的结束任务由6项降为0项，模型token总量降低35.49%，平均活动时间由34.09秒增至38.39秒。搜索封存后，同来源重复保留Macro-F1的队列等权差为+0.00260，18对任务按±0.005阈值为4胜、10平、4负；相对固定流程的差为−0.00020。两个模型臂的36次最终配置独立重算均精确复现。实验区分流程完成与目标达成、缓存复用与独立重算，按共享样本的层级作描述性汇总。PANCAN早期探索接触、GEO上游整队列处理及单次扰动随机实现限制了结果外推。研究以性能、稳定性、冗余和扰动退化共同评价方案，并以数据版本、配置与摘要追踪实验依据，为课程研究提供可执行的科研工作台。全部比较保留原有实验协议。

关键词：基因表达分类，特征选择，科研 Agent，自适应实验，证据追溯

Feature Selection and Autonomous Experimentation for Gene Expression Classification: Design and Implementation of GeneScope 3.0

## Abstract

GeneScope 3.0 connects natural-language research goals, structured tool calls, real computation and feedback-driven planning for gene expression classification. The UCI five-cancer study uses 640 development samples and 161 same-source retrospective holdout samples. Twenty repeats of five-fold cross-validation, 30 stratified subsamples and budget-matched fusion characterize performance and stability. ANOVA Top50 obtains development and holdout Macro-F1 values of 0.99888 and 0.98475. Top50 subsampling Jaccard scores are 0.87795, 0.83597 and 0.67533 for Variance, ANOVA and support vector machine (SVM) coefficient selection.

The platform exposes 18 research tools and integrates revised stability- and redundancy-guided (SRG) selection, minimum redundancy maximum relevance (mRMR), validation-side perturbations and explicit computational budgets. On 130 GSE45827 breast cancer subtype samples, ANOVA Top20 and Top10 achieve three-fold Macro-F1 scores of 0.95168 and 0.92536. The adaptive policy uses observed performance to explore smaller feature sets. Replacing 20% of selected input columns with training-fold medians gives an ANOVA Top20 Macro-F1 of 0.76430. A live DeepSeek-driven task completes one classification experiment and exports a research report and artifacts through six tool calls in 30.50 seconds. A frozen comparison across three GEO cohorts, three fresh seeds, two experiment budgets and four planning arms comprises 72 tasks. Development-side joint goal attainment changes from 7/18 for the previous DeepSeek policy to 8/18 for the revised policy. Tasks ending with unmet goals and unused experiment budgets decrease from six to zero. Total model tokens decrease by 35.49%, while mean active time increases from 34.09 to 38.39 seconds. After sealing all searches, the cohort-equally-weighted same-source repeated holdout Macro-F1 difference is +0.00260; all 36 independent final-configuration reruns reproduce the recorded results exactly. With a ±0.005 threshold, the 18 pairs give four wins, ten ties and four losses; the mean difference relative to Fixed is −0.00020. Shared samples, historical PANCAN exploration, upstream whole-cohort preprocessing and one perturbation realization per fold limit generalization. The resulting platform supports multi-criterion experimental comparison and connects each research conclusion to dataset versions, configurations and artifact hashes.

Key words: gene expression classification; feature selection; research agent; adaptive experimentation; evidence provenance

## 第1章 引言

### 1.1 研究背景

RNA 测序（RNA sequencing，RNA-Seq）通过转录本信息刻画样本的表达状态，为肿瘤分型和异质性研究提供数据基础[1]。癌症基因组图谱计划（The Cancer Genome Atlas，TCGA）整理的多癌种分子数据，使研究者能够在统一表达空间中分析类别差异[2]。表达数据通常同时具有特征维度高、样本规模小和特征相关性强的特点，研究者需要在预测成绩、输入规模及筛选名单的可重复性之间选择合适方案。

实际分析还涉及数据导入、质量核对、验证划分、模型配置、结果比较和报告整理。人工逐项操作时，实验配置与结果文件分散在脚本和目录中，前一次实验的反馈需要研究者手工转化为下一次操作。将这些步骤组织成可执行、可调整且有记录的研究流程，构成生物信息学实验平台的工程问题。

### 1.2 特征选择与实验决策

特征选择从原始表达空间提取用于分类的变量集合。过滤式方法根据统计评分排序，嵌入式方法结合模型参数评估特征，包裹式方法以预测模型的验证表现驱动搜索[3-4]。在高维数据中，相关变量能够承担相近的分类作用，因此特征名单、名单重合程度和分类分数分别反映研究对象的不同属性。本文把特征数量、Macro-F1、选择稳定性、相关冗余和扰动退化作为共同记录的实验维度。

验证设计决定了上述指标的含义。特征筛选若接触验证样本，会把验证信息引入模型构建阶段[5]。本文将选择器、标准化器和分类器组成训练折内管线，同时保存划分索引、拟合样本数与随机种子，使筛选步骤与评价数据的使用过程有据可查。

### 1.3 相关研究

Guyon 和 Elisseeff 总结了特征选择的主要方法[3]，Saeys 等讨论了生物信息学中的高维筛选问题[4]。支持向量机（support vector machine，SVM）通过正则化学习分类边界[6]，LIBLINEAR 提供了高效线性分类器实现[7]。RNA-Seq 分类比较研究进一步将数据处理与验证协议纳入评价过程[8]。稳定性研究关注训练样本变化引起的入选名单变化，形成了集合重合、机会校正及选择频率等评价方法[9-11]。

科研 Agent 将模型决策与外部工具交互结合起来。ReAct 通过交替生成行动与接收环境反馈来更新任务计划[12]。这一交互结构为科研任务的多轮执行提供了组织方式：模型提出工具及参数，程序执行计算并返回结构化结果，后续决策继续使用这些结果。基因表达研究还需要对数据版本、验证协议和计算预算实施明确约束，并将报告中的数值连接到实际实验工件。

本文同时引入最大相关最小冗余（minimum redundancy maximum relevance，mRMR）准则，以互信息衡量特征与标签的相关性以及特征之间的信息重合[13]。在统一工具体系中，方差分析（analysis of variance，ANOVA）、Variance、稳定性与冗余引导选择（stability- and redundancy-guided selection，SRG）及 mRMR 分别提供类别相关、整体波动、重采样频率及冗余控制等选择策略。

### 1.4 研究问题与贡献

本文围绕四个研究问题（research question，RQ）开展工作。RQ1 考察减少表达特征后分类性能的变化；RQ2 考察训练数据变化时筛选集合的稳定性；RQ3 比较不同特征集合及组合规则的纠错收益；RQ4 考察科研 Agent 如何依据目标约束和实际结果组织实验、调整方案并生成可追溯报告。

研究工作包括三部分。第一部分完成共享划分、相同特征预算及实际错误变化的受控比较。第二部分构建 GeneScope 3.0，把 18 个科研工具、受监督计算进程、任务预算和科研记忆集成为自主实验系统。第三部分通过固定流程、自适应规则策略和真实 DeepSeek 工具调用，记录方案探索、扰动评价及证据报告的执行过程，并在 72 项冻结匹配任务中比较多约束规划、剩余预算使用、模型成本和搜索后保留表现。

### 1.5 论文结构

第2章介绍数据和分析方法，第3章说明实验设计与评价协议，第4章报告基础研究及 Agent 实验结果，第5章介绍平台架构、任务执行和证据管理，第6章讨论各评价维度之间的关系与后续研究安排，结论归纳主要发现。

## 第2章 数据与方法

### 2.1 数据来源与研究任务

基础研究采用 UCI Gene Expression Cancer RNA-Seq 数据集[14]，共有 801 个样本、20,531 个数值表达特征及五类癌种标签。原始列名为 gene_0 至 gene_20530，输入为上游处理后的表达量。固定划分包含 640 例开发样本和 161 例同来源回顾性保留样本，类别组成见表2-1。早期表达探索曾包含后来进入保留集的样本，保留结果按同来源回顾性协议报告。

表2-1 五癌种样本及固定划分

|类别|全部样本|开发集|回顾性保留集|
|---|---|---|---|
|BRCA|300|240|60|
|KIRC|146|116|30|
|COAD|78|62|16|
|LUAD|141|113|28|
|PRAD|136|109|27|
|合计|801|640|161|

Agent 实验采用已导入的 GSE45827 乳腺癌表达队列[15]。适配器根据官方 tumor subtype 标签纳入 Basal/TN、HER2、Luminal A 和 Luminal B 四类，共 130 例样本、29,873 个探针特征。该队列的表达值由上游执行 GC-RMA、批次与杂交校正、技术重复合并和表达过滤，平台保留导入后的数值尺度，采用内部 3 折分层交叉验证（cross-validation，CV）。 上游处理使用整队列信息并发生在本研究划分之前；训练折内管线不能消除这一预处理依赖，结果仅对应该预处理矩阵上的内部验证。

新增匹配对照纳入 GSE4290 胶质瘤相关队列[16]，共 176 个样本、54,613 个探针、4 类标签；GSE44076 结直肠组织队列[17]包含 246 个样本、49,386 个探针、3 类标签；第三个队列为上述 GSE45827。GSE44076 的肿瘤与相邻正常组织按官方 individual id 建立患者组，健康供者按对应个体标识分组，外层保留划分及开发侧 CV 均保持患者组完整。各队列保留上游处理后的表达尺度，并分别保存标签映射、版本、矩阵和样本摘要。

### 2.2 质量检查与数据版本

数据导入程序检查表达表与标签表的样本标识、列名唯一性、数值类型、缺失值和无穷值，并按样本标识对齐。PANCAN 的历史质量记录中，缺失值、无穷值、重复样本标识、重复表达谱及非数值列计数均为 0。固定样本名单保存在 split_manifest.json，后续实验复用该名单。

每次导入生成版本目录，保存表达矩阵、样本与标签元数据，以及对应的 SHA-256 摘要。GSE45827 本轮版本为 214fa88857063900。实验加载时核对矩阵和样本文件摘要，再将版本写入任务配置与结果文件。数据集版本、实验配置、运行库和引擎源码摘要共同构成重复实验识别指纹。

### 2.3 交叉验证与训练管线

PANCAN 标准实验采用 5 折分层交叉验证，重复实验采用 5 折×20 次重复，随机种子为 42。每折包含 512 例训练样本和 128 例验证样本。每轮折外预测（out-of-fold prediction，OOF）先汇合全部 640 例的预测，再计算轮级指标。100 个折共享同一开发队列，统计按相关折和重复 OOF 事件汇总。

平台新任务以完整 Pipeline 在每个训练折重新拟合选择器、标准化器与分类器[18]。拟合审计保存训练样本数和划分索引。GSE45827 的 Agent 比较保持 folds=3、repeats=1、seed=42，方法之间使用相同划分。PANCAN 640 例开发适配器与 161 例保留评价入口分别管理，自主搜索通过开发集适配器执行。

### 2.4 特征选择方法

ANOVA 根据特征的类间差异与类内波动进行排序[19]。对于类别数 c、训练样本数 n 和特征 j，F 分数写为：

$$F_j=\frac{\sum_{g=1}^{c}n_g(\bar{x}_{gj}-\bar{x}_j)^2/(c-1)}{\sum_{g=1}^{c}\sum_{i\in g}(x_{ij}-\bar{x}_{gj})^2/(n-c)}.$$　（2-1）

Variance 方法按原表达尺度的方差排序，选择完成后再拟合标准化器。基础研究的 VarianceTopK 使用样本方差；平台排序采用总体方差，固定训练折内两者相差同一常数因子。系数法在标准化后的线性模型中提取权重，基础研究使用类别系数的 L2 范数开展稳定性分析。平台的系数选择器则以类别系数绝对值的均值排序，并作为新实验的独立可配置方法。

稳定性与冗余引导选择（stability- and redundancy-guided selection，SRG）先在训练数据中构建 ANOVA 候选池，再组合相关性排序、重采样频率和平均绝对相关惩罚。原版频率按子样本 Top-M 候选计算，修订版按子样本 Top-K 名单计算；本轮比较采用后者，记作 SRG-R。候选池通常取 300，重采样 20 次，每次使用 80% 训练样本，频率权重与冗余惩罚均为 0.5。贪心选择在每一步更新候选相对于已选集合的平均绝对相关。

mRMR 采用互信息差值准则。候选特征 j 的评分为其与标签的互信息，减去其与已选特征互信息的均值[13]。实现使用训练均值加减一个训练标准差作为两个阈值，将候选表达量离散为三种状态；经验联合计数用于估计互信息。候选池由训练侧 ANOVA 排序确定，K≤300 时取前 300 个有效特征。所有阈值、候选与排序均由当前训练折计算。

基础研究与平台新任务分别保存自己的评分及并列处理规则。PANCAN 的历史 ANOVA 在边界并列时保留较大原列号，平台采用稳定降序排序并优先保留较小原列号。各阶段结果按对应实现和版本复现。

### 2.5 分类模型与评价指标

主要分类器为线性支持向量分类器（linear support vector classifier，LinearSVC），使用 C=1.0、L2 正则、squared_hinge 损失、dual=auto 和 max_iter=50000。基础实验与最初平台场景采用 seed=42，新增匹配矩阵采用第3.7节的三个随机种子。基础研究还比较 ANOVA 后的逻辑回归。平台工具另外提供随机森林与径向基核支持向量机，四类模型由统一配置对象管理。

Macro-F1 对各类别 F1 等权平均，Balanced Accuracy 对各类别召回率等权平均，Accuracy 表示正确预测比例。基础研究同时报告逐类 Precision、Recall 和 F1。本文以 Macro-F1 作为 Agent 的主要分类目标。

特征集合 A 与 B 的 Jaccard 为交集大小除以并集大小。Kuncheva 指标在等大小集合下校正随机重合[11]。基础研究的稳定性来自 30 次共享分层子采样，平台新实验的稳定性来自 3 个 CV 训练折名单形成的 3 个集合对；两种协议分别汇总。相关冗余定义为当前训练折选中特征中所有特征对的绝对 Pearson 相关均值，再按折取平均。

### 2.6 验证侧扰动

扰动分析复用来源实验的划分索引，重新拟合每个训练折的完整管线。噪声实验对验证折选中特征加入独立高斯噪声，尺度为扰动强度乘以训练折标准差。缺失实验按固定随机优先级选取 ceil(s×K) 个特征，将这些列在全部验证样本中的数值替换为训练折中位数。强度 s 取 0.05、0.10 和 0.20。

同一折中，各方法共享全特征空间的噪声矩阵和特征优先级。每个条件记录干净数据 Macro-F1、扰动后 Macro-F1 及二者差值。正差值表示性能下降，负差值表示该扰动条件下分数略有提高。评价保留每折记录，并对同一方法、机制与强度的折分数求均值。 扰动种子为 seed+1000×repeat+fold，每折仅生成一组噪声和列优先级，强度之间复用；整列缺失模拟随机选中测量通道的共同失效，并非逐样本独立缺失。曲线未包含多次独立扰动重复的随机不确定性。

## 第3章 实验设计

### 3.1 基础分类与特征预算实验

全特征基线使用 20,531 个表达特征和固定 LinearSVC。特征数量消融设置 K∈{20,50,100,300,500,1000}，比较 Variance+SVM、ANOVA+SVM 和 ANOVA+Logistic Regression。所有方案共享 PANCAN 开发样本及 100 个训练、验证索引，以相同预算分析分类表现及训练、验证差距。

### 3.2 稳定性实验

跨方法重合使用相同训练折上的 ANOVA 与 Variance Top50。方法内折间稳定性使用 100 个训练折产生的 4,950 对名单。分层子采样实验从 640 例开发样本中抽取 30 组、每组 512 例的训练子集，各方法与 K 共用这些子集，每个配置形成 435 对名单。三种协议分别描述跨方法差异、训练折变化及子采样变化。

### 3.3 融合与仲裁实验

固定预算融合在 K=20 和 K=50 下比较单方法及不同配额组合。并集实验以实际特征数量配置同预算单方法对照。增量实验在 ANOVA Top50 上补充 10、20 或 30 个原名单之外的高方差特征，并增加 Top60、70、80 对照。预测变化分为纠正错误与新增错误，统计单位为重复 OOF 预测事件。

硬投票使用 ANOVA50+SVM、Variance50+SVM 和 ANOVA50+Logistic Regression 三个成员，三者预测均异时采用第一成员。仲裁实验在外层 5×20 划分中增加内层 5 折，以外层训练样本的 OOF 结果学习分歧规则。触发条件为同一模式至少涉及 10 名患者，且相对参考模型的净纠错人数至少为 2。

### 3.4 六冻结模型的回顾性评价

历史保留评价固定六个模型：M0 为全特征 SVM，M1 为 ANOVA50+SVM，M2 为 Variance20+SVM，M3 为 ANOVA300+SVM，M4 为 ANOVA50 加 30 个高方差特征，M5 为三模型硬投票。M1 为主要报告模型。六方案在 640 例开发集拟合后评价 161 例保留样本，沿用保存的 Wilson 区间和 2,000 次分层 Bootstrap 区间。配置、预测生成和标签评价步骤记录在历史工件中，本轮论文修订读取这些汇总记录。

### 3.5 自主研究任务与固定流程对照

平台验收包含五种任务：自主选择已导入数据并建立分类实验；在指定特征预算下比较方法；依据性能与稳定性调整计划；比较噪声和缺失条件；引用已完成实验生成科研报告。场景之间共享项目记忆，完成实验按照指纹复用。记录同时区分新实验数量、候选结果数量和工具调用次数。

固定流程与动态规则策略采用各自独立的项目目录，保持 GSE45827 版本、K 上限 20、目标 Macro-F1=0.85、最多 3 次实验、3 折、seed=42 和方法列表一致。固定流程按 ANOVA、Variance、SRG-R 的顺序保持 K=20；动态规则策略在性能达到目标后尝试 K 减半，再根据已完成配置选择其他方法。两种策略均由可复现规则执行。DeepSeek 多轮决策另设真实模型任务，单独记录模型、工具序列、实验与耗时。

任务完成率按正常完成任务数除以提交任务数计算。目标达成率依据性能、特征数以及任务中设置的稳定性、冗余和扰动退化阈值检查。运行时间包含任务活动时间与工具等待。分类器拟合预算计入 CV 折拟合、最终注册拟合及扰动重拟合。复现检查包括同配置缓存重放和独立项目重新计算两种方式。

### 3.6 DeepSeek 真实工具调用任务

模型任务使用 deepseek-flash 和 OpenAI-compatible Chat Completions 接口[20]，通过流式函数参数选择工具。目标是核对 GSE45827 的来源和质量，以 ANOVA Top20+LinearSVC 完成一次 3 折内部验证，再读取结果、生成报告和导出工件。任务预算为 1 次实验、16 次工具调用、300 秒和 8 次分类器拟合，seed=42，目标 Macro-F1=0.85。

模型每轮接收目标、硬约束、已完成工具的结构化结果和当前目标评价，再决定下一工具。工具执行器校验参数、预算与数据版本，实际分类交由受监督工作进程完成。报告程序从实验结果文件读取指标，调用记录同时保存实验 ID、耗时和工件引用。

### 3.7 冻结的多队列规划优化对照

新对照矩阵包含 GSE4290、GSE44076 和 GSE45827 三个队列，随机种子为 13、101 和 2027，实验预算为 2 次和 4 次，形成 18 个“队列—种子—预算”匹配单元。每个单元执行固定流程（Fixed）、反馈规则策略（Rule）、旧 DeepSeek 策略（LLM-v1）和新 DeepSeek 策略（LLM-v2），合计 72 项任务。Fixed 按 ANOVA、Variance、SRG-R、mRMR 顺序保持 K=20；Rule 使用第5.3节的反馈规则；两个 LLM 策略均使用 deepseek-flash，关闭 thinking，并由程序验证其工具与参数。旧策略加载 f4668af 版本归档源码和固定数据库结构，在独立命名空间、记忆与模型目录运行；四臂共享核对一致的分类引擎。

任务联合目标为 Macro-F1≥0.85、K≤20、训练折名单 Jaccard≥0.25、平均绝对 Pearson 相关≤0.65，至少完成两个候选。每项任务使用 LinearSVC、C=1.0、开发侧 3 折 CV，最多 24 次工具调用和 360 秒活动时间；拟合预算为实验预算的 4 倍，计入 3 折拟合和一次开发集完整拟合。新策略以实测约束缺口和剩余预算生成候选菜单，模型从合法配置中选择下一步。两个 LLM 臂的模型请求、实际返回模型名及 usage 分别归档。

每个种子先划出约四分之一同来源样本作为外层保留集。GSE4290 和 GSE45827 采用分层随机划分；GSE44076 采用四折分层分组划分中的第一折。搜索任务接触开发侧矩阵，所有 72 项搜索完成后统一封存任务状态和候选选择，再计算所选模型的外层预测。最终模型由同一评价器按照联合目标、目标检查数、0.005 的 Macro-F1 档位、特征数、相关冗余和拟合成本排序。每个预算单元均按该排序选择最终模型，紧凑合格候选同时按配置单独留存。

配对单位为同一队列、种子及预算下的策略任务。先在队列内汇总，再对三个队列等权平均。不同种子及预算的观察共享来源样本；队列内六项任务的标准差描述这六次运行的离散程度。新旧保留 Macro-F1 差值大于 0.005、介于 ±0.005 及小于 −0.005 时，分别记为胜、平、负。任务完成率与开发侧联合目标达成率分别报告，外层成绩在搜索封存后单独汇总。

协议在主矩阵运行前冻结并保存源码摘要。先前诊断采用的种子为 7、42 和 2026，功能校准使用 GSE44076、seed=7；这些记录分别归档。资源中断按预设规则保存，恢复后使用新项目重新执行该单元，主矩阵统计读取最终有效的 72 项任务；规划与执行失败按其任务状态记录。四臂共享相同资源队列，内存检查门槛为 512 MiB，并预留 64 MiB 余量。活动时间包含模型响应、工具执行和期间的资源检查等待；墙钟时间及资源等待诊断另行保存，表4-8采用任务记录中的活动时间。最终对两个 LLM 臂各 18 个选定配置进行独立项目重算，并核对配置、划分、指标和预测。

## 第4章 实验结果与分析

### 4.1 PANCAN 特征数量与分类性能

全特征 LinearSVC 的开发集 5×20 CV Macro-F1 均值为 0.99988。表4-1给出相同特征预算下的分类比较。

表4-1 相同特征预算下的开发集 Macro-F1 与 Balanced Accuracy

|K|Variance + SVM|ANOVA + SVM|ANOVA + LR|
|---|---|---|---|
|20|0.99633 /​ 0.99519|0.99419 /​ 0.99351|0.99486 /​ 0.99429|
|50|0.99855 /​ 0.99804|0.99888 /​ 0.99849|0.99714 /​ 0.99619|
|100|0.99895 /​ 0.99863|0.99940 /​ 0.99920|0.99626 /​ 0.99499|
|300|0.99977 /​ 0.99983|1.00000 /​ 1.00000|0.99817 /​ 0.99755|
|500|0.99994 /​ 0.99996|0.99994 /​ 0.99996|0.99868 /​ 0.99823|
|1000|1.00000 /​ 1.00000|1.00000 /​ 1.00000|0.99868 /​ 0.99823|

K=20 时，Variance+SVM 的 Macro-F1 为 0.99633，ANOVA+SVM 为 0.99419；K=50 时，ANOVA 提高到 0.99888，Variance 为 0.99855。ANOVA 在 K=300 时达到 1.00000，在 K=500 时为 0.99994。方法排序及分数变化共同反映了特征预算和分类器的作用。相同预算对照为后续自动规划提供了具体实验单位。

![科研图表](figures/fig03_topk_macro_f1.png)

图4-1 PANCAN 不同特征预算下的分类表现。数据为 100 个相关验证折的均值与样本标准差，原图纵轴范围为 0.985—1.004。

### 4.2 筛选稳定性

相同训练折上的 ANOVA 与 Variance Top50 跨方法 Jaccard 均值为 0.16730，平均交集 14.32 个特征。各自 100 个训练折名单的 Jaccard 分别为 0.82974 和 0.89037。表4-2列出共享分层子采样的结果，Top50 的 Kuncheva 指标分别为 Variance 0.93446、ANOVA 0.90990 和系数法 0.80223。

表4-2 30 次分层子采样的 Jaccard 均值

|K|Variance|ANOVA|SVM系数法|
|---|---|---|---|
|20|0.88059|0.73189|0.64395|
|50|0.87795|0.83597|0.67533|
|100|0.91675|0.87812|0.67150|
|300|0.94278|0.88771|0.71014|
|500|0.94406|0.89177|0.71340|
|1000|0.94876|0.88498|0.69300|

Variance 在六个 K 下的名单稳定性均高于 ANOVA；分类实验中，两者的相对排序随 K 改变。稳定性与分类成绩由此形成互补的评价信息。系数法 Top50 的 Jaccard 为 0.67533，其结果对应标准化线性模型的权重排序。

![科研图表](figures/fig04_stability.png)

图4-2 30 次 512/640 分层子采样的 Jaccard 与 Kuncheva。误差棒为 435 个相关集合对的样本标准差。

### 4.3 融合和集成结果

表4-3报告固定预算与增量融合。等配额 K=20 的 Macro-F1 为 0.99661，K=50 为 0.99790；两种预算下的相对表现不同。Top50 并集平均包含 85.68 个特征，Macro-F1 为 0.99954。ANOVA50 增补 30 个高方差特征后，Macro-F1 为 0.99961，同预算 ANOVA80 和 Variance80 分别约为 0.99882 和 0.99881。

表4-3 融合方案与同预算对照

|方案|实际特征数均值|Macro-F1均值|
|---|---|---|
|ANOVA20|20.00|0.99419|
|Variance20|20.00|0.99633|
|等配额20|20.00|0.99661|
|ANOVA50|50.00|0.99888|
|Variance50|50.00|0.99855|
|等配额50|50.00|0.99790|
|Top50并集|85.68|0.99954|
|并集同预算ANOVA|85.68|0.99881|
|并集同预算Variance|85.68|0.99881|
|ANOVA50+方差30|80.00|0.99961|
|ANOVA80|80.00|0.99882|
|Variance80|80.00|0.99881|

ANOVA50 增补 30 个高方差特征在 12,800 次重复 OOF 事件中纠正 16 次错误、新增 5 次错误，总错误从 17 次降至 6 次。硬投票的 Macro-F1 为 0.99769，新增 18 次错误，合计 35 次错误。固定分歧规则的 Macro-F1 为 0.99973，纠正 14 次、新增 1 次错误；内层学习与保守回退策略的触发次数均为 0。400 条模式记录中，分歧模式最多涉及 2 名患者，既定触发规则保持参考模型决策。

![科研图表](figures/fig06_fusion.png)

图4-3 增量融合及相同特征预算对照，数据为 100 个相关验证折的均值与样本标准差。原图纵轴范围为 0.994—1.002。

### 4.4 回顾性保留集结果

表4-4汇总六个冻结模型在 161 例保留样本上的结果。M1 正确预测 159 例，Macro-F1 为 0.98475，Balanced Accuracy 为 0.98036；两次错误分别为 COAD→LUAD 和 LUAD→BRCA。Accuracy 的 95% Wilson 区间为 [0.95584,0.99659]，保存的 Macro-F1 分层 Bootstrap 区间为 [0.95849,1.00000]。

表4-4 六冻结模型的同来源回顾性保留集表现

|模型|特征数|错误数|Accuracy|Macro-F1|Balanced Accuracy|
|---|---|---|---|---|---|
|M0|20531|0|1.00000|1.00000|1.00000|
|M1|50|2|0.98758|0.98475|0.98036|
|M2|20|2|0.98758|0.98952|0.98952|
|M3|300|0|1.00000|1.00000|1.00000|
|M4|80|1|0.99379|0.99471|0.99286|
|M5|85|2|0.98758|0.98475|0.98036|

M4 使用 80 个特征，纠正其中一例，Macro-F1 为 0.99471。M5 与 M1 的结果相同。M0 和 M3 的错误数均为 0，Accuracy Wilson 区间下界为 0.97670。零错误样本的 Bootstrap 重采样保持零错误，因此对应 Macro-F1 区间为 [1,1]。主要报告模型继续采用预定 M1，其他模型按冻结配置并列呈现。

![科研图表](figures/fig07_holdout.png)

图4-4 六模型 Macro-F1 及保存的 95% 分层 Bootstrap 区间，评价样本数为 161，重采样次数为 2,000。

### 4.5 GSE45827 方法比较与特征压缩

表4-5列出相同 3 折划分下的方法表现。ANOVA Top20 的 Macro-F1 为 0.95168，SRG-R Top20 为 0.94281，mRMR Top20 为 0.90477，Variance Top20 为 0.77808。SRG-R 的平均绝对相关为 0.56434，低于 ANOVA 的 0.57886；两者的 Jaccard 分别为 0.39804 和 0.36508。mRMR 的冗余均值为 0.57385，Jaccard 为 0.16527。

表4-5 GSE45827 的实际分类与特征评价

|方法|K|Macro-F1|折分数SD|Jaccard|平均绝对相关|
|---|---|---|---|---|---|
|ANOVA|20|0.95168|0.04595|0.36508|0.57886|
|ANOVA|10|0.92536|0.04523|0.27778|0.56186|
|SRG-R|20|0.94281|0.04031|0.39804|0.56434|
|mRMR MID|20|0.90477|0.01442|0.16527|0.57385|
|Variance|20|0.77808|0.06895|0.79434|0.35059|

动态策略在 ANOVA Top20 达到性能目标后尝试 Top10，得到 Macro-F1=0.92536、Jaccard=0.27778。该结果满足 0.85 性能目标和 20 特征上限，提供了 10 特征候选。任务评价器综合目标达成、分类成绩、特征数和成本排序，当前排序首位仍为 ANOVA Top20。图4-5同时显示分类表现、稳定性和冗余，便于识别候选之间的取舍。

![科研图表](figures/fig06_agent_comparison.png)

图4-5 GSE45827 候选的分类性能、训练折 Jaccard 和平均绝对相关，数值读取自实际实验结果；各方法共用 3 折划分。

### 4.6 噪声与缺失扰动

表4-6汇总两个 Top20 候选的扰动后 Macro-F1。噪声强度从 0.05 增加到 0.20 时，ANOVA 从 0.94291 变化为 0.91695，SRG-R 从 0.94291 变化为 0.93455。整列缺失对这两个候选的影响更大：20% 缺失时，ANOVA 为 0.76430，SRG-R 为 0.74082。

表4-6 验证侧扰动后的 Macro-F1

|机制|强度|ANOVA20|SRG-R20|
|---|---|---|---|
|噪声|0.05|0.94291|0.94291|
|噪声|0.10|0.94291|0.93409|
|噪声|0.20|0.91695|0.93455|
|整列缺失|0.05|0.87203|0.88037|
|整列缺失|0.10|0.79005|0.81809|
|整列缺失|0.20|0.76430|0.74082|

ANOVA 在 20% 缺失下的平均退化为 0.18738，SRG-R 为 0.20199。该任务设置最大退化为 0.20，ANOVA 达到这一目标。SRG-R 在噪声强度 0.20 时退化 0.00826，小于 ANOVA 的 0.03473；在 20% 缺失下，两者的排序相反。扰动机制因此为选择策略提供了额外的评价条件。

![科研图表](figures/fig07_robustness.png)

图4-6 同一 3 折协议下的高斯噪声和整列缺失曲线；噪声尺度与缺失替换值由各训练折确定，纵轴为 Macro-F1。

### 4.7 自主任务与固定流程对照

五类场景均完成预定流程。表4-7同时记录工具调用、新实验数与运行时间。方法比较任务获得三个候选，其中两个来自新计算；扰动任务使用前序候选，另行执行验证折重拟合。这样的记录方式保留了实验复用在完整任务中的作用。

表4-7 五类场景的执行记录

|场景|候选数|新实验数|工具调用|秒数|
|---|---|---|---|---|
|自主选择数据集并建立分类实验|1|1|9|5.31|
|指定特征预算比较筛选方法|3|2|12|22.30|
|根据性能与稳定性调整计划|3|1|12|6.20|
|噪声与缺失扰动比较|2|0|13|12.31|
|引用历史实验生成科研报告|2|0|11|2.42|

匹配的固定流程与动态规则策略均执行 3 次新实验、12 次工具调用，并预留 12 次分类器拟合。固定流程耗时 15.83 秒，动态规则策略耗时 11.72 秒。前者依次计算 ANOVA20、Variance20 和 SRG-R20；后者计算 ANOVA20、ANOVA10 和 Variance20。两者均达到 0.85 性能目标，动态策略额外形成满足目标的 Top10 候选。初次平台验收的对照包含一对匹配任务，记录其具体执行成本和候选变化。

同配置缓存重放复用原实验 ID 和指标，产生 0 次新实验。独立项目重新计算产生 3 次新实验，耗时 11.69 秒，精确复现各候选的 Macro-F1、Jaccard、相关冗余和划分摘要。固定与动态对照、缓存重放及独立重算分别记录，使任务效率与结果复现有各自明确的统计单位。

### 4.8 DeepSeek 多轮决策结果

真实模型任务按顺序调用 inspect_dataset、analyze_data_quality、create_experiment、get_experiment_results、generate_research_report 和 export_research_artifacts，共 6 次工具调用，完成 1 次新实验，活动时间 30.50 秒。实验获得 Macro-F1=0.95168、Jaccard=0.36508 和平均绝对相关=0.57886，达到预设性能与特征目标。

任务 ID 为 c831223ba320403e9380ddf52fd97482，实验 ID 为 73125337c0f147bcb810d96f287a72da。报告与导出文件引用该实验及其结果摘要，联调记录保存模型名 deepseek-flash、工具参数、执行状态和耗时。模型承担工具选择，指标由本机实验引擎计算，报告由工件驱动生成。该任务记录了自然语言目标至实际结果、报告和工件的完整执行过程。

### 4.9 多队列规划优化与新旧策略比较

冻结矩阵的 72 项任务均正常完成科研流程，产生 198 次真实搜索实验、792 次分类器拟合预算记录和 677 次工具调用。四臂每臂各 18 项任务，表4-8分别列出流程完成、开发侧四项联合目标、计算数量与平均活动时间。Fixed 和 Rule 各有 10/18 项任务达到联合目标，LLM-v1 为 7/18，LLM-v2 为 8/18。新旧 18 对中，目标达成状态发生 2 次改善和 1 次下降。

表4-8 冻结矩阵各策略的执行与目标达成

|策略|流程完成|联合达标|新实验数|平均活动秒数|
|---|---|---|---|---|
|Fixed|18/​18|10/​18|54|19.45|
|Rule|18/​18|10/​18|54|15.99|
|LLM-v1|18/​18|7/​18|36|34.09|
|LLM-v2|18/​18|8/​18|54|38.39|

LLM-v1 与 LLM-v2 分别完成 36 和 54 次新实验；未达联合目标且仍有新实验预算的结束任务由 6 项降至 0 项。获得 K<20 且四项约束全部合格候选的任务由 0 项增至 3 项。最终排序选中的模型在四臂中均为 K=20，紧凑候选按其配置单独留存。Fixed、Rule、LLM-v1 和 LLM-v2 的工具调用总数分别为 216、216、119 和 126。

两个 LLM 臂分别发起 137 和 144 次模型请求，所有请求均返回 usage。模型 token 总量由 846,919 降至 546,343，下降 35.49%；平均活动时间由 34.09 秒增至 38.39 秒，增加 4.29 秒。图4-7并列显示目标达成与模型用量，体现预算使用、目标收益及执行成本各自的变化。

![科研图表](figures/fig09_policy_outcomes.png)

图4-7 四种规划方式的开发侧联合目标达成数与模型 token 总量。每臂 18 项匹配任务；Fixed 和 Rule 由程序规则执行，模型 token 为 0。目标按四项阈值联合检查，模型用量读取服务返回的 usage。

表4-9报告搜索封存后的保留集 Macro-F1。GSE4290 中四策略均有 0/6 项开发侧联合目标达成；GSE44076 中对应 Fixed、Rule、LLM-v1、LLM-v2 的目标达成数为 4、4、1、2；GSE45827 中均为 6/6。开发侧约束与外层分类表现由不同记录汇总，两个评价维度共同用于比较策略。

表4-9 所选模型的同来源重复保留集 Macro-F1（均值±样本标准差）

|队列|Fixed|Rule|LLM-v1|LLM-v2|
|---|---|---|---|---|
|GSE4290|0.571±0.020|0.571±0.020|0.554±0.029|0.558±0.030|
|GSE44076|0.864±0.039|0.864±0.039|0.873±0.036|0.871±0.039|
|GSE45827|0.941±0.023|0.946±0.016|0.941±0.023|0.946±0.016|

每格包含同一队列、同一策略的 3 个种子×2 档预算，共 6 项任务。标准差按六项任务计算，保留样本随种子变化，同一种子两档预算共用该划分。显示值保留三位小数，完整精度保存于实验记录和证据映射。

LLM-v2 相对 LLM-v1 的保留 Macro-F1 队列内均值差分别为 GSE4290 +0.00397、GSE44076 −0.00178 和 GSE45827 +0.00561，队列等权平均为 +0.00260。18 对任务按 ±0.005 阈值分类为 4 胜、10 平、4 负，配对差值见图4-8。LLM-v2 相对 Fixed 的队列等权差值为 −0.00020；Rule 相对 Fixed 为 +0.00187。

![科研图表](figures/fig10_holdout_deltas.png)

图4-8 LLM-v2 减去 LLM-v1 的 18 个匹配保留 Macro-F1 差值。横轴按队列、种子、预算排序；竖线表示每对任务的实测差值，虚线为 ±0.005 分类阈值，零线表示成绩相同。

两个 LLM 臂的 36 次最终配置独立重算全部精确复现。该重算另产生 36 次实验和 144 次拟合预算记录，与主矩阵合计为 234 次实验、936 次拟合预算记录。独立核验器完成 4,360 项检查，覆盖源码、开发矩阵绑定、患者分组、工件摘要、候选选择和外层预测重算，全部通过。

## 第5章 GeneScope 3.0 设计与实现

### 5.1 系统架构与模块复用

GeneScope 3.0 沿用 React、TypeScript、Arco Design 和 ECharts 前端，以及 FastAPI 后端和受监督 Python 工作进程。数据集中心、实验工作台、模型预测、研究档案、用户账户和基因猎手保留各自入口，科研 Agent 工作台成为默认首页。系统架构见图5-1。

![科研图表](figures/fig01_agent_architecture.png)

图5-1 GeneScope 3.0 自主实验架构。规划器通过注册表调用实际工具，评价结果进入下一轮计划，科研记忆和证据管理贯穿任务全过程。

Agent Orchestrator 负责生命周期和预算，Task Planner 负责目标理解与结构化计划，Tool Registry 保存工具描述与参数 Schema，Tool Executor 连接数据与实验服务。Result Evaluator 核对候选目标，Adaptive Planner 根据已测结果更新下一步。Research Memory、Evidence Manager 和 Report Generator 分别保存研究过程、绑定工件和生成报告。模型提供商以统一接口接收目标与工具返回值，调用参数由同一执行层校验。

### 5.2 科研工具与参数约束

18 个工具覆盖数据发现与导入、质量和表达分析、特征选择、实验创建与查询、候选比较、稳定性与冗余评价、扰动实验、模型查询与预测、历史检索、报告及工件导出。表5-1按研究阶段归纳其职责。工具参数使用严格类型、数据集白名单及数值边界，额外字段由验证器拒绝。

表5-1 科研工具体系

|阶段|工具|主要返回|
|---|---|---|
|数据准备|list_datasets、inspect_dataset、import_dataset、analyze_data_quality、analyze_gene_expression|来源、版本、质量统计与表达热图|
|实验执行|select_features、create_experiment、get_experiment_status、get_experiment_results|配置、任务状态、指标、模型与实验 ID|
|方案评价|compare_experiments、analyze_feature_stability、analyze_feature_redundancy、evaluate_robustness|同协议比较、Jaccard、冗余及扰动曲线|
|模型应用|list_registered_models、predict_sample|可信模型元数据与同尺度单样本预测|
|科研留存|search_research_archive、generate_research_report、export_research_artifacts|历史实验、报告、工件和 SHA-256 清单|

单次调用记录 call_id、工具名、参数、开始时间、状态、耗时、实验 ID、输出及工件引用。昂贵计算复用原 Jobs 服务与进程监督机制，手动实验、Agent 实验和扰动任务共享计算锁。平台根据采样资源用量实施内存和作业超时控制，取消操作停止相应进程树。

### 5.3 目标评价与自适应规划

任务约束包括目标 Macro-F1、最大特征数、最低 Jaccard、最高平均绝对相关、最大扰动退化，以及实验、工具调用、拟合次数和活动时间预算。评价器逐项生成目标检查，形成目标达成状态与候选排序。

SearchPolicy 读取开发侧实际结果，维护发现数据、绑定版本、质量检查、候选搜索、扰动评价、报告、导出和完成等阶段。每轮返回约束缺口、剩余实验数、拟合数、工具数和时间，以及可执行候选菜单。冗余约束未达时优先比较 Variance、mRMR 和 SRG-R，稳定性约束未达时优先比较 Variance、SRG-R 和 mRMR。已完成配置按方法与 K 记录，用于避开重复搜索。

当候选通过全部已设约束后，规划器保留该候选并探索更少特征；若缩小后的 K 未达约束，则在失败下界与合格上界之间继续取中点。达到特征下界、预算用尽或候选空间覆盖后进入报告与导出。任务设置鲁棒性目标时，候选先完成扰动评价，再进入全约束合格集合。评价器优先比较目标达成与检查数，再将 Macro-F1 按 0.005 分档，结合特征数量、相关冗余和拟合成本排序；原始精确指标同步保存。

模型每轮接收实测反馈和当前候选菜单，从程序提供的合法配置中选择工具。提供商按阶段裁剪函数和参数取值，执行层继续验证。仍可进行有效搜索时，提前结束或跳至报告的提议返回修订反馈；连续三次非法提议将任务记为失败，提议与反馈写入计划历史。该流程把模型选择与程序约束共同组织为混合规划机制。正常完成状态、目标达成状态和停止原因分别持久化。

### 5.4 科研记忆、复用与生命周期

科研记忆采用 SQLite WAL，保存会话消息、项目任务、计划修订和事件游标。会话追问继承项目、数据集和约束，生成新的任务记录。任务记录排队、运行、暂停、取消、失败、预算耗尽和完成状态，并提供暂停后的恢复操作；服务重启后保留研究记录，由用户恢复任务。暂停保存完成实验和逐折工件；恢复后继续规划，单次拟合的重新计算采用新的实验调用。

实验指纹包含标准化配置、数据版本、矩阵和样本摘要、运行库及引擎源码摘要。复用时检查来源实验完成状态、已有证据摘要和可信模型注册记录，再把结果绑定到新任务。已完成计算由此成为同项目后续研究的可引用资源。

### 5.5 证据与报告

数据来源记录、实验配置、随机种子、逐折结果、选择名单、模型元数据和图表共同构成证据链。工件引用保存路径、字节数、SHA-256 和实验 ID，下载端核对绑定关系及当前摘要。报告中的分类与扰动数值读取实际结果文件，并附目标检查、决策摘要和实验引用。

报告以 Markdown 提供预览与下载，工件 ZIP 保存任务快照与 manifest。复现者根据数据版本重新导入来源矩阵，再使用相同配置和划分执行计算。科研过程由“研究任务—工具调用—实验—工件”四层标识连接，便于从结论回查产生该结论的配置和结果。

### 5.6 Agent 工作台与工程验证

工作台采用浅色三栏布局。左栏提供研究导航、历史会话与原功能入口；中栏显示自然语言目标、动态计划、真实任务进度、候选结果及报告；右栏显示工具调用、数据集、表达热图、证据和工件。服务器发送事件（server-sent events，SSE）驱动快照更新，模型公开文本分片和工具状态写入同一任务事件流。ECharts 随实际完成的验证折和实验结果更新。

![科研图表](figures/fig08_workbench.png)

图5-2 GeneScope 3.0 工作台实际页面，研究导航、任务交互和执行证据分别位于三栏。

规划优化后的后端回归共 142 项通过，覆盖多约束候选、剩余预算、阶段工具菜单、旧策略隔离及资源队列。原工作台验收的 26 项前端测试及桌面与手机浏览器流程记录继续保留。浏览器以独立项目创建一次真实计算，完成计划更新、结果查看、报告预览下载和原功能导航；390 像素视口下完成图表与布局检查。发布包保存逐文件 SHA-256 清单，支持新解压目录中的启动和完整性检查。

## 第6章 讨论

### 6.1 特征数量、分类能力与名单稳定性

PANCAN 结果表明，当前五癌种任务将 20,531 个输入特征压缩至 50 个后仍保留较高分类成绩。方法排序随 K 改变，说明特征预算是比较选择器时的关键条件。GSE45827 的 Top20 与 Top10 结果进一步给出了性能与输入规模的具体取舍：以 Macro-F1 目标 0.85 为例，两者均达到要求，Top10 的输入规模减少一半。

稳定性提供另一个决策维度。PANCAN 中 Variance 的子采样名单更稳定，GSE45827 中 SRG-R 提高了相对于 ANOVA 的 CV 名单重合，同时降低了平均绝对相关。研究者可以根据后续注释、验证成本和容许的分类变化，为多个评价维度设置不同优先级。入选频率对应给定算法和样本变化下的重复选择，表达特征的生物学解释还依赖探针映射与功能资料。

### 6.2 冗余、融合与扰动机制

融合实验把输入预算与组合规则分别纳入对照。增量保留 ANOVA50 后补充特征，固定预算融合则替换原名单中的部分特征，两者改变决策边界的方式不同。纠正和新增错误的计数显示了这种变化在具体预测上的作用。

扰动实验进一步区分噪声和特征列缺失。GSE45827 中，SRG-R 的平均绝对相关为 0.56434，ANOVA 为 0.57886；20% 高斯噪声下，SRG-R 的退化较小，20% 整列缺失下，ANOVA 的剩余性能较高。两类扰动产生了不同的候选排序，冗余与扰动机制据此共同评价。

### 6.3 自主实验中的决策与执行

固定流程将实验顺序预先写定，动态策略在每次返回后读取实测指标和预算。新增矩阵将联合目标设为分类性能、特征数量、名单稳定性和相关冗余，LLM-v2 在 18 个匹配单元中比 LLM-v1 多 1 项任务达到联合目标，同时将 6 项未达目标且仍有新实验预算的结束任务降为 0 项。三项任务获得更少特征的合格候选，说明实测反馈与完整约束检查共同改变了探索路径；最终排序在性能档位与特征数量之间继续采用预定规则，四臂最终模型的 K 均为 20。

目标收益伴随成本变化。LLM-v2 多执行 18 次新实验，平均活动时间增加 4.29 秒，模型 token 总量下降 35.49%。程序按阶段裁剪工具菜单，模型在该菜单中完成选择，记录中保留每次请求的 usage。各机制共同构成本轮优化，单个机制的贡献可通过逐项移除实验进一步量化。

搜索后的保留评价给出了另一组观察：新旧 DeepSeek 的队列等权 Macro-F1 差为 +0.00260，18 对任务为 4 胜、10 平、4 负；GSE44076 的差值为 −0.00178。LLM-v2 相对 Fixed 的平均差为 −0.00020，Fixed 与 Rule 的联合目标达成数均为 10/18。该矩阵显示了各策略在约束完成、预算分配、模型用量和保留成绩上的具体取舍。模型负责合法候选之间的选择，程序负责约束和真实执行，两者的分工由工具日志与计划历史共同记录。

### 6.4 数据条件与后续研究

PANCAN 的五癌种分析采用既有同来源回顾性协议；新增三队列对照采用开发侧搜索与封存后同来源重复保留评价。GSE44076 按患者分组，GSE4290 和 GSE45827 按样本分层划分。不同种子共享来源样本，同一种子两档预算共用外层划分，因此配对与队列等权汇总保留其数据层级。三个队列继续沿用各自上游处理后的表达矩阵，结果对应这些已处理矩阵及其标签任务。

后续研究将以来源、平台和人群不同的队列执行预先冻结的策略，比较更广的特征预算与分类器组合；以逐项移除多约束菜单、预算继续规则和参数裁剪的实验分解各组件贡献；核验探针与基因映射，并结合功能资料解释稳定入选特征。工程扩展包括项目协作权限、任务检查点、来源数据管理和不同模型提供商下的成本评价。

## 结论

本文以高维基因表达分类为研究对象，完成了特征压缩、选择稳定性、融合互补性与自主实验的统一研究。PANCAN 的 ANOVA Top50 在开发集重复交叉验证中获得 Macro-F1=0.99888，主要模型在 161 例同来源回顾性保留样本中获得 0.98475。共享子采样显示，Variance、ANOVA 与系数法形成了不同的选择稳定性；增量融合的纠错和新增错误记录给出了组合收益的具体来源。

GeneScope 3.0 通过 18 个科研工具，将自然语言目标、受约束规划、实际实验、反馈评价和证据报告连接起来。GSE45827 的动态策略发现了达到目标的 ANOVA Top10 候选，噪声与缺失实验给出了候选在不同扰动机制下的性能变化。DeepSeek 真实任务以 6 次工具调用完成分类实验和报告工件导出，验证了模型决策与现有科研引擎协同执行的完整流程。

三队列、三新种子、两档预算与四种规划方式形成的 72 项任务均完成科研流程。新旧 DeepSeek 的联合目标达成数由 7/18 变为 8/18，未达目标且仍有新实验预算的结束任务由 6 项降为 0 项，模型 token 总量下降 35.49%，平均活动时间增加 4.29 秒。封存后同来源重复保留 Macro-F1 的队列等权差为 +0.00260；两个模型臂的 36 次最终配置独立重算全部精确复现。这些记录共同呈现了多约束规划改进后的目标、执行成本与复现表现。

平台以数据版本、配置、随机种子、实验 ID 和工件摘要组织科研记忆，支持同配置复用与独立重算。研究由此形成了从“配置并运行单次实验”到“围绕目标持续比较方案并留存依据”的实验组织方式，为基因表达分类研究和课程教学提供了可执行的科研工作台。

## 参考文献

[1] WANG Z, GERSTEIN M, SNYDER M. RNA-Seq: a revolutionary tool for transcriptomics[J]. Nature Reviews Genetics, 2009, 10(1): 57-63. DOI: 10.1038/nrg2484（https://doi.org/10.1038/nrg2484）.

[2] CANCER GENOME ATLAS RESEARCH NETWORK, WEINSTEIN J N, COLLISSON E A, et al. The Cancer Genome Atlas Pan-Cancer analysis project[J]. Nature Genetics, 2013, 45(10): 1113-1120. DOI: 10.1038/ng.2764（https://doi.org/10.1038/ng.2764）.

[3] GUYON I, ELISSEEFF A. An introduction to variable and feature selection[J/OL]. Journal of Machine Learning Research, 2003, 3: 1157-1182[2026-11-07]. https://www.jmlr.org/papers/v3/guyon03a.html.

[4] SAEYS Y, INZA I, LARRAÑAGA P. A review of feature selection techniques in bioinformatics[J]. Bioinformatics, 2007, 23(19): 2507-2517. DOI: 10.1093/bioinformatics/btm344（https://doi.org/10.1093/bioinformatics/btm344）.

[5] AMBROISE C, MCLACHLAN G J. Selection bias in gene extraction on the basis of microarray gene-expression data[J]. Proceedings of the National Academy of Sciences of the United States of America, 2002, 99(10): 6562-6566. DOI: 10.1073/pnas.102102699（https://doi.org/10.1073/pnas.102102699）.

[6] CORTES C, VAPNIK V. Support-vector networks[J]. Machine Learning, 1995, 20(3): 273-297. DOI: 10.1007/BF00994018（https://doi.org/10.1007/BF00994018）.

[7] FAN R E, CHANG K W, HSIEH C J, et al. LIBLINEAR: a library for large linear classification[J/OL]. Journal of Machine Learning Research, 2008, 9(61): 1871-1874[2026-11-07]. https://www.jmlr.org/papers/v9/fan08a.html.

[8] ZARARSIZ G, GOKSULUK D, KORKMAZ S, et al. A comprehensive simulation study on classification of RNA-Seq data[J]. PLOS ONE, 2017, 12(8): e0182507. DOI: 10.1371/journal.pone.0182507（https://doi.org/10.1371/journal.pone.0182507）.

[9] KALOUSIS A, PRADOS J, HILARIO M. Stability of feature selection algorithms: a study on high-dimensional spaces[J]. Knowledge and Information Systems, 2007, 12(1): 95-116. DOI: 10.1007/s10115-006-0040-8（https://doi.org/10.1007/s10115-006-0040-8）.

[10] NOGUEIRA S, SECHIDIS K, BROWN G. On the stability of feature selection algorithms[J/OL]. Journal of Machine Learning Research, 2018, 18(174): 1-54[2026-11-07]. https://www.jmlr.org/papers/v18/17-514.html.

[11] KUNCHEVA L I. A stability index for feature selection[C/OL]//Proceedings of the IASTED International Conference on Artificial Intelligence and Applications (AIA 2007). [S.l.]: ACTA Press, 2007: 390-395[2026-11-07]. https://actapress.com/PaperInfo.aspx?PaperID=29484&reason=500.

[12] YAO S, ZHAO J, YU D, et al. ReAct: Synergizing Reasoning and Acting in Language Models[C/OL]//International Conference on Learning Representations. [S.l.]: [s.n.], 2023[2026-12-06]. https://arxiv.org/abs/2210.03629.

[13] PENG H, LONG F, DING C. Feature selection based on mutual information: criteria of max-dependency, max-relevance, and min-redundancy[J]. IEEE Transactions on Pattern Analysis and Machine Intelligence, 2005, 27(8): 1226-1238. DOI: https://doi.org/10.1109/TPAMI.2005.159.

[14] FIORINI S. gene expression cancer RNA-Seq[DS/OL]. UCI Machine Learning Repository, 2016[2026-11-07]. DOI: 10.24432/C5R88H（https://doi.org/10.24432/C5R88H）.

[15] NCBI GENE EXPRESSION OMNIBUS. Expression data from Breast cancer subtypes (GSE45827)[DS/OL]. 2016-03-24[2026-12-06]. https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE45827.

[16] NCBI GENE EXPRESSION OMNIBUS. Expression data of glioma samples from Henry Ford Hospital (GSE4290)[DS/OL]. 2006-04-10[2026-12-06]. https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE4290.

[17] NCBI GENE EXPRESSION OMNIBUS. Gene expression data from healthy, adjacent normal and tumor colon cells (GSE44076)[DS/OL]. 2014-03-14[2026-12-06]. https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE44076.

[18] PEDREGOSA F, VAROQUAUX G, GRAMFORT A, et al. Scikit-learn: machine learning in Python[J/OL]. Journal of Machine Learning Research, 2011, 12(85): 2825-2830[2026-11-07]. https://www.jmlr.org/papers/v12/pedregosa11a.html.

[19] SCIKIT-LEARN DEVELOPERS. f_classif[EB/OL]. [2026-11-07]. https://scikit-learn.org/stable/modules/generated/sklearn.feature_selection.f_classif.html.

[20] DEEPSEEK. Tool Calls[EB/OL]. [2026-12-06]. https://api-docs.deepseek.com/guides/tool_calls/.

## 附录1 实验与证据索引

表附1-1列出论文主要结果与公开来源，路径相对项目根目录。PANCAN 统计文件的原始来源、规范化规则和 SHA-256 见 paper/​public/​evidence/​manifest.json；完整证据映射见 evidence_map.json。

表附1-1 实验与公开证据索引

|内容|来源文件|
|---|---|
|固定开发与回顾性保留划分|data/​split_manifest.json|
|PANCAN 特征数量比较|paper/​public/​evidence/​pancan/​classification_cv_summary.csv|
|30 次子采样稳定性|paper/​public/​evidence/​pancan/​feature_stability_summary.csv|
|融合与错误变化|paper/​public/​evidence/​pancan/​fusion_cv_summary.csv、fusion_paired_summary.csv|
|六冻结模型评价|paper/​public/​evidence/​pancan/​final_test_summary.csv|
|Agent 五场景、对照与独立重算|reports/​agent3/​acceptance.json、summary.json|
|DeepSeek 鉴权与流式调用|reports/​agent3/​deepseek-connection.json|
|DeepSeek 真实科研任务|reports/​agent3/​deepseek-live.json、deepseek-live-report.md|
|原工程与页面验收|reports/​agent3/​backend-tests.xml、deepseek-tests.xml、browser.json|
|冻结匹配矩阵协议与源码|reports/​agent3/​benchmark/​search-v2-20261206-final/​protocol.json、source-snapshot.zip|
|72 项搜索、保留预测与状态封存|同一目录下 results.json、runs/​、outer/​、search-seal.json|
|策略聚合与新旧配对|同一目录下 summary.json、upgrade-summary.json|
|36 次独立重算与核验|同一目录下 replays/​、verification-independent.json|
|规划优化后端回归|reports/​agent3/​search-optimization-tests.xml|
|公开论文与统计校验|paper/​public/​validation.json、scripts/​verify_paper_submission.py|

DeepSeek 实验的 3 折划分 SHA-256 为 77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471。模型 ID 为 58f17cbdb1db48ae9890dc878e26df8a，运行库与完整输入特征清单保存在对应注册模型元数据中。版本目录保存矩阵与样本摘要，任务记录保存工具调用及报告引用。

基础研究的固定开发指纹为 23413d45a8bad213a2190d0bde01d5030ebcc8370c34397f88277c4b4fc69da5；复现时以来源记录中的完整原值为准。基础研究、平台规则实验与真实模型任务按各自的实验配置分别复现。

规划优化实现对应代码提交 1195112；旧策略基准为 f4668af。冻结矩阵源码 ZIP 的 SHA-256 为 89aaf9eccf78bcdd79a3429469511715342524c100897ea42ad66d4a5fb817bc。每个配对单元以 case_id 关联 task_id、experiment_id、开发侧版本、外层划分摘要和预测工件，完整对应关系见 evidence_map.json。资源中断与先前诊断记录保存于各自运行目录，主矩阵来源目录为 search-v2-20261206-final。

## 致谢

感谢公开数据集的提交者和维护者，以及本项目所使用开源软件的开发与维护人员。公开数据、方法文献和软件工具为本课程项目的实现与复核提供了基础。本文已在数据来源、参考文献和许可说明中列明相关出处。
