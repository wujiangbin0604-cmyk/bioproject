# 高维RNA-Seq数据中癌种分类的特征压缩、稳定性与互补性分析

——基于五癌种数据的实证研究

# 摘要

RNA-Seq数据分析需要同时考察特征数量、分类性能和选择稳定性。本研究使用UCI五癌种801例、20531个特征的数据，沿用640例开发集与161例同来源回顾性保留集的划分，比较ANOVA、高方差选择及线性分类器。实验采用5×20重复分层交叉验证、30次分层子采样和同预算融合对照。ANOVA Top50的开发集Macro-F1均值为0.99888，原主要模型M1的保留集Macro-F1为0.98475。Top50子采样Jaccard分别为Variance 0.87795、ANOVA 0.83597和SVM系数法0.67533，稳定性排序与分类性能排序并不始终一致。增量融合在重复OOF中纠正16次错误，同时引入5次新错误。固定预算融合未普遍改善结果，硬投票没有增益，内层学习仲裁也未达到启用条件。这些结果表明，少量表达特征可以保留较强的癌种判别能力，但组合方法的收益受具体配置限制。早期探索曾接触后来的保留样本，特征身份匿名，研究也缺少外部验证，因此结果不能证明筛查能力或临床泛化能力。

关键词：RNA-Seq；癌种分类；特征压缩；特征选择稳定性；互补性


# Abstract

Feature Compression, Stability and Complementarity for Cancer-Type Classification in High-Dimensional RNA-Seq Data

Dimensionality reduction, predictive performance and feature-selection stability are different objectives in RNA-Seq analysis. This study uses a UCI five-cancer dataset containing 801 samples and 20,531 features, retaining the existing split of 640 development samples and 161 same-source retrospective holdout samples. ANOVA and variance-based selection with linear classifiers are compared using five-fold cross-validation repeated 20 times, 30 stratified subsamples, and feature-fusion comparisons with matched budgets.

ANOVA Top50 achieved a mean development Macro-F1 of 0.99888; the existing primary model, M1, achieved a holdout Macro-F1 of 0.98475. For Top50 selection under subsampling, mean Jaccard similarities were 0.87795 for variance-based selection, 0.83597 for ANOVA and 0.67533 for the SVM-coefficient method. Their stability ranking did not yield a consistent predictive-performance ranking. Incremental fusion corrected 16 error events and introduced five new errors across repeated out-of-fold predictions. Fixed-budget fusion did not consistently improve performance, hard voting provided no benefit, and learned arbitration did not meet its activation conditions.

The results suggest that a small feature set can retain strong cancer-type discrimination in this dataset, whereas the benefit of combining methods is conditional. Prior exploratory exposure to samples later assigned to the holdout set, anonymous feature identifiers and the absence of external validation limit evaluation independence and biological interpretation. These results do not establish screening performance or clinical generalization.

Keywords: RNA-Seq; cancer-type classification; feature compression; feature-selection stability; complementarity


# 第一章 引言

## 1.1 研究背景

RNA测序（RNA-Seq）记录样本的基因表达状态，研究者可据此比较肿瘤分型及其异质性[1]。癌症基因组图谱计划（TCGA）系统整理了多癌种分子数据，使表达谱成为比较不同肿瘤的一类观测信息[2]。本研究使用UCI发布的五癌种表达数据[3]，以癌症类别预测任务考察高维特征选择方法的表现。研究比较的是已有算法在统一协议下的结果，类别判别成绩不能直接解释为致病机制。

## 1.2 高维基因表达数据的分类挑战

表达谱的特征数通常远多于样本数。训练样本有限时，模型可能难以区分有效信息与偶然关联，相关基因也可能重复表达相近信息。特征选择能够减少输入，但筛选结果本身存在不确定性：两个训练子集可能选出不同名单，分类成绩却相近。因此，研究需要同时报告特征数量、类别均衡表现和筛选稳定性，不能只比较准确率[4-5]。如果在全部数据上筛选特征后再做交叉验证，验证样本的信息就会提前进入建模过程，造成选择偏倚[6]。

## 1.3 国内外相关研究

Guyon和Elisseeff从过滤式、包裹式与嵌入式方法等角度总结了特征选择问题[4]；Saeys等进一步讨论了其在生物信息学中的用途[5]。支持向量机通过正则化控制分类边界，是高维分类的常用基础模型[7]，LIBLINEAR则提供了线性分类器的有效实现[8]。面向RNA-Seq的比较研究表明，分类效果需要结合数据处理方式、数据条件和评价协议解释[9]，不能脱离任务宣布某一模型普遍占优。

特征选择稳定性反映训练数据变化后入选名单的一致程度。Kalousis等比较了高维空间中的选择稳定性[10]，Nogueira等讨论了稳定性度量的性质[11]，Kuncheva提出了校正随机重合的集合一致性指标[12]。这些研究为比较筛选可靠性提供了方法。本研究在共享划分和固定特征预算下开展对照，分别考察少量特征的分类能力、名单的可重复程度，以及集合差异能否带来净纠错收益。研究将这些问题放在同一数据与评价协议下分析，不提出新算法，也不推导普遍适用的优胜方法。

## 1.4 研究目标

本研究围绕三个问题开展实验。RQ1考察ANOVA F-score和高方差选择在减少表达特征后，能否保持接近全特征基线的性能。RQ2关注训练数据变化时入选集合是否稳定，以及稳定性如何随K改变。RQ3比较ANOVA与高方差集合的分类互补性，分析配额融合、并集、投票和仲裁的实际收益。三个问题分别对应特征压缩、选择可靠性和互补性，研究目标是完成受控比较，不是提出新算法。

本研究在共享开发划分和特征预算下，同时比较分类表现与名单稳定性，分别评价压缩程度、预测能力和选择的可重复性。同预算单方法对照及纠错、新增错误记录用于判断融合收益是否仅来自输入维度增加，没有收益的组合也予以保留。GeneScope将数据版本、实验配置、运行状态、结果导出和模型推理关联起来，便于回查每次分析的来源与配置。本研究沿用已有算法，尚未验证生物标志物或临床效用。

## 1.5 论文组织结构

第二章说明数据、方法与泄漏控制，第三章给出比较协议，第四章呈现实验结果。第五章介绍GeneScope平台及既有实现验证，第六章讨论结果适用范围和研究局限，最后以结论归纳研究发现。总体技术路线见图1。

![研究总体技术路线](figures/fig01_workflow.png)

图1 研究总体技术路线。依据既有源码和冻结协议绘制；所有开发实验限于640例，161例评价引用历史汇总。


# 第二章 数据与方法

## 2.1 数据来源

本研究采用UCI Gene Expression Cancer RNA-Seq数据集[3]，其中有801个样本、20531个数值表达特征，以及乳腺癌BRCA、肾透明细胞癌KIRC、结肠腺癌COAD、肺腺癌LUAD和前列腺腺癌PRAD五类标签。原始特征名为gene_0至gene_20530。本项目没有重新比对测序读段或计数，不能将输入视为未经处理的计数矩阵。平台新增的GEO任务与三个RQ分开分析。样本与固定划分见表1，类别分布见图2。

表1 五癌种样本及固定划分

| 类别 | 全部样本 | 开发集 | 回顾性保留集 |
|---|---:|---:|---:|
| BRCA | 300 | 240 | 60 |
| KIRC | 146 | 116 | 30 |
| COAD | 78 | 62 | 16 |
| LUAD | 141 | 113 | 28 |
| PRAD | 136 | 109 | 27 |
| 合计 | 801 | 640 | 161 |

数据来源：DATA01的既有class_distribution.csv；单位为样本，保留集分布仅引用历史质检记录。

![五癌种样本分布](figures/fig02_class_distribution.png)

图2 五癌种样本分布。来源为DATA01既有计数；纵轴为样本数；不读取表达矩阵或重新统计保留标签。

## 2.2 数据质量检查

data_loader.py检查原始CSV表头，以免读取工具自动重命名重复列而造成漏检。程序根据sample_*标识核对表达表与标签表的样本集合，检查ID是否唯一，再按ID对齐两表。Class标签必须完整，gene_*列必须唯一且为数值。程序还检查缺失值、无穷值、重复表达谱及预期维度和类别。历史data_quality.json记录的缺失值、无穷值、重复ID、重复表达谱和非数值列均为0。质检没有在全数据上拟合标准化器或特征选择器，后续读取器也提供仅解析640个开发样本数值的严格模式。

<!-- evidence: DATA01 -->

## 2.3 数据划分与交叉验证

初始划分使用train_test_split，按类别分层，参数为test_size=0.2和random_state=42，得到640个开发样本与161个保留样本。data/split_manifest.json保存固定ID名单和数据指纹。后续实验核对并复用这份名单，不重新随机划分。数据版本、完整SHA256及复核范围见附录A。

