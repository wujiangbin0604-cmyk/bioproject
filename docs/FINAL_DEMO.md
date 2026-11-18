# 从官方矩阵到预测和导出

使用Python3.14.0及锁定依赖。源码版先运行 `python genescope.py setup`，再运行 `python genescope.py`；Windows也可双击start_local.cmd。浏览器访问http://127.0.0.1:8787。后台终端停止会终止未完成计算。

1. 打开“数据集中心→导入数据集”，选择GSE45827。可以下载官方文件，也可上传合法取得的GSE45827 Series Matrix `.txt`/`.txt.gz`；最大100 MiB。请勿把CSV、CEL或未经适配的其他队列当成Series Matrix上传。
2. 等待导入完成，查看实际样本数、特征数、类别分布、质量报告、处理来源及SHA-256。本轮纳入130例、29873个探针特征、4类亚型；输入源或处理版本不同应重新核对。
3. 打开“模型实验室”，选择GSE45827、LinearSVC、ANOVA F-score、K=20、3折、1轮、seed=42、C=1。确认后开始实验。全特征、Variance Top-K及其他模型为现有可选实现；不要把不同任务的分数混在同一排行榜中。
4. 在“实时训练监控”查看真实折事件和日志。完成状态应有3/3折、实际指标及注册模型；资源不足、文件不合规或任务失败会明确报错，不应反复点击启动。
5. 查看“模型对比”的混淆矩阵与分类别指标，以及“特征分析”的频率、Jaccard、排名和表达热图。排名用于探索，不是因果基因证明。
6. 在完成任务页下载CSV/JSON。JSON保存配置、任务ID、数据版本及完整结果；CSV保存逐折记录。图表工具箱可导出图片。
7. “单样本预测”选择同一数据集与本次注册模型，上传完整29873表达列的单行CSV，可带sample_id。列名必须唯一、数值有限、尺度和特征清单一致；多行、缺列、重复列和非数值会被拒绝。完成后导出预测JSON。

本轮样本GSM1116084返回Basal/TN。该样本来自最终拟合使用的同一开发数据，只作功能演示，不是外部验证。源数据技术重复已取均值，来源批次校正及表达过滤已在整队列执行；此内部CV为探索性评价。

原冻结PANCAN M1要求Python3.14.0与精确依赖，输入为20531个gene_*列。合成格式示例只验证输入格式及推理接口，不能当成真实患者结果。真实输入需同数据集、同表达尺度；不得把GEO芯片输入直接交给PANCAN模型。

## 命令行入口

```powershell
python genescope.py doctor
python genescope.py data gse45827 --download
python genescope.py data gse45827 --file GSE45827_series_matrix.txt.gz
python genescope.py predict --input deployment/examples/sample_input.csv --output prediction.json
```

最后一条使用明确标注的合成格式示例。只有完成数据准备后才可讨论模型输出；本例不提供临床风险或校准概率。

## 本次验收截图

- [导入入口](screenshots/final-20261116/01_import.png)
- [数据质量](screenshots/final-20261116/02_dataset_quality.png)
- [实验配置](screenshots/final-20261116/03_experiment_configuration.png)
- [训练完成](screenshots/final-20261116/04_training_completed.png)
- [最终汇总与导出](screenshots/final-20261116/05_results_export.png)
- [混淆矩阵与比较](screenshots/final-20261116/06_model_comparison.png)
- [特征稳定性](screenshots/final-20261116/07_feature_stability.png)
- [真实样本预测](screenshots/final-20261116/08_measured_prediction.png)
- [移动端](screenshots/final-20261116/09_mobile.png)
