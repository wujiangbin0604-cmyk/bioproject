# GeneScope 3.0 验收记录

## 2026-12-11 3.0.2 论文提交与公开证据

本机完整后端回归144项全部通过，涵盖真实子进程训练、SSE、注册模型预测、服务重启、取消及发布路径。前次受资源准入限制的两项训练用例本次在可用内存充足时执行通过。[JUnit记录](../../reports/agent3/submission-v3.0.2-tests.xml)。

公开PANCAN五份汇总CSV共134行，导出前后逐单元格一致；[来源清单](../../paper/public/evidence/manifest.json)保存原始摘要、公开摘要、列名与行数。论文附录、平台静态正文及两个发布包均提供这些统计文件。三份历史运行记录通过Git属性保留原始字节，来源SHA-256在不同系统保持一致。

论文维持35页、10图、12表、20条参考文献，100项文件与内容核验通过，Word导出PDF后逐页检查。[schema 2校验清单](../../paper/public/validation.json)分别记录公开工件和本地Word/PDF。根目录执行`python scripts/verify_paper_submission.py`可核验公开工件、来源、CSV结构和正文链接；作者本机加`--private-dir paper/genescope3_optimization_20261206`可同时核验课程提交文件。该命令加入Linux/Windows CI。

## 2026-12-07 3.0.1 Windows 字节一致性修订

GitHub Windows流水线将冻结SQL按文本转换换行，旧策略摘要核对由此发现差异。为该文件固定原始字节后，使用`core.autocrlf=true`隔离检出，SHA-256保持`79a87a7f497104a085d2e889778fb0dcc82be38ff9e3fcdb8f7f4d147da7b6e3`。42项规划、参考策略、资源队列和本地运行回归通过，前端生产构建同步为3.0.1。

3.0.1沿用3.0主套件142项通过记录；针对本次修订的结果见[42项回归](../../reports/agent3/release-v3.0.1-tests.xml)。正式发布包含系统代理支持、冻结参考源码和统一版本清单。

## 2026-12-07 GitHub 3.0.0 发布检查

发布前重新运行142项后端回归，全部通过；26项前端测试、TypeScript和Vite生产构建通过。README中的四组策略指标与原始聚合结果一致，30个本地文档链接完成检查。记录见[本次回归](../../reports/agent3/release-v3.0.0-tests.xml)与[发布预检](../../reports/agent3/release-v3.0.0-preflight.json)。

小样本集成用例固定资源输入并执行真实子进程训练，资源队列用例分别检查等待与取消。GitHub Linux/Windows工作流加入Agent、规划、评测与资源队列回归。发布构建包含旧策略复现所需的冻结源码与摘要，并为本地客户端、服务器更新包分别生成校验文件。

## 2026-12-06 规划优化与新矩阵

新种子 13、101、2027，与两档预算和四组策略组成 72 个真实任务，全部完成。优化前 Agent 从 f4668af 的源码快照加载，与优化后 Agent 在同一新划分上直接配对；36 次最终配置重算全部精确复现。独立核对通过 4,360 项源码、共享分类引擎、开发分区、工件和预测检查。

新旧 DeepSeek 的全部开发目标达成数为 7/18 → 8/18，带剩余预算结束且目标待完成的任务数为 6 → 0，发现少于 20 特征的合格候选任务数为 0 → 3。保留 F1 配对胜/平/负为 4/10/4，等权队列平均差值 +0.00260。模型 token 用量减少 35.49%，平均活动时间由 34.09 秒变为 38.39 秒。

搜索产生 198 次实验，最终配置另行重算 36 次。资源中断记录单独保留；用户释放内存后继续，同一资源队列用于全部策略。142 项后端回归通过，覆盖原工作流及新增规划、资源排队、取消和参考版本隔离。

[优化验收报告](../../reports/agent3/benchmark/search-v2-20261206-final/UPGRADE.md) · [执行指南](SEARCH_OPTIMIZATION.md) · [回归记录](../../reports/agent3/search-optimization-tests.xml)

## 2026-12-06 多数据集对照

GSE4290、GSE44076、GSE45827，3 个种子、2 档实验预算、3 种策略，共 54 个真实任务全部完成。搜索共 144 次新实验，最终配置另行重算 18 次，全部精确复现。开发搜索完成并封存后统一计算 54 个冻结方案的保留结果，GSE44076 按患者划分。

全部开发目标达成数为 fixed 10/18、adaptive 8/18、DeepSeek 6/18。DeepSeek 对固定流程的保留 Macro-F1 配对胜/平/负为 2/10/6，等权队列均值差 -0.03189。137 次实际模型请求均返回 token 用量，合计 862,312 tokens。

本轮 132 项后端回归通过；独立核对完成 3,027 项源码、数据、分组、工件和预测检查。测试包含原 Agent、实验引擎、API、账户、扰动、公开研究、本地运行及新增评测。记录见 [结果解读](../../reports/agent3/benchmark/md-20261206-final/ANALYSIS.md)、[执行指南](BENCHMARK.md)与 `reports/agent3/benchmark-tests.xml`。

## 2026-12-05 初始交付

日期：2026-12-05（Asia/Shanghai）。代码位于 feature/genescope-agent。