标准协议采用打乱样本顺序的5折分层交叉验证，扩展协议使用scikit-learn的RepeatedStratifiedKFold，执行5折×20次重复[13]，随机种子均为42。每折包含512个训练样本和128个验证样本。实验分别汇总100个折分数和20轮折外预测（OOF）分数；每轮OOF指标先合并640例预测再计算。100折反复使用相同样本，不是100个独立实验，12800条重复OOF记录也不等于12800名受试者。

<!-- evidence: DATA01; RQ1-B5; RQ1-B100 -->

## 2.4 特征选择

ANOVA对每个特征计算类别间与类别内均方比。令训练样本数为n、类别数为c，第g类有n_g个样本，特征j的类别均值和总均值分别为x̄_gj和x̄_j，则

$$F_j=\frac{\sum_{g=1}^{c}n_g(\bar{x}_{gj}-\bar{x}_j)^2/(c-1)}{\sum_{g=1}^{c}\sum_{i\in g}(x_{ij}-\bar{x}_{gj})^2/(n-c)}.$$

SelectKBest(f_classif)按分数保留Top-K[14]。本研究将其作为排序过滤器，未据此进行逐基因显著性声明。高方差方法按原表达尺度的样本方差

$$s_j^2=\frac{1}{n-1}\sum_{i=1}^{n}(x_{ij}-\bar{x}_j)^2$$

排序，不使用标签。管线在完成选择后拟合标准化器，因为提前标准化会使非恒定特征的方差接近相同。VarianceTopK使用ddof=1，分数并列时优先选择原列号较小的特征。ANOVA稳定升序排列分数，再取最后K项，因此边界分数相同时优先保留原列号较大者。Variance与SVM系数法采用降序排列，并列时优先选择原列号较小者。消融审计保留常数特征的未定义分数，只在排序副本中将其设为负无穷，并检查入选特征的分数是否有限。

SVM系数法只参与稳定性比较。程序在每次训练子采样中拟合标准化后的全特征LinearSVC，再按各类别系数的L2范数I_j=√(Σ_g w_gj²)排序。该值描述特征在当前模型中的判别权重，不表示致病效应。本项目没有筛选系数Top-K后重新分类的正式结果，因此不将该方法加入分类性能排行榜。

<!-- evidence: RQ1-K; RQ2-SUB30 -->

## 2.5 分类模型

全特征基线为StandardScaler→LinearSVC；筛选模型为选择器→StandardScaler→分类器。LinearSVC固定C=1.0、L2正则、squared_hinge损失、dual='auto'、max_iter=50000、tol=10⁻⁴、class_weight=None和random_state=42。辅助模型为ANOVA后的LogisticRegression，采用lbfgs和L2正则，C及迭代上限同前。完整消融的工厂额外明确l1_ratio=0。使用scikit-learn Pipeline组织估计步骤[13]。

feature_selection.py提供了K与C的网格搜索接口，但正式结果来自固定配置实验。预留接口不代表已经完成调参，C=1也不是搜索得到的最优值。

## 2.6 评价指标

Accuracy为正确预测比例。对类别g，Precision_g=TP_g/(TP_g+FP_g)，Recall_g=TP_g/(TP_g+FN_g)，F1_g=2Precision_gRecall_g/(Precision_g+Recall_g)。Macro-F1对五类F1等权平均，Balanced Accuracy对五类Recall等权平均，用于补充总体准确率对类别数量的敏感性。Precision与Recall按类报告，不将其混同于整体指标。

集合A、B的Jaccard为|A∩B|/|A∪B|；对等大小K集合，Kuncheva指标为(r−K²/p)/(K−K²/p)，其中r为交集大小，p为候选特征总数[12]。入选频率为某特征被选次数除以抽样次数。稳定性计算中的大量集合对共享特征集合，均按描述统计解释[10-11]。

## 2.7 实验复现与数据泄漏控制

程序为每折克隆一条未拟合的Pipeline，选择器、标准化器和分类器只使用当前训练折。拟合审计保存实际样本数、输入一致性、数据指纹和折索引。融合评分缓存与训练矩阵、标签顺序及样本ID绑定，不能跨训练范围替换。冻结配置和软件环境另存为JSON。最终评价前固定六模型及主要报告模型，程序在全部模型拟合并保存预测后才读取保留标签。

现存审计支持上述训练范围控制，但源码实现、历史审计通过和本次只读复核分别说明不同情况。早期全801例探索可视化涉及后来划入保留集的表达及标签关联，现有资料无法逐次量化这些接触对方案决策的影响。后续折内拟合不能消除已经发生的历史接触[6]。最终评价仍应解释为同来源回顾性检验，不能视为完全未接触的外部验证。

<!-- evidence: RQ1-K; RQ3-FUSION; FINAL01 -->


# 第三章 实验设计

表2概括各项实验的范围、配置及对应研究问题，完整工件索引见附录A。

表2 实验协议与证据对应

| 证据ID | 数据及统计单位 | 操作与固定配置 | 用途 |
| --- | --- | --- | --- |
| RQ1-B5/B100 | 开发640；5折或100相关折/20轮 | 折内标准化；C=1、seed42 | 基线与划分波动 |
| RQ1-K | 同640、同5×20索引 | 六K；三管线；筛选后标准化 | 压缩及同预算比较 |
| RQ2-FOLDS | 100同折跨方法配对；方法内4950对 | Top50；训练集合间比较 | 跨方法重合/折间稳定性 |
| RQ2-SUB30 | 30组512/640；每配置435相关对 | 共享分层子采样、seed42；三选择器 | 稳定性、频率、机会校正 |
| RQ3-FUSION/VOTE/ARB | 相同外层5×20；仲裁内层5折 | 同预算/增量；投票及规则回退 | 错误互补与新增错误 |
| FINAL01 | 开发640拟合；历史161保留 | M0—M5固定；M1主要；2000次已存Bootstrap | 回顾性评价，不再选模 |

说明：100折、20轮和435集合对均共享样本或集合，不是相同数量的独立重复。配置与结果的实际文件路径见附录A。

## 3.1 全特征分类基线

基线使用全部20531个表达特征和固定配置的LinearSVC，执行标准5折评价，再以相同配置完成5×20重复评价。实验据此考察五癌种在全特征空间中的可分性，以及分数对划分的敏感程度。训练分数与验证分数分别保存，训练成绩高并不证明模型具备泛化能力。

## 3.2 不同Top-K的特征选择消融实验

实验设置K∈{20,50,100,300,500,1000}，比较高方差+LinearSVC、ANOVA+LinearSVC和ANOVA+LogisticRegression。各方案复用相同开发集及100个训练和验证索引，C保持1.0。Top50专项实验用于核对同预算结果，完整消融用于分析Top-K变化趋势。评价包括Macro-F1、Balanced Accuracy以及训练与验证差距，不预设选择器的优劣。K=300等候选配置来自开发实验，不能因为保留集成绩更好就更换主要报告模型。

## 3.3 特征选择稳定性实验

稳定性实验分别考察跨方法重合、方法内折间稳定性和训练样本扰动。同一训练折上的ANOVA与Variance集合用于比较不同方法的重合程度；100个训练折中同一种Top50方法产生的4950对集合用于描述方法内稳定性。样本扰动实验使用StratifiedShuffleSplit，从640个开发样本中抽取30组子样本，每组包含512例，各方法和K共用这些子样本。每种方法与K的组合都得到30个集合和435个集合对，计算Jaccard、Kuncheva及入选频率。系数法也参与样本扰动比较，但不评价筛选后的分类性能。三类协议分别报告，不能根据集合对数量构造独立样本置信区间。

## 3.4 特征融合与互补性实验

固定预算实验在K=20和50下比较单方法、等配额融合及偏向单方法的配额。等配额先取ANOVA前半配额，再按方差顺序补足未入选特征，确保总预算固定；其他配额按既定主次顺序执行。集合实验比较交集、并集和各自独有部分，并为并集增加相同实际特征数的单方法对照。增量实验在ANOVA Top50上补充10、20或30个尚未入选的高方差特征，同时加入Top60、70和80单方法对照。所有选择在训练折内完成。

实验结合性能差和预测变化判断互补性。相对参考模型，原来错误、现在正确的预测记为纠正，原来正确、现在错误的预测记为新增错误。重复OOF中的计数表示预测事件，不能当作独立样本人数。不同特征集合未必有利于融合，增加特征后的收益还需与同预算单方法对照比较。

## 3.5 集成学习与动态仲裁补充实验

