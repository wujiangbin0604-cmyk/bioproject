# 基因表达分类的特征选择与自主实验研究

——GeneScope 3.0 平台设计与实现

当前版本：2026年12月11日提交修订版，研究实验采用2026年12月6日冻结矩阵。[阅读完整正文](manuscript.md)。

论文包含中英文摘要、六章正文、结论、20条参考文献与实验索引，配有10幅图和12张表（含附录）。Word/PDF课程提交版共35页，保存于作者本机`paper/genescope3_optimization_20261206/`，沿用学校封面及作者信息。

## 研究内容

PANCAN实验比较特征数量、选择稳定性和融合收益，采用640例开发样本及161例同来源回顾性保留样本。GSE45827实验比较ANOVA、Variance、SRG-R和mRMR，并记录Top10探索、噪声与整列缺失条件下的性能。

GeneScope 3.0以18个科研工具连接自然语言目标、实测反馈、预算控制及证据报告。新增冻结矩阵包含GSE4290、GSE44076、GSE45827三个队列、三个新种子、两档预算和四种规划策略，共72项任务。全矩阵完成后封存搜索，再执行同来源重复保留评价。

新旧DeepSeek的开发侧联合目标达成任务由7/18变为8/18，未达目标且仍有实验预算的结束任务由6项降为0项，模型token用量减少35.49%，平均活动时间由34.09秒增至38.39秒。保留Macro-F1的队列等权差为+0.00260，18对比较为4胜10平4负；36次最终配置独立重算均精确复现。固定流程和反馈规则策略的联合达标任务均为10/18。

## 修订与复现

[修订记录](revision_notes.md)说明本次变更，[证据映射](evidence_map.json)保存来源摘要、任务与实验ID、完整精度指标和引用编号映射。正文图表由文内相对路径指定。

[平台静态课程正文](../../frontend/public/research/genescope3_manuscript.md)与本次论文同步，第二轮正式研究正文按原路径保留。

## 公开统计与文件校验

附录A的PANCAN统计文件已随仓库和两个3.0.2发布ZIP提供：

|研究结果|公开CSV|
|---|---|
|特征数量与分类表现|[分类交叉验证汇总](evidence/pancan/classification_cv_summary.csv)|
|30次共享子采样稳定性|[稳定性汇总](evidence/pancan/feature_stability_summary.csv)|
|融合方案与预算对照|[融合分类汇总](evidence/pancan/fusion_cv_summary.csv)|
|融合配对与错误变化|[配对汇总](evidence/pancan/fusion_paired_summary.csv)|
|六冻结模型保留评价|[保留评价汇总](evidence/pancan/final_test_summary.csv)|

[统计来源清单](evidence/manifest.json)记录原始路径、原始SHA-256、公开CSV的SHA-256、列名和行数。公开CSV统一使用UTF-8无BOM和LF换行，解析后的全部单元格与原文件一致。

[论文校验清单](validation.json)使用schema 2，分别列出`artifacts.public`的公开路径及字节摘要，以及`artifacts.private_submission`的本地Word/PDF提交文件名及字节摘要。固定运行记录保留原始字节，公开正文与统计文件使用LF；各摘要均对应明确文件的实际字节。

从源码或任一完整解压的3.0.2发布包根目录运行，使用Python标准库即可核验：

```bash
python scripts/verify_paper_submission.py
```

作者本机同时核验课程提交文件：

```bash
python scripts/verify_paper_submission.py --private-dir paper/genescope3_optimization_20261206
```

课程提交时同时提交本机35页PDF与仓库或Release链接；Word用于后续编辑，公开目录提供匿名正文、配图、汇总统计和证据索引。

复现资料见[项目首页](../../README.md)、[Agent使用指南](../../docs/agent3/USER_GUIDE.md)和[科研复现说明](../../docs/RESEARCH_REFERENCE.md)，许可信息见[许可范围](../../docs/LICENSE_SCOPE.md)。
