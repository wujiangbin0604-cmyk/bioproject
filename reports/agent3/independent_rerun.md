# GeneScope 3.0 科研报告

任务：`98c89d93b055490aa82501c1f157ea91`

科研目标：independent_rerun:相同配置重新执行

数据集：gse45827；版本：214fa88857063900

决策提供商：adaptive-policy (无LLM)；搜索模式：adaptive

## 协议与解释范围
策略选择仅使用允许的开发数据内交叉验证。PANCAN 161 例保留值不读取；GEO 沿用官方适配器及患者分组。
自适应搜索复用内部验证，最优分数可能存在选择乐观偏差，不能作为独立泛化或临床有效性证据。CV 折相关，稳定性为训练折名单的描述性 Jaccard。
扰动仅为模拟噪声和整列缺失，不能替代外部队列验证；缺失替换和缩放参数均来自对应训练折。

## 预算与目标
```json
{
  "target_macro_f1": 0.85,
  "max_features": 20,
  "min_stability": null,
  "max_redundancy": null,
  "max_robustness_drop": null,
  "max_experiments": 3,
  "max_seconds": 1000,
  "max_tool_calls": 60,
  "max_fits": 200
}
```
实验尝试：3；预留拟合次数：12；运行秒数：11.69

## 实验结果
|实验 ID|方法|模型|K|开发 CV Macro-F1|训练折 Jaccard|平均绝对相关|
|---|---|---|---:|---:|---:|---:|
|bf3c42b15a394c34bb60f236b7b63dc2|anova|linear_svc|20|0.951680|0.365079|0.578865|
|6eedc3a03a2049d3a5967ce36840a8ff|anova|linear_svc|10|0.925364|0.277778|0.561865|
|d90bb30b62d84523a4858d53942be4e6|variance|linear_svc|20|0.778080|0.794341|0.350591|

## 目标评价
```json
{
  "target_met": true,
  "best": {
    "algorithm": "linear_svc",
    "macro_f1": 0.9516801262415298,
    "macro_f1_std": 0.045954343221087136,
    "n_features": 20,
    "jaccard_mean": 0.36507936507936506,
    "mean_abs_correlation": 0.5788649046375118,
    "fit_seconds": 0.33546519999799784,
    "model_id": "87fa3a80f0944da1b51ea6123eadcefc",
    "experiment_id": "bf3c42b15a394c34bb60f236b7b63dc2",
    "checks": {
      "performance": true,
      "features": true,
      "stability": true,
      "redundancy": true,
      "robustness": true
    },
    "target_met": true,
    "worst_mean_drop": null
  },
  "candidates": [
    {
      "algorithm": "linear_svc",
      "macro_f1": 0.9516801262415298,
      "macro_f1_std": 0.045954343221087136,
      "n_features": 20,
      "jaccard_mean": 0.36507936507936506,
      "mean_abs_correlation": 0.5788649046375118,
      "fit_seconds": 0.33546519999799784,
      "model_id": "87fa3a80f0944da1b51ea6123eadcefc",
      "experiment_id": "bf3c42b15a394c34bb60f236b7b63dc2",
      "checks": {
        "performance": true,
        "features": true,
        "stability": true,
        "redundancy": true,
        "robustness": true
      },
      "target_met": true,
      "worst_mean_drop": null
    },
    {
      "algorithm": "linear_svc",
      "macro_f1": 0.9253643367678456,
      "macro_f1_std": 0.04522699291561969,
      "n_features": 10,
      "jaccard_mean": 0.27777777777777773,
      "mean_abs_correlation": 0.5618649323880193,
      "fit_seconds": 0.3301022999949055,
      "model_id": "8ff5ecd7c8cb4a1ab87cc90a22685a38",
      "experiment_id": "6eedc3a03a2049d3a5967ce36840a8ff",
      "checks": {
        "performance": true,
        "features": true,
        "stability": true,
        "redundancy": true,
        "robustness": true
      },
      "target_met": true,
      "worst_mean_drop": null
    },
    {
      "algorithm": "linear_svc",
      "macro_f1": 0.7780801615709626,
      "macro_f1_std": 0.06894653870067864,
      "n_features": 20,
      "jaccard_mean": 0.7943409247757073,
      "mean_abs_correlation": 0.3505913943064991,
      "fit_seconds": 0.1924356999952579,
      "model_id": "2f4446fe2445441997daf4775572ebb2",
      "experiment_id": "d90bb30b62d84523a4858d53942be4e6",
      "checks": {
        "performance": false,
        "features": true,
        "stability": true,
        "redundancy": true,
        "robustness": true
      },
      "target_met": false,
      "worst_mean_drop": null
    }
  ],
  "scope": "开发集内部验证；0.005 F1 档内按特征数、冗余和成本排序；无独立保留集分数"
}
```