三模型硬投票使用A=ANOVA Top50+SVM、B=Variance Top50+SVM、C=ANOVA Top50+LR。等权按标签多数决定，三者均不同则固定采用A，不输出概率。动态仲裁复用外层5×20划分，内层在外层训练样本中执行5折以学习分歧规则，外层验证标签不参与学习。固定分歧规则来自已有开发错误模式的观察，作为探索性补充；内层学习策略则单独报告触发与纠错表现。两者均不自动进入最终六模型定义。

## 3.6 最终保留集评价

以final_holdout.py及final_configuration.json为准：M0为全特征SVM；M1为ANOVA Top50+SVM；M2为Variance Top20+SVM；M3为ANOVA Top300+SVM；M4为ANOVA Top50加30个未入选高方差特征，共80个特征；M5为前述三模型硬投票，其B成员使用Top50，不能误写为M2的Top20。现存配置将M1指定为主要报告模型；其角色不会因本表比较结果而调整。

六方案仅在完整640例开发集上拟合，再一次性评价161例保留样本。论文沿用已保存的Accuracy 95% Wilson区间和Macro-F1分层Bootstrap区间，原程序设置2000次重采样，种子为42。final_configuration.json的frozen_at记录为2026年10月17日23:03:24，时间来自未带时区的本机记录。现存源码依次执行冻结配置、开发拟合、生成并保存无标签预测，最后读取保留标签，最终审计也记载了相同顺序。这些记录保存在可变的本地文件中，缺少第三方时间戳或正式预注册，只能支持本地文件记载的流程，不能独立证明全部历史行为。23:10的完成记录包括后处理，不等于首次评分时间。本次语言修订仅引用已有汇总，没有重新评分或重采样。



<!-- evidence: RQ1-B5; RQ1-B100; RQ1-T50; RQ1-K; RQ2-FOLDS; RQ2-SUB30; RQ3-FUSION; RQ3-VOTE; RQ3-ARB; FINAL01 -->


# 第四章 实验结果与分析

## 4.1 基线分类性能

固定C=1的全特征LinearSVC在标准5折开发评价中，验证Macro-F1与Balanced Accuracy均为1.00000。该基线用于判断五癌种在全特征空间中的可分性。扩展到5×20重复评价后，100折Macro-F1为0.99988±0.00124，Balanced Accuracy均值为0.99991，20轮OOF Macro-F1均值为0.99988。两种汇总结果接近，但统计单位不同，不能互换。接近满分的开发成绩说明线性模型容易区分当前任务，不能证明跨队列泛化能力。旧记录中的标签置乱选项没有执行，研究也没有据此获得置乱负对照结果。

<!-- evidence: RQ1-B5; RQ1-B100 -->

## 4.2 不同特征数量对分类性能的影响

三条固定配置管线共用100折索引，用于比较减少特征后的性能变化。表3每格依次报告Macro-F1 / Balanced Accuracy，图3展示分数随K的变化。两项指标均为100折验证分数的均值，轮级OOF结果单独保存。

表3 相同特征预算下的开发集Macro-F1与Balanced Accuracy

| K | Variance + SVM | ANOVA + SVM | ANOVA + LR |
| --- | --- | --- | --- |
| 20 | 0.99633 / 0.99519 | 0.99419 / 0.99351 | 0.99486 / 0.99429 |
| 50 | 0.99855 / 0.99804 | 0.99888 / 0.99849 | 0.99714 / 0.99619 |
| 100 | 0.99895 / 0.99863 | 0.99940 / 0.99920 | 0.99626 / 0.99499 |
| 300 | 0.99977 / 0.99983 | 1.00000 / 1.00000 | 0.99817 / 0.99755 |
| 500 | 0.99994 / 0.99996 | 0.99994 / 0.99996 | 0.99868 / 0.99823 |
| 1000 | 1.00000 / 1.00000 | 1.00000 / 1.00000 | 0.99868 / 0.99823 |

数据来源：RQ1-K的classification/cv_summary.csv，筛选level=validation_fold；均为100折验证分数均值，特征单位为个，指标范围0–1。

![不同K下的分类性能](figures/fig03_topk_macro_f1.png)

图3 不同K下的Macro-F1变化。由RQ1-K原CSV重绘；640例、5×20、C=1；误差棒为相关折样本SD。纵轴截断为0.985—1.004，灰区表示均值加SD可超1，不代表指标超出[0,1]。

K=20时，高方差SVM的Macro-F1为0.99633，高于ANOVA SVM的0.99419。K=50时两者排序改变，ANOVA为0.99888，高方差为0.99855。ANOVA在K=300时达到1.00000，而K=500时两种SVM方案均为0.99994，性能并未随特征数严格单调提高。ANOVA LR在K=20时高于对应的ANOVA SVM，在其他预定K下则低于后者，说明方法表现同时受K和分类器影响，不能预先认定监督选择更好。Top20与Top50仅占原始维度约0.10%和0.24%，却已接近基线的开发性能。多种特征可能重复包含类别信息，单变量排序也没有直接优化多变量分类边界，因此增加K未必持续改善成绩，SVM与LR的排序也可能不同[4-5]。本研究没有检验特征相关结构，这些只是候选解释。性能接近仅适用于当前数据与协议，研究未做非劣效检验，不能据此认定两种方案等效。

<!-- evidence: RQ1-K; RQ1-T50; DATA01 -->

## 4.3 特征选择稳定性分析

图5展示同折跨方法的交集分布。同一训练折上，ANOVA与Variance Top50的跨方法Jaccard均值为0.16730，平均交集为14.32个特征，说明两种排序选出的名单差异较大。在100个训练折间分别比较同一种方法时，ANOVA与Variance的Jaccard均值为0.82974和0.89037。这些数值来自不同折的4950对集合，与同折跨方法重合描述的是不同问题，不能合并解释为同一稳定性指标。

表4和图4报告了30次共享分层子采样的结果。Top50下，Variance、ANOVA和SVM系数法的Jaccard分别为0.87795、0.83597和0.67533，Kuncheva分别为0.93446、0.90990和0.80223。Variance在六个K下的稳定性均高于ANOVA。ANOVA的稳定性随K增加总体较高，但K=1000时比K=500略低，因此并非单调提高。

表4 30次分层子采样的选择稳定性

| K | Variance | ANOVA | SVM系数法 |
| --- | --- | --- | --- |
| 20 | 0.88059 | 0.73189 | 0.64395 |
| 50 | 0.87795 | 0.83597 | 0.67533 |
| 100 | 0.91675 | 0.87812 | 0.67150 |
| 300 | 0.94278 | 0.88771 | 0.71014 |
| 500 | 0.94406 | 0.89177 | 0.71340 |
| 1000 | 0.94876 | 0.88498 | 0.69300 |

数据来源：RQ2-SUB30的stability/stability_summary.csv；30组512例子采样，每配置435个相关集合对；数值为Jaccard均值。

![不同方法稳定性](figures/fig04_stability.png)

图4 同一30次512/640分层子采样的Jaccard及Kuncheva，由RQ2-SUB30汇总重绘。误差棒为435个相关配对的样本SD，非置信区间；两纵轴均未从0开始。

![同折跨方法集合重合](figures/fig05_overlap.png)

图5 同折跨方法Top50交集数量分布，由RQ2-FOLDS原记录重绘，纵轴为训练折数；100个同折配对不表示方法内稳定性。完整入选频率记录见附录A。

高方差方法的名单更稳定，却未在所有K下获得更好的分类成绩，说明稳定性与预测能力需要分别评价。系数排序还受到模型权重分配的影响，相关特征可能互相替代。特征频繁入选，只能说明它在当前抽样和算法下反复获得较高排序，不能证明其生物学因果作用。

<!-- evidence: RQ2-FOLDS; RQ2-SUB30; RQ2-FREQ -->

## 4.4 特征融合与分类互补性分析

为区分组合规则与预算效应，表5列出关键配对方案。

表5 固定预算及增量融合的开发集对照

| 方案 | 实际特征数均值 | Macro-F1均值 |
| --- | --- | --- |
| ANOVA20 | 20.00 | 0.99419 |
| Variance20 | 20.00 | 0.99633 |
| 等配额20 | 20.00 | 0.99661 |
| ANOVA50 | 50.00 | 0.99888 |
| Variance50 | 50.00 | 0.99855 |
| 等配额50 | 50.00 | 0.99790 |
| Top50并集 | 85.68 | 0.99954 |
| 并集同预算ANOVA | 85.68 | 0.99881 |
| 并集同预算Variance | 85.68 | 0.99881 |
| ANOVA50+方差30 | 80.00 | 0.99961 |
| ANOVA80 | 80.00 | 0.99882 |
| Variance80 | 80.00 | 0.99881 |

