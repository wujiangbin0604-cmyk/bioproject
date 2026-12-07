# GeneScope 3.0.1

发布日期：2026年12月7日。Autonomous Bioinformatics Research Agent。

## 3.0.1 跨平台修订

固定旧策略数据库迁移文件的原始字节，确保 Windows Git 检出后继续通过 SHA-256 核验。发布工具沿用系统代理配置；版本号、发布清单及下载入口同步为3.0.1。

## 功能更新

默认首页升级为三栏科研 Agent 工作台。自然语言目标经过结构化规划、真实工具、开发侧实验、反馈评价与动态调整，形成可追溯报告和实验工件。

- 新增主控、规划器、18 工具注册表、执行器、结果评价、自适应议程、科研记忆、证据和报告模块。
- 支持 OpenAI-compatible 流式工具调用，完成 DeepSeek `deepseek-flash` 真实联调与冻结匹配实验；反馈规则模式用于离线真实计算。
- 联合管理分类性能、特征数量、名单稳定性、相关冗余及扰动退化，按实测反馈使用剩余实验预算；合格候选继续探索更少特征。
- 接入 SRG 原版/修订版、经验互信息 MID mRMR、训练侧冗余及验证侧噪声和整列缺失。
- 提供暂停、恢复、取消、预算控制、历史计划、SQLite 会话与项目记忆，以及按数据版本和配置识别的实验复用。
- 通过 SSE 更新计划、工具状态、折进度、ECharts、热图和结果引用，提供报告预览与工件下载。
- 数据集中心、手动实验、模型预测、研究档案、账户与基因猎手继续使用原服务。

## 实验与工程验收

冻结矩阵包含 GSE4290、GSE44076、GSE45827 三队列，种子 13、101、2027，两档实验预算和四种策略，共72项任务，全部完成。搜索封存后统一执行同来源重复保留评价，GSE44076按患者分组。

新旧 DeepSeek 联合目标达成任务7/18→8/18，未达目标且仍有实验预算的结束任务6→0，紧凑合格候选任务0→3。token总量下降35.49%，平均活动时间34.09→38.39秒。保留Macro-F1的队列等权差+0.00260，配对4胜10平4负；固定流程和规则策略的联合达标任务均为10/18。

主矩阵198次真实实验，最终配置另行独立重算36次，全部精确复现；4,360项独立核验通过。优化后端回归142项通过，工作台原前端验收26项通过。课程论文同步为35页、10图、12表、20条参考文献，94项文件与内容核验通过，逐页排版已检查。

[完整实验依据](https://github.com/wujiangbin0604-cmyk/bioproject/blob/v3.0.1/docs/agent3/VALIDATION.md) · [新旧配对结果](https://github.com/wujiangbin0604-cmyk/bioproject/blob/v3.0.1/reports/agent3/benchmark/search-v2-20261206-final/UPGRADE.md) · [论文](https://github.com/wujiangbin0604-cmyk/bioproject/blob/v3.0.1/paper/public/README.md)

## 下载与升级

Release附件提供两个ZIP及各自SHA-256文件：

|附件|用途|
|---|---|
|GeneScope3-local-v3.0.1.zip|跨平台本地客户端，包含源码和前端成品，使用 local_bundle_manifest.json 逐文件核验|
|GeneScope3_Agent_v3.0.1.zip|源码、前端成品、公开科研证据与服务器更新，使用 genescope3_manifest.json 逐文件核验|

完整解压到可写目录后执行：

```powershell
python genescope.py setup
.\start_agent.cmd
```

Python推荐3.14.0；发布包已带前端成品。服务器升级按[部署指南](agent3/DEPLOYMENT.md)备份并迁移持久目录。模型服务使用本机环境或`.env.agent.local`配置，数据矩阵、账户数据库、密钥和动态实验模型由用户在运行环境中管理。

[v3.0.1 Release](https://github.com/wujiangbin0604-cmyk/bioproject/releases/tag/v3.0.1) · [本地使用](https://github.com/wujiangbin0604-cmyk/bioproject/blob/v3.0.1/docs/LOCAL_USE.md) · [模型配置示例](https://github.com/wujiangbin0604-cmyk/bioproject/blob/v3.0.1/config/agent.env.example)