## 决策记录
- 检查可用数据集与真实导入状态
- 绑定来源、版本与验证协议
- 核验矩阵完整性与样本质量
- 查看真实开发集表达结构
- 建立特征预算内的分类基线
- 性能已达到目标，检验更少特征是否仍可满足要求
- 根据已测性能、稳定性与冗余比较另一种选择策略
- 在相同开发划分比较所有候选
- 核对候选的稳定性与冗余证据
- 核对候选的稳定性与冗余证据
- 汇总真实指标、未达目标与工件引用
- 导出可复核证据与校验清单

## 扰动结果

## 证据引用
|工件|SHA-256|实验 ID|
|---|---|---|
|[research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/43fb283a6c804afbb7a594aa012a59d1.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/43fb283a6c804afbb7a594aa012a59d1.json)|40531619bfc7d01c9bf6c9a7f86dc0b83f032f0b43e87e1192b820c233ed305f|98c89d93b055490aa82501c1f157ea91|
|[research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/3ca3760903e94350bf5d1925b73f1616.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/3ca3760903e94350bf5d1925b73f1616.json)|c3dfeb97a1dd0027f0756da643e34dcfd0f6c6a1839876278b9203720275aef4|98c89d93b055490aa82501c1f157ea91|
|[research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/06d09ef69c8948d98cac94c3258570b7.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/06d09ef69c8948d98cac94c3258570b7.json)|b81c31c73a00edb7f18b71a16d008036b01da0073730086a078638275a4a9cb5|98c89d93b055490aa82501c1f157ea91|
|[research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/c70c37850a8e4c4bb913337ab6e1cbf4.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/c70c37850a8e4c4bb913337ab6e1cbf4.json)|90855ed57b7605c47dd29c5a0a96cdf92e5c15fb9b5c081070fa927cc76a3e13|98c89d93b055490aa82501c1f157ea91|
|[research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/f04292794f474b3394e4ee7a4f266446.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/f04292794f474b3394e4ee7a4f266446.json)|fa827908d852f0dfd60450480b316d1bacb3c9e02aa3d0e3754f8ceffc396893|bf3c42b15a394c34bb60f236b7b63dc2|
|[experiment_runs/6eedc3a03a2049d3a5967ce36840a8ff/folds.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=experiment_runs/6eedc3a03a2049d3a5967ce36840a8ff/folds.json)|a44f297e2c3c1404b3e5fa519fa50381e476c14c77403c7a68107a38c767b913|6eedc3a03a2049d3a5967ce36840a8ff|
|[experiment_runs/6eedc3a03a2049d3a5967ce36840a8ff/results.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=experiment_runs/6eedc3a03a2049d3a5967ce36840a8ff/results.json)|7cb0638376a2f941a7463a80f48887c550fd36564c110088b12e8a2f4143dafc|6eedc3a03a2049d3a5967ce36840a8ff|
|[experiment_runs/6eedc3a03a2049d3a5967ce36840a8ff/selection_sets.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=experiment_runs/6eedc3a03a2049d3a5967ce36840a8ff/selection_sets.json)|9a4113b8b352af154683a39c8c05731dec72e42bb8e25d24683b8871e70b6bba|6eedc3a03a2049d3a5967ce36840a8ff|
|[experiment_runs/6eedc3a03a2049d3a5967ce36840a8ff/split_indices.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=experiment_runs/6eedc3a03a2049d3a5967ce36840a8ff/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|6eedc3a03a2049d3a5967ce36840a8ff|
|[research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/a147cabd68d143cea33dfcdea6f18978.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/a147cabd68d143cea33dfcdea6f18978.json)|af4819ba687a580c736ff28c1ac0d4cb5ec886558a5b7d26b2ffde6705ed03d0|6eedc3a03a2049d3a5967ce36840a8ff|
|[experiment_runs/d90bb30b62d84523a4858d53942be4e6/folds.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=experiment_runs/d90bb30b62d84523a4858d53942be4e6/folds.json)|0776b9ae7a5b064728835ea64b67839aa36d735340e5f859dbd5f9c677bf0602|d90bb30b62d84523a4858d53942be4e6|
|[experiment_runs/d90bb30b62d84523a4858d53942be4e6/results.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=experiment_runs/d90bb30b62d84523a4858d53942be4e6/results.json)|d6279a45bb163df550cee48e0fb537bf239b8c716cf81bfcde94839fe1c4e694|d90bb30b62d84523a4858d53942be4e6|
|[experiment_runs/d90bb30b62d84523a4858d53942be4e6/selection_sets.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=experiment_runs/d90bb30b62d84523a4858d53942be4e6/selection_sets.json)|e45e5179c5eba7504de5a6578e2baf3869ac02549a648a752573d80b294cb711|d90bb30b62d84523a4858d53942be4e6|
|[experiment_runs/d90bb30b62d84523a4858d53942be4e6/split_indices.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=experiment_runs/d90bb30b62d84523a4858d53942be4e6/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|d90bb30b62d84523a4858d53942be4e6|
|[research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/77f53bcfeb6d4cd6a2791b32a8739d29.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/77f53bcfeb6d4cd6a2791b32a8739d29.json)|c21fbe51f9527e6038b6919296180180c6ebc4a94708a1851c1401a6c5bcb400|d90bb30b62d84523a4858d53942be4e6|
|[research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/cd8d066fab8043efa97790bbddd03b38.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/cd8d066fab8043efa97790bbddd03b38.json)|6a603b78e43690aff83dd6dbf9338ff124158bc1ba50f4a7551a8b7911a2617e|98c89d93b055490aa82501c1f157ea91|
|[research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/a12ef546d495432f8b6be335446895f0.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/a12ef546d495432f8b6be335446895f0.json)|404e6aed67881b1adc2e1eb6d272ca393b2f01db9dced6772aba8167d89fd35a|bf3c42b15a394c34bb60f236b7b63dc2|
|[experiment_runs/bf3c42b15a394c34bb60f236b7b63dc2/folds.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=experiment_runs/bf3c42b15a394c34bb60f236b7b63dc2/folds.json)|e97cb73c2dd58f00b52e5fafd9a6d8bc0970ddd0c9022c965dd9818196c857ce|bf3c42b15a394c34bb60f236b7b63dc2|
|[experiment_runs/bf3c42b15a394c34bb60f236b7b63dc2/results.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=experiment_runs/bf3c42b15a394c34bb60f236b7b63dc2/results.json)|56705e713984d5fecf6afc08622260756e5daf70b29e151017168e1146ae128d|bf3c42b15a394c34bb60f236b7b63dc2|
|[experiment_runs/bf3c42b15a394c34bb60f236b7b63dc2/selection_sets.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=experiment_runs/bf3c42b15a394c34bb60f236b7b63dc2/selection_sets.json)|d061ca4aa87b33b9c4998a8bea6859998f307ed9ea227a71b119235cfa4dc3dd|bf3c42b15a394c34bb60f236b7b63dc2|
|[experiment_runs/bf3c42b15a394c34bb60f236b7b63dc2/split_indices.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=experiment_runs/bf3c42b15a394c34bb60f236b7b63dc2/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|bf3c42b15a394c34bb60f236b7b63dc2|
|[research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/cfd571ad861b4fce93ccecbb90dc6c9e.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/cfd571ad861b4fce93ccecbb90dc6c9e.json)|59fe9155417504f5749992027b4b78db5117b56e0bf4707a1468b9da0c85aa0e|bf3c42b15a394c34bb60f236b7b63dc2|
|[research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/9ad9c17696fc44a698ac08610def8f1a.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/9ad9c17696fc44a698ac08610def8f1a.json)|10256ca676b4ea0da38b549d859060d99209e11e883647ae1514efc9d88d3af2|98c89d93b055490aa82501c1f157ea91|
|[research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/e63a6bca2a144e0594dc6e44c7b173e0.json](/api/v1/agent/tasks/98c89d93b055490aa82501c1f157ea91/artifacts?path=research_memory/artifacts/98c89d93b055490aa82501c1f157ea91/e63a6bca2a144e0594dc6e44c7b173e0.json)|872f7fbb573b348ab9b8bb619140b9edd862b2f5b1219ef9cb3bb50c3acbe788|98c89d93b055490aa82501c1f157ea91|

## 复现
下载工件 ZIP，核对 manifest.json 中的 SHA-256。配置、随机种子、划分摘要及版本见实验 results.json 与 split_indices.json；源表达矩阵需按数据来源许可另行导入。
错误或终止原因：无。未达到的目标保留在目标评价中，不解释为成功。