数据来源：RQ3-FUSION的fusion_cv_summary.csv；100相关验证折均值，并集预算随折变化。

固定K=20时，等配额融合的Macro-F1为0.99661，略高于ANOVA的0.99419和Variance的0.99633；K=50时，融合为0.99790，低于两条单方法管线。Top50并集平均使用85.68个特征，Macro-F1为0.99954。同预算ANOVA为0.99881，Variance也为0.99881。Top20并集的成绩则低于对应预算的两条单方法对照。这些差异表明，并集规则的收益依赖具体特征预算。

在ANOVA Top50中增加30个尚未入选的高方差特征后，80特征管线的Macro-F1为0.99961，高于ANOVA80的约0.99882和Variance80的约0.99881。相对ANOVA50，该方案在12800次重复OOF事件中纠正16次错误，并引入5次新错误，总错误由17次降至6次。固定预算混合会替换原Top-K中的部分特征，增量方案则保留ANOVA50再补充特征，两者受到的约束不同。当前结果表明部分配置存在分类互补，但尚不能确认其来自哪种相关结构。纠正和新增错误事件反复涉及相同样本，不能作为独立受试者检验。

![融合增量与同预算对照](figures/fig06_fusion.png)

图6 ANOVA50增量补充与同预算单方法，由RQ3-FUSION原CSV重绘；100相关验证折均值±SD，纵轴截断为0.994—1.002，灰区仅为SD包络超过1。

图6比较了增量补充与同预算单方法。各方案的差异较小，研究也比较了多种融合配置，却没有用独立外层实验验证所选规则。因此，论文仅报告当前数据中观察到的改善，不认定差异具有统计显著性，也不将某个配置称为最优融合。

<!-- evidence: RQ3-FUSION -->

## 4.5 集成学习与仲裁实验

硬投票实验比较不同分类器和选择器组合后的纠错效果，三个成员共用100折验证预测。硬投票Macro-F1为0.99769，低于A的0.99888。相对A，投票没有纠正原有错误，反而新增18次错误事件，总错误由17次增至35次。按照既定多数规则，B和C在A原有的错误上未形成足以改正类别的决策，却在新增的18次错误中覆盖了A原本正确的判断。成员错误相关性可能解释这种现象，但本研究没有单独检验其因果作用。

动态仲裁采用外层重复CV和内层5折。固定分歧规则的Macro-F1为0.99973，纠正了A的14次错误，同时引入1次新错误，剩余4次错误事件。该规则是在分析已有开发分歧模式后设计的，结果只能作为探索性发现。内层OOF学习与保守回退两种策略的触发次数均为0，分数与A相同，没有观察到增益。学习规则要求外层训练集的内部OOF中，同一模式至少包含10名不同患者，候选相对A的净纠错人数至少为2，净纠错人数按纠正人数减去新增错误人数计算。已保存的100个外折×4种分歧模式共有400条记录，各分歧模式均不足10人，最多只有2人；一致模式虽然包含509—512人，却没有净增益，因此策略均回退A。学习策略未触发，是指策略没有切换到非A决策，并不表示没有分歧；固定规则则将分歧本身记为触发，两者触发率不能直接比较。这些结果不能证明降低门槛或更换仲裁方式就会有效，仲裁也未在评价后加入六模型。

<!-- evidence: RQ3-VOTE; RQ3-ARB -->

## 4.6 最终保留集性能

本节引用已完成一次性评价，六方案定义及主要报告地位保持冻结。表6列出161例的三项指标，图7展示原有区间，图8给出主要模型混淆矩阵。

表6 六冻结模型回顾性保留集性能

| 模型 | 特征数 | 错误数 | Accuracy | Macro-F1 | Balanced Accuracy |
| --- | --- | --- | --- | --- | --- |
| M0 | 20531 | 0 | 1.00000 | 1.00000 | 1.00000 |
| M1 | 50 | 2 | 0.98758 | 0.98475 | 0.98036 |
| M2 | 20 | 2 | 0.98758 | 0.98952 | 0.98952 |
| M3 | 300 | 0 | 1.00000 | 1.00000 | 1.00000 |
| M4 | 80 | 1 | 0.99379 | 0.99471 | 0.99286 |
| M5 | 85 | 2 | 0.98758 | 0.98475 | 0.98036 |

数据来源：FINAL01的final_test_summary.csv；指标0–1，n=161；M5特征数为三成员去重后的并集大小。

![六模型保留集性能](figures/fig07_holdout.png)

图7 六模型Macro-F1及已存95%分层Bootstrap区间，由FINAL01汇总重绘；n=161、原重采样2000次。横轴截断为0.95—1.003，无重复数值表；M1为主要模型，满分不能解释为总体确定性能。

M1正确预测159例，Accuracy为0.98758，Macro-F1为0.98475，Balanced Accuracy为0.98036。已保存汇总中的Accuracy 95% Wilson区间为[0.95584,0.99659]，Macro-F1的2000次分层Bootstrap区间为[0.95849,1.00000]。两次错误分别是COAD→LUAD和LUAD→BRCA，其他三类的召回率均为1，逐类指标见表7。M4纠正了前一错误，没有引入新错误。M5与M1结果相同，在保留集上没有增益。

表7 主要模型M1的逐类指标

| 类别 | 样本数 | Precision | Recall | F1 |
| --- | --- | --- | --- | --- |
| BRCA | 60 | 0.98361 | 1.00000 | 0.99174 |
| KIRC | 30 | 1.00000 | 1.00000 | 1.00000 |
| COAD | 16 | 1.00000 | 0.93750 | 0.96774 |
| LUAD | 28 | 0.96429 | 0.96429 | 0.96429 |
| PRAD | 27 | 1.00000 | 1.00000 | 1.00000 |

数据来源：FINAL01的final_test_per_class_metrics.csv；n=161，仅读取保存的逐类汇总。

![主要模型混淆矩阵](figures/fig08_confusion.png)

图8 M1五癌种混淆矩阵，由FINAL01保存格数重绘；行是真实类别、列为预测类别，单元格为样本数，n=161。未从逐样本预测重算指标。

M0和M3在161例中均无错误，但Wilson区间下界仍为0.97670。两者的Bootstrap区间为[1,1]，因为重采样无法从已有零错误样本中产生新错误，不能据此认定总体性能确定为1。M2只用20个特征，错误数同为2，宏指标却较高。两者的错误分布不同，逐类Precision、Recall与F1随之改变；宏平均对各类等权，不能据此在评价后替换M1。M3的零错误也不能证明300个特征普遍优于50个特征。M4仅纠正1例，尚不足以确认稳定收益，原始区间见附录A表9。这些比较都来自同来源回顾性数据，错误数有限，不能证明模型普遍优劣，M1仍是主要报告模型。

<!-- evidence: FINAL01 -->

## 4.7 主要研究发现

RQ1表明，少量特征在当前数据中仍可保持接近全特征的分类性能，但方法排序随K变化。RQ2显示，Variance、ANOVA和系数法的选择稳定性不同，稳定性不能替代分类性能评价。RQ3中，部分增量融合减少了错误，固定预算融合未持续占优，硬投票没有收益，内层学习仲裁也未触发。研究需分别评价压缩程度、预测表现和选择稳定性，不能认定融合必然提高成绩，或稳定特征更有生物学意义。


# 第五章 GeneScope平台设计与实现

## 5.1 系统总体架构

GeneScope使用React、TypeScript、Arco Design组件库和ECharts构建界面，FastAPI提供API，受监督Python子进程执行计算任务。系统将数据版本、配置、结果和可信模型工件关联起来。原研究历史结果由只读接口提供，平台扩展任务独立存储，避免把界面演示与正式评价混在一起。实现依据为P01，职责关系见图9。

![GeneScope系统架构](figures/fig09_architecture.png)

图9 基于P01、P04、P05实际源码的系统职责关系，不代表新增模型实验。

## 5.2 数据集管理

数据集注册表记录来源、标签映射和处理协议。导入程序核对官方Series、平台、样本及标签，再保存数据版本和摘要；PANCAN额外核对固定640例开发范围。三个GEO芯片队列已有导入与内部CV记录，其中GSE44076按患者分组。各队列的任务不同，结果分别报告，不与PANCAN合并，也不构成PANCAN的外部验证。相关实现见P02和P03。

网页导入面向受支持的官方Series Matrix文本或压缩文件，不能将任意CSV、CEL或SOFT文件视为等价输入。成功导入后展示样本数、特征数、类别分布和数据版本；缺少官方标签或必要患者分组时拒绝训练，失败导入保留先前可用版本。预测用单样本CSV与训练数据导入属于不同入口。

## 5.3 机器学习实验室