后端 117 项回归通过，前端 26 项测试通过，TypeScript 与 Vite 生产构建通过。覆盖 Agent、原实验引擎、API、账户、旧实验室、历史研究与本地运行。JUnit 见 reports/agent3/backend-tests.xml。

模型 SSE 函数参数契约通过本机 HTTP 测试。按用户选择，本次实际科研验收使用明确标注的 adaptive-policy (无LLM)，供应商模型联调待后续配置；没有把离线策略运行冒称为 LLM 效果。

## 真实场景与对照

本轮使用已经合法导入的官方表达矩阵。GSE45827：130 样本、29,873 特征、4 类，版本 214fa88857063900。PANCAN 保留值不读取。所有场景结果与证据摘要均验证通过。

|场景|任务 ID|新实验数|工具调用数|秒数|目标达到|
|---|---|---:|---:|---:|---|
|scenario1:自主选择数据集并建立分类实验|b9b95312c3374192841c66dcf27131ba|1|9|5.31|True|
|scenario2:指定特征预算比较筛选方法|e0e51370f7944942bca1e614394d89b3|2|12|22.30|True|
|scenario3:根据性能与稳定性调整计划|84642470f1514aa48095a173a800910d|1|12|6.20|True|
|scenario4:噪声与缺失扰动比较|4f09e349eeb14de7aa9ced9bf68a3948|0|13|12.31|True|
|scenario5:引用历史实验生成科研报告|83122848192546c8a306aceb2d51da0c|0|11|2.42|True|
|baseline_fixed:固定工作流对照|bd4b35e481884331828886e23d649194|3|12|15.83|True|
|baseline_adaptive:动态策略对照|fa76c8e6c5eb49d3b669160c6c7c3f87|3|12|11.72|True|
|reproduction:同数据版本配置复用|81017081f08b4021b626338fabe1406d|0|12|2.97|True|
|independent_rerun:相同配置重新执行|98c89d93b055490aa82501c1f157ea91|3|12|11.69|True|

同一验收项目的后续场景允许复用前序实验，表中“新实验数”与候选数有意区分。fixed/adaptive 对照分别使用全新项目，避免缓存影响时间比较。

## 动态决策与复现

性能达到目标后，动态策略从 ANOVA Top20 探索 Top10；稳定性约束不足时继续比较修订 SRG。噪声和缺失分别在相同验证折计算，替换与缩放参数来自训练折。

|方法|K|开发 CV Macro-F1|训练折 Jaccard|平均绝对相关|
|---|---:|---:|---:|---:|
|anova|20|0.951680|0.365079|0.578865|
|srg_v2|20|0.942810|0.398042|0.564343|
|mrmr|20|0.904772|0.165266|0.573845|

相同配置的缓存重放保持实验 ID 与指标一致；独立项目重新执行也得到相同指标与划分摘要。该工程验收只有一对匹配 fixed/adaptive 任务，不是对 Agent 优越性的统计检验。

```json
{
  "task_completion_rate": 1.0,
  "goal_achievement_rate": 1.0,
  "reproduction_exact": true,
  "followup_task_id": "287121997bfb479c9153143e7bef1cad",
  "followup_zero_new_experiments": true,
  "comparison_scope": "one matched fixed/adaptive task pair; descriptive engineering acceptance, not statistical evidence of LLM superiority",
  "independent_rerun_exact_metrics": true
}
```

## 界面与交付

真实浏览器从首页创建任务，等待真实实验完成，打开报告并下载，检查旧数据集入口和手机导航。桌面 1550×1000、手机 390×844；页面异常、溢出检查及视频路径见 reports/agent3/browser.json。截图见 docs/screenshots/genescope3-*.png。

服务器更新包包含完整源码、前端成品、文档和验收记录；排除源矩阵、动态模型/实验、账户数据库与密钥。ZIP 校验由 scripts/verify_agent_release.py 执行；新解压工作区检查结果见 reports/agent3/package-check.json。未执行线上服务器部署。

## 已知范围

- 尚无账户级科研任务多租户隔离；沿用本机写权限与网关边界，单 API worker。
- 暂停保留已完成实验与折输出；未完成模型拟合不提供优化器级断点恢复。
- 稳定性为 CV 训练名单描述性 Jaccard；只接入噪声与整列缺失两类扰动，未迁入所有离线论文消融。
- 搜索复用内部验证，最佳分数存在选择乐观偏差；最终保留/外部数据必须冻结方案后独立评价。
- 保留原 Arco/ECharts 共享 chunk 大于 500kB 的构建体积提示；不影响构建或本次浏览器验收。

## DeepSeek 后续真实联调

2026-12-05，用户提供官方服务配置后完成真实 `deepseek-flash` 测试。鉴权返回 HTTP 200；流式函数调用正确；任务 `c831223ba320403e9380ddf52fd97482` 经 6 次工具调用完成 1 次新实验，达到目标并生成报告和工件。科学指标来自实际 GSE45827 3 折验证。记录见 `reports/agent3/deepseek-connection.json`、`deepseek-live.json` 与 `deepseek-live-report.md`。私有密钥未写入这些记录。配置加载及本地启动回归见 `reports/agent3/deepseek-tests.xml`。
