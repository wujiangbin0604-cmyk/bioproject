# GeneScope 3.0 科研报告

任务：`bd4b35e481884331828886e23d649194`

科研目标：baseline_fixed:固定工作流对照

数据集：gse45827；版本：214fa88857063900

决策提供商：adaptive-policy (无LLM)；搜索模式：fixed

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
实验尝试：3；预留拟合次数：12；运行秒数：15.83

## 实验结果
|实验 ID|方法|模型|K|开发 CV Macro-F1|训练折 Jaccard|平均绝对相关|
|---|---|---|---:|---:|---:|---:|
|5348132b56314c64bd224f4244474459|anova|linear_svc|20|0.951680|0.365079|0.578865|
|71f286901d5547b2a52894eb172e52a4|variance|linear_svc|20|0.778080|0.794341|0.350591|
|7b2e9d9ef7034c3ebbc90d97387afda8|srg_v2|linear_svc|20|0.942810|0.398042|0.564343|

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
    "fit_seconds": 0.33480129999952624,
    "model_id": "c8dabf5aa8474fc797bb975a0cf5d816",
    "experiment_id": "5348132b56314c64bd224f4244474459",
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
      "fit_seconds": 0.33480129999952624,
      "model_id": "c8dabf5aa8474fc797bb975a0cf5d816",
      "experiment_id": "5348132b56314c64bd224f4244474459",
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
      "macro_f1": 0.9428099114889621,
      "macro_f1_std": 0.040313881694101085,
      "n_features": 20,
      "jaccard_mean": 0.39804171988080034,
      "mean_abs_correlation": 0.5643427135527594,
      "fit_seconds": 3.268401699999231,
      "model_id": "4dc04ba154d4499aa4ce7e05a4da64b9",
      "experiment_id": "7b2e9d9ef7034c3ebbc90d97387afda8",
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
      "fit_seconds": 0.1993651000011596,
      "model_id": "e47ab15ac9ae450988583e6732d02f1a",
      "experiment_id": "71f286901d5547b2a52894eb172e52a4",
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
- 固定工作流：按预先列出的方法执行相同特征预算
- 固定工作流：按预先列出的方法执行相同特征预算
- 固定工作流：按预先列出的方法执行相同特征预算
- 在相同开发划分比较所有候选
- 核对候选的稳定性与冗余证据
- 核对候选的稳定性与冗余证据
- 汇总真实指标、未达目标与工件引用
- 导出可复核证据与校验清单

## 扰动结果