平台提供LinearSVC、Logistic Regression、Random Forest和RBF SVM，支持全特征及三类选择器。管线在每个训练折内完成特征选择、标准化和分类，RF管线不做标准化。CV结束后，系统另在允许使用的开发数据上拟合并注册模型。平台中的可配置选项不改变正式研究的冻结模型，新增系数选择接口也不能代替原研究缺少的系数Top-K分类实验，相关实现见P04。

实验配置记录所选数据集、选择方法、K、折数、重复次数、随机种子及模型参数。全特征、ANOVA和高方差方案共用同一任务入口，参数不合法或数据未就绪时返回错误。界面保留可配置能力，论文中的固定研究方案仍以第三章及附录A为准。

## 5.4 实时实验监控

系统持续保存任务状态、折指标、日志和资源记录，并用SSE发送带版本的状态快照。连接中断后，界面改用轮询，并尝试重连。进度表示已完成的折数，不表示优化器收敛程度；取消任务的中间结果不计入已完成实验成绩。历史任务与连接恢复记录说明特定场景曾运行成功，相关证据见P05，但现有资料不包含长时并发压测。

## 5.5 实验可视化与模型比较

用户可以查看历史指标、混淆矩阵、特征频率和热图，回查实验配置及分类错误，并导出CSV/JSON。界面分别标注折均值和合并OOF指标，不为缺少的记录填入数字。热图、全开发拟合排名和截图用于探索或功能展示，不能作为独立验证，相关实现见P06。

没有可用记录时，页面提示先导入数据或完成实验；请求失败时显示错误和重试入口。读者应依据数据集、配置及任务标识比较结果，不能把不同标签任务的分数排列为统一优胜榜。

## 5.6 单样本预测

冻结M1在预测前核对可信工件和运行库，要求输入完整的20531个唯一命名表达列。系统允许按名称重排列序，拒绝缺列、多列、重复列、非数值及非有限值。动态注册模型还要核对来源任务与数据版本。这些校验能减少错列和工件替换风险，却不能识别所有尺度、批次或分布变化。输出标签也不代表校准概率或临床风险，相关实现见P07。

预测前应按所选模型下载或核对完整输入列名，并采用同一处理尺度。合成格式示例只用于检验上传和接口流程；真实数据中的已知样本预测也不能替代独立性能评价。

## 5.7 平台功能与验证

表8区分实现、测试和历史实际执行；H1表示原始stdout或带时间任务工件，H2表示保存验收JSON及脚本/截图，N/U表示未执行或未实现。本节仅汇总既有记录；本轮工程演示与重新执行的验收在5.8节单独记录。完整历史来源、字段及日期见附录B。

表8 平台功能与科研工作的对应及验证范围

| 功能及科研作用 | 实现 | 测试/实际运行证据 | 尚未覆盖 |
| --- | --- | --- | --- |
| 导入与版本追踪（P02–P03） | 有 | GEO标签、分折和任务工件H1 | 全部矩阵独立复验 |
| 折内实验与结果注册（P04） | 有 | 三GEO及本地包CV工件H1 | 新参数组合普遍有效性 |
| SSE/轮询与取消（P05） | 有 | 任务事件H1、断线验收H2 | 长时并发压力 |
| 比较、热图与导出（P06） | 有 | 页面验收H2、源结果可回查 | 独立模型性能证明 |
| M1校验及单例接口（P07–P08） | 有 | 部署stdout与一致性H1 | 外部队列及临床效用 |
| 多用户账号后台（P10） | 无 | U | 尚未实现 |

10月18日主工作区日志记录27项测试全部通过；便携副本执行27项，其中26项通过，1项因缺少本机真实开发记录而跳过。该次pytest因未安装pytest而无法启动，用例没有执行，既不能记为通过，也不能记为业务用例失败。11月的实际任务可由state/events/results记录佐证，界面验收仍以各报告覆盖的范围为限。历史交付文档记载npm test 26/26，但尚未找到该次原始stdout。基因猎手使用合成教学数据，不作为研究结果。

![任务监控功能局部](figures/fig10a_monitor.png)

图10（a）本轮真实任务完成态：GSE45827、ANOVA Top20与LinearSVC，3/3折已完成。界面读取保存的任务工件，进度不是预设动画。

![单样本上传交互局部](figures/fig10b_upload.png)

图10（b）本轮同数据集实测样本的真实注册模型预测结果。完整输入29873列，管线选择20列，返回Basal/TN；样本参与过开发训练，因此本图仅证明推理流程，不能作为独立性能证据。


## 5.8 完整应用演示与本轮验收

应用演示围绕导入数据、配置实验、执行训练或推理、查看结果和导出文件建立连续链路。验收对象为工作流程能否实际执行、结果能否回查及导出内容能否对应原任务；演示任务独立于第四章的正式研究结果，不用于重新选择冻结模型。

2026年11月16日，本研究在独立本机目录中完成浏览器演示，使用现有前后端与真实计算进程。用户上传官方GSE45827 Series Matrix后，适配器纳入130例、29873个探针表达特征和4类乳腺癌亚型。该任务与五癌种PANCAN分类不同。原文件SHA-256为741184cd3b3354ed3ea45fc6a428ed36401cadc20505e5cc5fb381d8aed0ad35，处理版本为214fa88857063900，数据质量页可回查来源和处理信息。

演示实验使用LinearSVC、ANOVA Top20、3折分层CV、1轮、seed=42和C=1，选择器与标准化器只在当前训练折拟合。源数据的技术重复已取均值，来源批次校正和表达过滤已在整队列执行，因此这里只作探索性内部CV，不能视为从原始测量开始的全流程折内验证。任务d933d6e4208d4850966ceb41be2eaf37实际完成3/3折，Macro-F1折均值为0.95168±0.04595，Accuracy为0.95419，Balanced Accuracy为0.95238。误差项表示三个相关折分数的样本标准差。图10的a部分显示完成状态，另有混淆矩阵、特征稳定性和表达热图页面截图。该软件演示结果单独存档，不并入第四章，也不作为冻结M1的外部验证。

演示将同数据集实测样本GSM1116084整理为单行CSV，交给本次完成任务注册的模型，模型实际返回Basal/TN，结果见图10的b部分。该样本来自最终拟合使用的同一开发数据，不能用于推断独立预测精度。导出的experiment.json同时保存任务配置与结果，experiment.csv保存3条折记录，prediction.json与接口响应一致。输入特征清单错误时，后端拒绝预测。原冻结M1还使用明确标注的合成格式示例完成推理，这一检查只证明加载及接口调用成功。

该次浏览器验收10项通过，没有页面脚本错误，390像素视口也没有横向溢出。任务、模型及导出文件保存在final_delivery/20261116独立目录，截图保存在docs/screenshots/final-20261116，原科研结果未被覆盖。软件测试结果和限制以同目录运行报告为准，附录B继续保留各历史测试当时的状态。


# 第六章 讨论

## 6.1 高维特征压缩与分类能力

RQ1结果表明，当前五癌种任务可以减少大量输入维度，较小特征集合已经包含较强判别信息。部分20或50特征方案比全特征基线略低，但减少了分类器的输入规模。这里的压缩只针对输入特征数，不能推断总体计算成本按比例下降。特征评分仍需读取原始表达空间，部分实验还复用了折内评分，已有fit_seconds不足以证明端到端算法加速。部署接口也仍然要求完整列输入。

全特征线性基线接近满分，说明当前数据和划分中的类别信号较强，不能据此认为复杂模型更好。组织表达差异、特征间的相关信息和一致的数据来源都可能使分类更容易，但本研究未分别检验。少量特征仍可维持高分，可能源于特征信息重叠或五类任务较易区分。低维名单便于检查入选频率与错误变化，但项目缺少可靠的基因身份映射，尚不能改善生物机制解释。

## 6.2 特征筛选稳定性与性能的关系

分类性能评价预测是否准确，稳定性评价训练数据变化后入选名单是否一致，两者目标不同[10-12]。高方差排序不使用标签，ANOVA估计类别条件差异，其结果可能随各类样本变化，但本研究尚未单独检验这一原因。标准化、正则化和特征相关性都会影响系数排序，名单改变可能来自相关特征的替代[4-5]。同一预算内，相关特征可承担相近的判别作用，名单重合低不等于信息独立。本项目尚未用相关网络或条件贡献实验验证此解释。分类性能相近而名单不同时，研究者不宜将一次筛选结果视为唯一解释。Jaccard受K和候选空间影响，Kuncheva校正了随机重合，却不能消除训练样本共享和数据来源偏差[10-12]。

当分类分数接近上限时，稳定性可以补充方案比较。较小的数据扰动若明显改变名单，后续注释和验证的对象也会改变。研究因此需要同时报告分类性能、集合重合与入选频率，不能让稳定性替代预测评价，也不能将高频入选直接视为生物学真实性证明。

