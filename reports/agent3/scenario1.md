# GeneScope 3.0 科研报告

任务：`b9b95312c3374192841c66dcf27131ba`

科研目标：scenario1:自主选择数据集并建立分类实验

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
  "max_experiments": 1,
  "max_seconds": 900,
  "max_tool_calls": 60,
  "max_fits": 200
}
```
实验尝试：1；预留拟合次数：4；运行秒数：5.31

## 实验结果
|实验 ID|方法|模型|K|开发 CV Macro-F1|训练折 Jaccard|平均绝对相关|
|---|---|---|---:|---:|---:|---:|
|f6d6f9168a684f8396a3c252684c1f83|anova|linear_svc|20|0.951680|0.365079|0.578865|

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
    "fit_seconds": 0.3478787000021839,
    "model_id": "66d47814d10d4ea3823b7e376d598aed",
    "experiment_id": "f6d6f9168a684f8396a3c252684c1f83",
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
      "fit_seconds": 0.3478787000021839,
      "model_id": "66d47814d10d4ea3823b7e376d598aed",
      "experiment_id": "f6d6f9168a684f8396a3c252684c1f83",
      "checks": {
        "performance": true,
        "features": true,
        "stability": true,
        "redundancy": true,
        "robustness": true
      },
      "target_met": true,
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
- 核对候选的稳定性与冗余证据
- 核对候选的稳定性与冗余证据
- 汇总真实指标、未达目标与工件引用
- 导出可复核证据与校验清单

## 扰动结果

## 证据引用
|工件|SHA-256|实验 ID|
|---|---|---|
|[research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/8336bb26a360428d9bf0e5e922b82a4e.json](/api/v1/agent/tasks/b9b95312c3374192841c66dcf27131ba/artifacts?path=research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/8336bb26a360428d9bf0e5e922b82a4e.json)|40531619bfc7d01c9bf6c9a7f86dc0b83f032f0b43e87e1192b820c233ed305f|b9b95312c3374192841c66dcf27131ba|
|[research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/fe30c09a35ab4ce087d48ab511dc6e77.json](/api/v1/agent/tasks/b9b95312c3374192841c66dcf27131ba/artifacts?path=research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/fe30c09a35ab4ce087d48ab511dc6e77.json)|c3dfeb97a1dd0027f0756da643e34dcfd0f6c6a1839876278b9203720275aef4|b9b95312c3374192841c66dcf27131ba|
|[research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/9a51bc224c7a45f08b875787ecdd7936.json](/api/v1/agent/tasks/b9b95312c3374192841c66dcf27131ba/artifacts?path=research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/9a51bc224c7a45f08b875787ecdd7936.json)|b81c31c73a00edb7f18b71a16d008036b01da0073730086a078638275a4a9cb5|b9b95312c3374192841c66dcf27131ba|
|[research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/92c1434bd69d4475963a2a49f33afcff.json](/api/v1/agent/tasks/b9b95312c3374192841c66dcf27131ba/artifacts?path=research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/92c1434bd69d4475963a2a49f33afcff.json)|90855ed57b7605c47dd29c5a0a96cdf92e5c15fb9b5c081070fa927cc76a3e13|b9b95312c3374192841c66dcf27131ba|
|[research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/c5449e83292f4676b64be8ac7985250d.json](/api/v1/agent/tasks/b9b95312c3374192841c66dcf27131ba/artifacts?path=research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/c5449e83292f4676b64be8ac7985250d.json)|f4f6a6f9d1e892da94665896b5d777129a84a2a231daf070a403db19fc910ada|f6d6f9168a684f8396a3c252684c1f83|
|[research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/9b14f8c8953d420bac662be1fe30cf3d.json](/api/v1/agent/tasks/b9b95312c3374192841c66dcf27131ba/artifacts?path=research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/9b14f8c8953d420bac662be1fe30cf3d.json)|8d7c0839f1a3ff56d57286c5edbd61eaf3c569a7a737f4bc6543642f999a2845|f6d6f9168a684f8396a3c252684c1f83|
|[experiment_runs/f6d6f9168a684f8396a3c252684c1f83/folds.json](/api/v1/agent/tasks/b9b95312c3374192841c66dcf27131ba/artifacts?path=experiment_runs/f6d6f9168a684f8396a3c252684c1f83/folds.json)|0a33f39ba12a11bce251f86d18c99769351080993ce24ed5db295ef2fc4321e9|f6d6f9168a684f8396a3c252684c1f83|
|[experiment_runs/f6d6f9168a684f8396a3c252684c1f83/results.json](/api/v1/agent/tasks/b9b95312c3374192841c66dcf27131ba/artifacts?path=experiment_runs/f6d6f9168a684f8396a3c252684c1f83/results.json)|1b2e1da395c7c76f6503a9708d10e572735f96651fd37ab2e0ed30d663185cf1|f6d6f9168a684f8396a3c252684c1f83|
|[experiment_runs/f6d6f9168a684f8396a3c252684c1f83/selection_sets.json](/api/v1/agent/tasks/b9b95312c3374192841c66dcf27131ba/artifacts?path=experiment_runs/f6d6f9168a684f8396a3c252684c1f83/selection_sets.json)|d061ca4aa87b33b9c4998a8bea6859998f307ed9ea227a71b119235cfa4dc3dd|f6d6f9168a684f8396a3c252684c1f83|
|[experiment_runs/f6d6f9168a684f8396a3c252684c1f83/split_indices.json](/api/v1/agent/tasks/b9b95312c3374192841c66dcf27131ba/artifacts?path=experiment_runs/f6d6f9168a684f8396a3c252684c1f83/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|f6d6f9168a684f8396a3c252684c1f83|
|[research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/e0d843c413894520ac4a4bc7808b3b80.json](/api/v1/agent/tasks/b9b95312c3374192841c66dcf27131ba/artifacts?path=research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/e0d843c413894520ac4a4bc7808b3b80.json)|62fd316a16564e701c4b3bf48323ad7ca860583a53732673f2c40831cab0c9ac|f6d6f9168a684f8396a3c252684c1f83|
|[research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/294ca36a496b4cdb97abc305a79b95f6.json](/api/v1/agent/tasks/b9b95312c3374192841c66dcf27131ba/artifacts?path=research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/294ca36a496b4cdb97abc305a79b95f6.json)|06b216f0fb7033db39b459297acdf05ebefed00d7b40e8e08bc49bbd9d73ad6c|b9b95312c3374192841c66dcf27131ba|
|[research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/5bc929eac576426ab6459560897833c8.json](/api/v1/agent/tasks/b9b95312c3374192841c66dcf27131ba/artifacts?path=research_memory/artifacts/b9b95312c3374192841c66dcf27131ba/5bc929eac576426ab6459560897833c8.json)|bc3c6250213e39faf31f82d275026708e20a96462e2a519d99f90e1ccd81d682|b9b95312c3374192841c66dcf27131ba|

## 复现
下载工件 ZIP，核对 manifest.json 中的 SHA-256。配置、随机种子、划分摘要及版本见实验 results.json 与 split_indices.json；源表达矩阵需按数据来源许可另行导入。
错误或终止原因：无。未达到的目标保留在目标评价中，不解释为成功。