## 证据引用
|工件|SHA-256|实验 ID|
|---|---|---|
|[research_memory/artifacts/bd4b35e481884331828886e23d649194/74d3bfda01014c5a8ba749daaf45d242.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=research_memory/artifacts/bd4b35e481884331828886e23d649194/74d3bfda01014c5a8ba749daaf45d242.json)|40531619bfc7d01c9bf6c9a7f86dc0b83f032f0b43e87e1192b820c233ed305f|bd4b35e481884331828886e23d649194|
|[research_memory/artifacts/bd4b35e481884331828886e23d649194/e25da938bd954f45b5900007ad7e8c7e.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=research_memory/artifacts/bd4b35e481884331828886e23d649194/e25da938bd954f45b5900007ad7e8c7e.json)|c3dfeb97a1dd0027f0756da643e34dcfd0f6c6a1839876278b9203720275aef4|bd4b35e481884331828886e23d649194|
|[research_memory/artifacts/bd4b35e481884331828886e23d649194/c70dbb2b9ef04946a2fe2ee1dfe6b23a.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=research_memory/artifacts/bd4b35e481884331828886e23d649194/c70dbb2b9ef04946a2fe2ee1dfe6b23a.json)|b81c31c73a00edb7f18b71a16d008036b01da0073730086a078638275a4a9cb5|bd4b35e481884331828886e23d649194|
|[research_memory/artifacts/bd4b35e481884331828886e23d649194/60eb3220b06d40e9a66e54a7d7c4d917.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=research_memory/artifacts/bd4b35e481884331828886e23d649194/60eb3220b06d40e9a66e54a7d7c4d917.json)|90855ed57b7605c47dd29c5a0a96cdf92e5c15fb9b5c081070fa927cc76a3e13|bd4b35e481884331828886e23d649194|
|[research_memory/artifacts/bd4b35e481884331828886e23d649194/e612bfbac0484bb09e79839a8d51a32a.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=research_memory/artifacts/bd4b35e481884331828886e23d649194/e612bfbac0484bb09e79839a8d51a32a.json)|5478454223ec45b588d31fb6f58f5bc8a7d26cc26049a7c3147fdffd9064d7da|5348132b56314c64bd224f4244474459|
|[experiment_runs/71f286901d5547b2a52894eb172e52a4/folds.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=experiment_runs/71f286901d5547b2a52894eb172e52a4/folds.json)|a398b6969934c07ffb85d5844ff2defc40bb01af6d463d2a51510b27fcad75f3|71f286901d5547b2a52894eb172e52a4|
|[experiment_runs/71f286901d5547b2a52894eb172e52a4/results.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=experiment_runs/71f286901d5547b2a52894eb172e52a4/results.json)|d15c3122ec6310dbf518c946cb4928842bea116ddf129a877ef1f474f359b793|71f286901d5547b2a52894eb172e52a4|
|[experiment_runs/71f286901d5547b2a52894eb172e52a4/selection_sets.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=experiment_runs/71f286901d5547b2a52894eb172e52a4/selection_sets.json)|e45e5179c5eba7504de5a6578e2baf3869ac02549a648a752573d80b294cb711|71f286901d5547b2a52894eb172e52a4|
|[experiment_runs/71f286901d5547b2a52894eb172e52a4/split_indices.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=experiment_runs/71f286901d5547b2a52894eb172e52a4/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|71f286901d5547b2a52894eb172e52a4|
|[research_memory/artifacts/bd4b35e481884331828886e23d649194/d72cae7e18cf42ef9a012e6344800586.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=research_memory/artifacts/bd4b35e481884331828886e23d649194/d72cae7e18cf42ef9a012e6344800586.json)|d52d4ac0bd5846cfc2a45ad92e64763a8201664e375904f09179689a86ffc4f5|71f286901d5547b2a52894eb172e52a4|
|[experiment_runs/7b2e9d9ef7034c3ebbc90d97387afda8/folds.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=experiment_runs/7b2e9d9ef7034c3ebbc90d97387afda8/folds.json)|67df63c56f6139bd06e51b9173fa3a29ff3f1829d5a702329052d8fa0e617734|7b2e9d9ef7034c3ebbc90d97387afda8|
|[experiment_runs/7b2e9d9ef7034c3ebbc90d97387afda8/results.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=experiment_runs/7b2e9d9ef7034c3ebbc90d97387afda8/results.json)|d19454ccf407b41457bbe51ac105b2fe333bbb939f8b415c082f2d6d7d571f52|7b2e9d9ef7034c3ebbc90d97387afda8|
|[experiment_runs/7b2e9d9ef7034c3ebbc90d97387afda8/selection_sets.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=experiment_runs/7b2e9d9ef7034c3ebbc90d97387afda8/selection_sets.json)|44be9e4e94363bfd092fde23c9de8a520dc5fbd85323eb69b931c6adce50760d|7b2e9d9ef7034c3ebbc90d97387afda8|
|[experiment_runs/7b2e9d9ef7034c3ebbc90d97387afda8/split_indices.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=experiment_runs/7b2e9d9ef7034c3ebbc90d97387afda8/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|7b2e9d9ef7034c3ebbc90d97387afda8|
|[research_memory/artifacts/bd4b35e481884331828886e23d649194/8677941329244081a2143eca8c86f18d.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=research_memory/artifacts/bd4b35e481884331828886e23d649194/8677941329244081a2143eca8c86f18d.json)|1026a9800f06dc084b3939bf7eb356139974147f7a0daaf4659212130192e52f|7b2e9d9ef7034c3ebbc90d97387afda8|
|[research_memory/artifacts/bd4b35e481884331828886e23d649194/595a1e02d4764b3cab1a06118a073023.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=research_memory/artifacts/bd4b35e481884331828886e23d649194/595a1e02d4764b3cab1a06118a073023.json)|c18176a61ccf52c364f6db27f9fc56c77796b88a492033046900c01f81298868|bd4b35e481884331828886e23d649194|
|[research_memory/artifacts/bd4b35e481884331828886e23d649194/d307fa515432414d81b4f7f1ac50e6db.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=research_memory/artifacts/bd4b35e481884331828886e23d649194/d307fa515432414d81b4f7f1ac50e6db.json)|ee6eac7be8a74ae998cca91182d53642f43ccf67153abae7c069f4dc46fbee9d|5348132b56314c64bd224f4244474459|
|[experiment_runs/5348132b56314c64bd224f4244474459/folds.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=experiment_runs/5348132b56314c64bd224f4244474459/folds.json)|54930e1e8ada79ee221d7bda89ce74c2007aaed90c4734d46f321fbc11b5dde1|5348132b56314c64bd224f4244474459|
|[experiment_runs/5348132b56314c64bd224f4244474459/results.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=experiment_runs/5348132b56314c64bd224f4244474459/results.json)|143e38a549c0e38c7f11136c2f0d89fd5426d29f04bccf9a814b9fdc17ec1491|5348132b56314c64bd224f4244474459|
|[experiment_runs/5348132b56314c64bd224f4244474459/selection_sets.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=experiment_runs/5348132b56314c64bd224f4244474459/selection_sets.json)|d061ca4aa87b33b9c4998a8bea6859998f307ed9ea227a71b119235cfa4dc3dd|5348132b56314c64bd224f4244474459|
|[experiment_runs/5348132b56314c64bd224f4244474459/split_indices.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=experiment_runs/5348132b56314c64bd224f4244474459/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|5348132b56314c64bd224f4244474459|
|[research_memory/artifacts/bd4b35e481884331828886e23d649194/0ee35ae788834dff91a0dbf27a97861d.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=research_memory/artifacts/bd4b35e481884331828886e23d649194/0ee35ae788834dff91a0dbf27a97861d.json)|40b9bbd861acbed67802dc4d28dfd54ff3899cf21546fe2d59a5fe08204c1f21|5348132b56314c64bd224f4244474459|
|[research_memory/artifacts/bd4b35e481884331828886e23d649194/55203f30fa4b43d2a7b7489ef8758bfb.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=research_memory/artifacts/bd4b35e481884331828886e23d649194/55203f30fa4b43d2a7b7489ef8758bfb.json)|8479eabe5c620969e34f724d1d19ff5c62e47a5199c82a22214ed39b01f01319|bd4b35e481884331828886e23d649194|
|[research_memory/artifacts/bd4b35e481884331828886e23d649194/0c9ed0fa9311448eb8cb59a11b52353a.json](/api/v1/agent/tasks/bd4b35e481884331828886e23d649194/artifacts?path=research_memory/artifacts/bd4b35e481884331828886e23d649194/0c9ed0fa9311448eb8cb59a11b52353a.json)|40742353306ce8c10f226882ac8006e77e833dd7817aa3a19ae0b71769f463af|bd4b35e481884331828886e23d649194|

## 复现
下载工件 ZIP，核对 manifest.json 中的 SHA-256。配置、随机种子、划分摘要及版本见实验 results.json 与 split_indices.json；源表达矩阵需按数据来源许可另行导入。
错误或终止原因：无。未达到的目标保留在目标评价中，不解释为成功。