## 6.3 特征融合效果及可能原因

名单重合较低值得进一步比较融合效果，但不保证互补。固定预算融合可能替换某种方法排名较高的特征，并集增加预算也可能引入冗余。增量融合既纠正错误，也产生新错误，说明决策边界改变，却未改善所有样本。硬投票的开发成绩下降，内层仲裁未触发，说明复杂组合未必优于单条管线。固定分歧规则是在分析已有错误后设计的，同一批开发错误不能兼用于发现规则与证明规则已获无偏验证。

基线成绩较高时，组合方法能够纠正的错误已经很少，少量新增错误就可能抵消收益。均值的微小差异也容易受到个别样本影响。论文保留没有收益的组合及错误变化记录，用于说明融合在什么配置下改善或损害预测，而不是仅展示最高分。经过选择的方案仍需新数据验证。

## 6.4 生物学解释及局限

本研究识别的是数据集内用于统计判别的特征，主要局限及处理见附录C表10。分类性能高不能证明发现了致病基因，统计差异和模型系数也不能说明分子机制。五种标签对应不同组织来源[2-3]，组织表达程序可能使分类更容易。当前设计缺少同一组织的肿瘤与正常对照，无法区分组织效应和癌症机制，也未量化各自贡献。gene_*可能存在外部注释，但项目尚未核验映射来源和列顺序，不能据此开展可靠的富集分析或将编号解释为真实标志物。

数据集没有健康对照，无法评价患癌筛查、良恶性鉴别或早期诊断。保留样本与开发样本同源，早期全数据探索也接触过保留样本。后续Pipeline和标签隔离便于审查流程，却不能消除历史接触，恢复完全独立的验证条件[6]。研究缺少外部独立队列结果。有限样本中的高分及其区间，无法覆盖批次、平台和人群迁移风险。重复CV只描述划分变化，不增加独立样本量。

## 6.5 后续研究方向

后续研究需核验基因注释与表达尺度，再开展功能富集，并用预先锁定方案的独立外部队列检查批次、平台和人群迁移。GEO多任务应分别设置标签、患者分组及评价方案，不与PANCAN分数合并。融合和仲裁规则需要新的嵌套或外部验证，评价时应报告失败结果与新增错误。上述注释、跨队列及机制分析尚未完成。


# 结论

本研究沿用固定开发划分、折内特征选择及已完成的保留评价，比较RNA-Seq表达特征的压缩、稳定性和互补性。在当前五癌种数据中，少量特征仍可维持较高分类性能，但方法的相对表现随K改变，不能确定普遍优胜的选择器。原主要报告模型ANOVA Top50+LinearSVC使用50个特征，保留集Macro-F1为0.98475，Balanced Accuracy为0.98036，仍有两例错误。

训练数据扰动后，Variance名单总体比ANOVA稳定，系数法Top50的稳定性较低。这些差异不能直接解释为生物学重要性。部分增量融合改善了当前预测，固定预算融合的结果却不一致，硬投票没有收益，内层学习仲裁也未触发。不同特征集合能否产生组合优势，仍需结合实际错误变化判断。

GeneScope将数据管理、实验配置、监控、比较和冻结推理与实际工件关联，用户可以回查课程实验的配置和结果。研究结论仅适用于当前数据与协议。匿名特征、同来源回顾性评价、早期全数据探索及外部验证缺失，限制了生物机制和临床应用解释，后续工作应着重核验注释并开展独立验证。

<!-- evidence: RQ1-K; RQ2-SUB30; RQ3-FUSION; RQ3-VOTE; RQ3-ARB; FINAL01 -->


# 参考文献

