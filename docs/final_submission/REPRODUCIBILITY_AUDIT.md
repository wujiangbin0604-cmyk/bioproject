# 科研复现能力

状态：PASS（冻结证据可复算；不声称本轮重训）。原始数据、划分、种子、研究配置、模型、预测、CSV/JSON与原图的摘要见FROZEN_RESEARCH_MANIFEST.json。论文证据映射含17份原始来源摘要和39份公开工件；134行PANCAN统计原始/公开摘要分别保留。正式矩阵source-snapshot.zip、协议、逐任务记录、36份重算记录、搜索封存及外层预测公开可追溯。

本轮独立复算15331项通过；计算范围包括PANCAN OOF、稳定性名单、融合及保留结果、多队列统计、token用量、72模型推理。数值脚本与结果保存在Validation/recompute。科研指标、种子和数据划分不变。3.14.0、numpy2.4.2、sklearn1.8.0、joblib1.5.3为既有模型的精确运行契约。

普通用户按docs/LOCAL_USE.md创建环境，按DATASET_GUIDE.md下载数据。干净克隆已从NCBI独立下载并导入GSE45827（130×29,873，sha256 741184cd3b3354ed3ea45fc6a428ed36401cadc20505e5cc5fb381d8aed0ad35），并下载GSE4290供真实导入回归。PANCAN重建需UCI原始CSV与data/split_manifest.json；本轮从UCI官方独立下载压缩包，按冻结名单仅提取一例开发样本并通过M1真实推理；另从保存的逐样本预测复算，未训练PANCAN正式矩阵。完整重训的时间、内存与上游预处理依赖不能由统计复算取代。

公开统计可直接执行 python scripts/recompute_submission_statistics.py .（仅标准库），核对72项混淆矩阵、联合目标、token与配对差值；不触发训练或模型请求。

LLM接口使用本地HTTP流式契约测试及已冻结历史真实调用记录，本轮没有收费LLM调用。