[1] WANG Z, GERSTEIN M, SNYDER M. RNA-Seq: a revolutionary tool for transcriptomics[J]. Nature Reviews Genetics, 2009, 10(1): 57-63. DOI: [10.1038/nrg2484](https://doi.org/10.1038/nrg2484).

[2] CANCER GENOME ATLAS RESEARCH NETWORK, WEINSTEIN J N, COLLISSON E A, et al. The Cancer Genome Atlas Pan-Cancer analysis project[J]. Nature Genetics, 2013, 45(10): 1113-1120. DOI: [10.1038/ng.2764](https://doi.org/10.1038/ng.2764).

[3] FIORINI S. gene expression cancer RNA-Seq[DS/OL]. UCI Machine Learning Repository, 2016[2026-11-07]. DOI: [10.24432/C5R88H](https://doi.org/10.24432/C5R88H).

[4] GUYON I, ELISSEEFF A. An introduction to variable and feature selection[J/OL]. Journal of Machine Learning Research, 2003, 3: 1157-1182[2026-11-07]. [期刊官方页面](https://www.jmlr.org/papers/v3/guyon03a.html).

[5] SAEYS Y, INZA I, LARRAÑAGA P. A review of feature selection techniques in bioinformatics[J]. Bioinformatics, 2007, 23(19): 2507-2517. DOI: [10.1093/bioinformatics/btm344](https://doi.org/10.1093/bioinformatics/btm344).

[6] AMBROISE C, MCLACHLAN G J. Selection bias in gene extraction on the basis of microarray gene-expression data[J]. Proceedings of the National Academy of Sciences of the United States of America, 2002, 99(10): 6562-6566. DOI: [10.1073/pnas.102102699](https://doi.org/10.1073/pnas.102102699).

[7] CORTES C, VAPNIK V. Support-vector networks[J]. Machine Learning, 1995, 20(3): 273-297. DOI: [10.1007/BF00994018](https://doi.org/10.1007/BF00994018).

[8] FAN R E, CHANG K W, HSIEH C J, et al. LIBLINEAR: a library for large linear classification[J/OL]. Journal of Machine Learning Research, 2008, 9(61): 1871-1874[2026-11-07]. [期刊官方页面](https://www.jmlr.org/papers/v9/fan08a.html).

[9] ZARARSIZ G, GOKSULUK D, KORKMAZ S, et al. A comprehensive simulation study on classification of RNA-Seq data[J]. PLOS ONE, 2017, 12(8): e0182507. DOI: [10.1371/journal.pone.0182507](https://doi.org/10.1371/journal.pone.0182507).

[10] KALOUSIS A, PRADOS J, HILARIO M. Stability of feature selection algorithms: a study on high-dimensional spaces[J]. Knowledge and Information Systems, 2007, 12(1): 95-116. DOI: [10.1007/s10115-006-0040-8](https://doi.org/10.1007/s10115-006-0040-8).

[11] NOGUEIRA S, SECHIDIS K, BROWN G. On the stability of feature selection algorithms[J/OL]. Journal of Machine Learning Research, 2018, 18(174): 1-54[2026-11-07]. [期刊官方页面](https://www.jmlr.org/papers/v18/17-514.html).

[12] KUNCHEVA L I. A stability index for feature selection[C/OL]//Proceedings of the IASTED International Conference on Artificial Intelligence and Applications (AIA 2007). [S.l.]: ACTA Press, 2007: 390-395[2026-11-07]. [出版社官方页面](https://actapress.com/PaperInfo.aspx?PaperID=29484&reason=500).

[13] PEDREGOSA F, VAROQUAUX G, GRAMFORT A, et al. Scikit-learn: machine learning in Python[J/OL]. Journal of Machine Learning Research, 2011, 12(85): 2825-2830[2026-11-07]. [期刊官方页面](https://www.jmlr.org/papers/v12/pedregosa11a.html).

[14] SCIKIT-LEARN DEVELOPERS. f_classif[EB/OL]. [2026-11-07]. [官方API文档](https://scikit-learn.org/stable/modules/generated/sklearn.feature_selection.f_classif.html).


# 附录A 实验配置与证据索引

日期按实验目录/JSON记录解释，文件修改时间不作独立时间戳。状态V表示本轮已核查文件及汇总一致性，H表示历史自报流程且存在所述边界。所有路径相对项目根目录。数据矩阵未重新打开，保留集未重新评分。

固定划分：data/split_manifest.json；原数据指纹94704142ca3038b48fb0f6bb94ea341d60ad9abd3a5c08a986d86a46d039687d；开发数值/标签摘要23413d45a8bad213a2190d0bde01d5030ebcc8370c34397f88277c4b4fc69da5。固定名单640/161互斥，名单文件SHA256为602b05c207c8470f9d313d15781907b3bf10909a4017bc97a757bbcfc692b75f。以上摘要的计算对象不同，不能互相替换。

## DATA01 数据质量与固定分层划分

数据范围及配置：801质检；640开发/161回顾保留；seed42。记录日期：2026-10-15；状态：V（已保存结果复核）。
配置/源码：data_loader.py;config.py。结果文件：results/stage1_baseline/20261015_114512_645762/data_quality.json；results/stage1_baseline/20261015_114512_645762/class_distribution.csv；data/split_manifest.json。

## RQ1-B5 全特征五折基线

数据范围及配置：640开发；5折；512/128。记录日期：2026-10-15；状态：V（已保存结果复核）。
配置/源码：baseline.py;cross_validation.py。结果文件：results/stage1_baseline/20261015_114512_645762/cv_summary.csv；results/stage1_baseline/20261015_114512_645762/verification.json。

## RQ1-B100 全特征重复交叉验证

数据范围及配置：640开发；5×20；100相关折。记录日期：2026-10-15；状态：V（已保存结果复核）。
配置/源码：repeated_cv.py;cross_validation.py。结果文件：results/stage1_repeated_cv/20261015_120837_239269/repeated_cv_summary.json；results/stage1_repeated_cv/20261015_120837_239269/cv_summary.csv。

## RQ1-T50 Top50配对比较

数据范围及配置：640开发；相同5×20索引。记录日期：2026-10-15；状态：V（已保存结果复核）。
配置/源码：top50_comparison.py;variance_topk.py;feature_selection.py。结果文件：results/top50_comparison/20261015_145451_662548/top50_comparison_summary.csv；results/top50_comparison/20261015_145451_662548/baseline_identity_audit.json。

## RQ1-K TopK完整消融

数据范围及配置：K20/50/100/300/500/1000；5×20；SVM与LR。记录日期：2026-10-16；状态：V（已保存结果复核）。
配置/源码：full_feature_ablation.py;ablation_engine.py。结果文件：results/full_feature_ablation/20261016_105215_975371/classification/cv_summary.csv；results/full_feature_ablation/20261016_105215_975371/analysis/verification.json；results/full_feature_ablation/20261016_105215_975371/logs/frozen_experiment.json。

## RQ2-FOLDS 同折跨方法与不同折方法内重合

数据范围及配置：100训练折；同折跨方法100对；方法内4950对。记录日期：2026-10-15；状态：V（已保存结果复核）。
配置/源码：analyze_top50_stability.py。结果文件：results/jaccard_analysis/20261015_194011_940340/jaccard_stability_summary.csv；results/jaccard_analysis/20261015_194011_940340/feature_frequency_method_summary.csv。

## RQ2-SUB30 30次共享分层子采样

数据范围及配置：640中每次512；30集合；435相关对；三选择器六K。记录日期：2026-10-16；状态：V（已保存结果复核）。
配置/源码：ablation_stability.py;stability.py。结果文件：results/full_feature_ablation/20261016_105215_975371/stability/stability_summary.csv；results/full_feature_ablation/20261016_105215_975371/stability/protocol.json；results/full_feature_ablation/20261016_105215_975371/stability/subsample_fit_audit.csv。

## RQ2-FREQ 特征频率

数据范围及配置：同30次子采样；非生物学注释。记录日期：2026-10-16；状态：V（已保存结果复核）。
配置/源码：ablation_stability.py。结果文件：results/full_feature_ablation/20261016_105215_975371/analysis/frequent_genes_top20_by_method_k.csv；results/full_feature_ablation/20261016_105215_975371/stability/stability_summary.csv。

## RQ3-FUSION 融合及相同预算对照

数据范围及配置：相同5×20；固定配额/交并集/50+10/20/30；相同预算。记录日期：2026-10-16；状态：V（已保存结果复核）。
配置/源码：feature_fusion.py;fusion_selection.py;fusion_analysis.py。结果文件：results/feature_fusion/20261016_191135_065372/fusion_cv_summary.csv；results/feature_fusion/20261016_191135_065372/fusion_paired_summary.csv；results/feature_fusion/20261016_191135_065372/fusion_feature_overlap_summary.csv；results/feature_fusion/20261016_191135_065372/fusion_sample_transition_summary.csv。

## RQ3-VOTE 等权硬投票

数据范围及配置：ANOVA50SVM/Variance50SVM/ANOVA50LR；5×20；三异选A。记录日期：2026-10-17；状态：V（已保存结果复核）。
配置/源码：hard_voting.py。结果文件：results/hard_voting_ensemble/20261017_190947_872469/ensemble_results_table.csv；results/hard_voting_ensemble/20261017_190947_872469/ensemble_correction_summary.csv；results/hard_voting_ensemble/20261017_190947_872469/verification.json。

## RQ3-ARB 动态仲裁

数据范围及配置：外层5×20；内层5折仅用外层训练；固定/保守/自适应规则。记录日期：2026-10-17；状态：V（已保存结果复核）。
配置/源码：dynamic_arbitration.py。结果文件：results/dynamic_arbitration/20261017_193651_363015/evaluation/arbitration_results_table.csv；results/dynamic_arbitration/20261017_193651_363015/verification.json；results/dynamic_arbitration/20261017_193651_363015/candidate_model_config.json。

## FINAL01 六冻结模型最终保留集

数据范围及配置：640完整开发fit；161一次性回顾保留；M1主要。记录日期：2026-10-17本机冻结记录；状态：V（已保存结果复核）；冻结先后另受H边界限制。
配置/源码：final_holdout.py;finalize_holdout.py。结果文件：results/final_holdout_evaluation/final_configuration.json；results/final_holdout_evaluation/final_evaluation_audit.json；results/final_holdout_evaluation/final_test_summary.csv；results/final_holdout_evaluation/final_confusion_matrices.csv；results/final_holdout_evaluation/final_test_per_class_metrics.csv；results/final_holdout_evaluation/final_M4_M5_error_changes_vs_M1.csv；results/final_holdout_evaluation/final_model_fit_audit.csv。

## A.1 冻结配置与软件版本

FINAL01配置：results/final_holdout_evaluation/final_configuration.json；审计：final_evaluation_audit.json（同目录）。Python3.14.0、NumPy2.4.2、pandas3.0.0、SciPy1.17.1、scikit-learn1.8.0均为历史配置记录，本次没有重新安装或拟合。九个冻结源码摘要中八个与现文件一致，variance_topk.py增加一条注释；归档快照与原摘要一致且AST相同，不涉及数值变更。

本轮492项只读检查通过，27份既有汇总输入摘要未变；机器清单见audit/results_recheck.json。该检查不是训练复现、原始矩阵验证或逐例预测复算。

## A.2 六模型原有不确定性区间

表9 六模型原有不确定性区间（历史保存结果）

| 模型 | Accuracy 95% Wilson | Macro-F1 95%分层Bootstrap |
| --- | --- | --- |
| M0 | [0.97670, 1.00000] | [1.00000, 1.00000] |
| M1 | [0.95584, 0.99659] | [0.95849, 1.00000] |
| M2 | [0.95584, 0.99659] | [0.97355, 1.00000] |
| M3 | [0.97670, 1.00000] | [1.00000, 1.00000] |
| M4 | [0.96566, 0.99890] | [0.98380, 1.00000] |
| M5 | [0.95584, 0.99659] | [0.95849, 1.00000] |

全部区间直接来自final_test_summary.csv；2000次Bootstrap与seed42为原配置，未重新计算。零错模型退化区间不覆盖未知外部错误或数据迁移。


# 附录B GeneScope平台功能与验证记录

本附录为2026年11月7日对既有证据的只读复核。所有路径相对于项目根目录。H1表示原始日志或带时间的任务、事件及结果工件支持的历史执行；H2表示保存的机器可读验收报告及相符脚本/截图；C表示仅确认源码实现；D表示仅文档记载；N表示未执行或未取得验证证据；U表示未实现。H1/H2均不表示本次重跑，也不构成模型临床或外部泛化评价。时间为北京时间；保存仅指文件记录时间。

## 表B-1 已有运行或验收记录

| 功能ID | 数据范围与配置 | 已有结果与状态 | 结果路径和具体定位 | 记录时间 |
|---|---|---|---|---|
| B01 开发工作区部署单元测试 | 冻结M1；合成格式输入及本机真实开发记录；输入/工件/版本/CLI检查 | 27项通过，0跳过，exit_code=0（H1） | `deployment/reports/unittest_run.log`：27条`ok`、`Ran 27 tests`、`OK` | 2026-10-18 14:09:55保存 |
| B02 便携副本部署单元测试 | 解压发布副本；无本机真实开发样本 | 26项通过、1项跳过，exit_code=0（H1） | `deployment/reports/clean_extraction_unittest.log`：`OK (skipped=1)`；`release_validation.json.extracted_copy_unittest.tests=27/skipped=1` | 2026-10-18 14:12:13保存 |
| B03 部署便携与推理一致性 | 独立发布包；仅合成输入；Python3.14.0及记录锁定环境 | API/Pipeline/CLI标签一致；不作为性能证据（H1） | `deployment/reports/portable_validation.json`：`status`、`pipeline_api_cli_predictions_match`、`prediction_is_performance_evidence=false` | 内嵌时间2026-10-18 14:09:15 |
| B04 旧实验室任务与导出 | PANCAN固定640例；LinearSVC+ANOVA50、5折 | 保存任务完成与独立导出复算声明；未评价保留集（H1/H2） | `reports/lab_validation.json.standard_task.status="completed"/completed_folds=5`；`export_independently_recomputed=true`；`test_set_evaluated=false` | 任务创建2026-10-26 20:27:28；报告20:28:01保存 |
| B05 PANCAN开发数据接入 | 固定开发640×20,531；保留161例隔离 | metadata为ready；既有导入记录声明未解析保留值（H1） | `datasets/pancan/metadata.json`：`samples/features/status`、`provenance.reserved_samples_excluded=161/reserved_values_parsed=false` | `imported_at`：2026-11-03 23:50:31 |
| B06 GEO扩展导入与执行 | GSE4290 176×54,613；GSE44076 246×49,386；GSE45827 130×29,873；均ANOVA50、3折、seed42、四模型 | 三任务均完成12/12折；标签清单、分折、汇总只读复核相符（H1） | `experiment_runs/fe174ad0668e43a8b169ef0ce956f93b/`、`e41b085ddffb4309abf387c03d32450e/`、`d53bf89afd744cebb38bf556ef8286cf/`的`state.json.status/finished_at`、`folds.json`、`results.json.configuration` | 2026-11-03分别16:30:33、16:30:51、16:31:04完成 |
| B07 患者组隔离 | GSE44076；148患者组；上述3折任务 | 各折患者组交集0；每例恰好一次验证（H1工件，2026-11-07只读核查） | `datasets/gse44076/3e91c92c4a1e9493/samples.json.groups`；B06相应`split_indices.json` | 原执行2026-11-03；核查2026-11-07 |
| B08 浏览器提交、SSE及刷新恢复 | GSE45827；LinearSVC+Variance20、3折、seed42 | 任务完成3/3折；页面报告SSE与刷新恢复为true（H1/H2） | `reports/genescope2_browser_acceptance.json.browser_created_task_id/sse_chart_and_refresh_recovery`；`experiment_runs/3ef1621ffa0f4878802894131e693287/state.json`及`events.jsonl` | 任务2026-11-03 16:32:49—16:32:52；报告16:33:00保存 |
| B09 多数据集比较、特征及热图页 | 四就绪数据集；已有任务结果 | 对应页面断言为true；未见页面脚本错误（H2） | `reports/genescope2_browser_acceptance.json.dataset_details_and_heatmap/comparison_chart/feature_results/page_errors`；`backend/tests/platform2_browser.py` | 2026-11-03 16:33:00保存 |
| B10 单例推理接口 | GSE45827；GSM1116084；注册LinearSVC；完整29,873列 | 保存Basal/TN标签；`probability_output=false`；仅接口验收（H2） | `reports/genescope2_browser_acceptance.json.csv_prediction`，含dataset/model/sample/feature数量 | 2026-11-03 16:33:00保存；无单独绝对推理时间 |
| B11 上传导入恢复 | GSE4290官方文件；176例 | 导入任务completed（H1）；恢复报告同ID（H2） | `experiment_runs/6b34f05b9f8b413c953fa881b66b2b14/state.json`；`reports/genescope2_final_check.json.official_multipart_import_recovery` | 2026-11-03 16:48:07—16:48:08 |
| B12 本地成品包闭环 | 隔离包2.0.1；初始空缓存；GSE45827+LinearSVC+ANOVA20、3折、seed42 | 3/3折完成并注册模型（H1）；同端口、合成输入和实测单例流程见验收JSON（H2） | `local_dist/acceptance-v2.0.1/experiment_runs/8f3a77ea8d834c5db452d35d683650ba/state.json/results.json/events.jsonl`；`reports/local-client-acceptance.json.checks/integrity/experiment_task_id` | 任务2026-11-04 13:12:47—13:12:50；报告13:12:56保存 |
| B13 连接回退与取消 | 真实历史任务；SSE异常与取消场景 | 记录两次连接异常、GET回退、自动恢复、路由清理及取消（H2；相应任务工件存在） | `reports/frontend-refresh/resilience-acceptance.json.checks/transport_test_task`；`reports/visual-repair/interaction-acceptance.json.live_motion_task/frames` | 2026-11-03至11-04历史记录；交互报告11-04 09:44:44保存 |
| B14 最新仪表盘响应式和空态 | 1920/1440/1024/390屏宽；四数据集；API失败场景 | 尺寸记录无整页/顶栏溢出；page_errors及console_errors空（H2） | `reports/research-dashboard/browser-acceptance.json.layouts/checks/datasets/page_errors/console_errors` | 2026-11-05 00:15:48保存；无内嵌绝对执行时间 |

B06—B07的GEO为芯片表达扩展，未合并进本论文PANCAN正式研究统计，也不是PANCAN外部队列验证。B10及B12单例为已知数据集输入流程，不支持准确率或临床用途结论。

## 表B-2 源码存在、未独立验证或尚未实现的项目

| 功能ID | 数据范围与配置 | 状态及解释边界 | 来源定位 | 时间 |
|---|---|---|---|---|
| B15 API上传约束 | 冻结M1单例CSV，5 MiB；20,531表达列及可选sample_id | 输入检查实现（C），多数输入异常见B01/B02；HTTP全参数组合未由本次重新测试 | `backend/app/main.py::predict`；`backend/app/services/predictor.py::parse_uploaded_csv`；`deployment/input_validator.py::validate_single_sample` | 源码于2026-11-07复核 |
| B16 模型来源与数据集绑定 | 冻结M1或完成任务注册模型 | 工件摘要、版本、特征清单及数据集检查实现（C）；不能检测所有表达尺度/批次漂移 | `deployment/model_loader.py::load_deployment_model`；`backend/app/platform2/models.py::Models.get/predict` | 源码于2026-11-07复核 |
| B17 pytest部署验收 | 2026-10-18新环境 | 解释器未找到pytest，测试未执行（N） | `deployment/reports/pytest_attempt.log`：`No module named pytest/exit_code=1`；`release_validation.json.pytest.status="not_executed"` | 2026-10-18 14:10:03保存 |
| B18 最新前端单元测试与构建 | 仪表盘交付版本 | 文档记载npm 26/26与build通过；未找到该次完整stdout（D） | `docs/RESEARCH_DASHBOARD_DELIVERY.md`“构建与测试结果” | 2026-11-05交付说明；2026-11-07复核 |
| B19 多用户账号后台 | 本地单用户工作台 | 明确未实现（U） | `docs/RESEARCH_DASHBOARD_DELIVERY.md`“仍待完善项与边界” | 2026-11-05说明 |
| B20 服务端可信竞技与临床/外部验证 | 合成教学关卡；真实模型另有研究范围 | 服务端可信榜未实现（U）；临床/跨批次/独立外部验证未由平台验收建立（N） | `docs/GENE_HUNTER_DELIVERY.md`“后续扩展”；`frontend/src/mock/geneHunterLevels.ts`合成来源声明 | 2026-11-07复核 |



# 附录C 研究局限与尚未完成的验证

表10 研究局限与尚未完成的验证

| 项目 | 当前状态及所缺证据 | 本文处理 |
| --- | --- | --- |
| 独立外部队列 | 未完成可比列映射、尺度与预锁模型的外部评价 | 不声称跨队列或临床泛化 |
| 健康对照、筛查与早诊 | PANCAN五癌种任务无健康对照 | 只讨论癌种分类 |
| 匿名特征身份 | 缺项目内已验证的来源、列顺序及标准基因映射 | 不命名致病基因、不做机制推断 |
| 冻结历史独立时间证明 | 有本机配置/程序审计，缺不可变第三方时间证据 | 不称独立预注册 |
| 早期探索影响 | 已见全队列探索；影响大小无法追溯量化 | 回顾性评价限制保留 |
| 相关冗余与融合原因 | 未执行相关结构归因、条件贡献与独立融合验证 | 只作候选解释与描述性互补 |
| 系数Top-K后分类 | 正式研究只有系数法稳定性结果 | 不补写分类分数 |
| 平台验证缺口 | 该次pytest未执行；npm原stdout、长时并发及所有参数组合未核 | 不宣称完整测试覆盖或生产可用性 |

GEO已有内部平台任务并非未开展，但尚不是PANCAN冻结模型的外部验证。以上局限不能靠改写或重复使用既有161例保留集消除。
