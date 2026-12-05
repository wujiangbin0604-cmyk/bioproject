# GeneScope 3.0 科研报告

任务：`81017081f08b4021b626338fabe1406d`

科研目标：reproduction:同数据版本配置复用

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
实验尝试：0；预留拟合次数：0；运行秒数：2.97

## 实验结果
|实验 ID|方法|模型|K|开发 CV Macro-F1|训练折 Jaccard|平均绝对相关|
|---|---|---|---:|---:|---:|---:|
|f78a9af0a497421cad791ca55cdbd76e|anova|linear_svc|20|0.951680|0.365079|0.578865|
|df9f79bf6fef4d03a0aea4dfde37f429|anova|linear_svc|10|0.925364|0.277778|0.561865|
|12b500379f704c6bae367571d4cbffef|variance|linear_svc|20|0.778080|0.794341|0.350591|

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
    "fit_seconds": 0.32863519999955315,
    "model_id": "9ade090212274650a0203fc890d8744f",
    "experiment_id": "f78a9af0a497421cad791ca55cdbd76e",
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
      "fit_seconds": 0.32863519999955315,
      "model_id": "9ade090212274650a0203fc890d8744f",
      "experiment_id": "f78a9af0a497421cad791ca55cdbd76e",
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
      "fit_seconds": 0.3316037000004144,
      "model_id": "48e5d20a08684800b2a2da7549616da4",
      "experiment_id": "df9f79bf6fef4d03a0aea4dfde37f429",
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
      "fit_seconds": 0.1966805000010936,
      "model_id": "fcf80e0c03da4d49a74fd3b1c97bfaff",
      "experiment_id": "12b500379f704c6bae367571d4cbffef",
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
|[research_memory/artifacts/81017081f08b4021b626338fabe1406d/9ca50bcc98bd45c0980c63b16a391051.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=research_memory/artifacts/81017081f08b4021b626338fabe1406d/9ca50bcc98bd45c0980c63b16a391051.json)|40531619bfc7d01c9bf6c9a7f86dc0b83f032f0b43e87e1192b820c233ed305f|81017081f08b4021b626338fabe1406d|
|[research_memory/artifacts/81017081f08b4021b626338fabe1406d/a4257d6445ff484ba66ef073ddc0112b.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=research_memory/artifacts/81017081f08b4021b626338fabe1406d/a4257d6445ff484ba66ef073ddc0112b.json)|c3dfeb97a1dd0027f0756da643e34dcfd0f6c6a1839876278b9203720275aef4|81017081f08b4021b626338fabe1406d|
|[research_memory/artifacts/81017081f08b4021b626338fabe1406d/098930e301de4b09a7938bb84e85a603.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=research_memory/artifacts/81017081f08b4021b626338fabe1406d/098930e301de4b09a7938bb84e85a603.json)|b81c31c73a00edb7f18b71a16d008036b01da0073730086a078638275a4a9cb5|81017081f08b4021b626338fabe1406d|
|[research_memory/artifacts/81017081f08b4021b626338fabe1406d/18a4b61ceaff48b7801179af3539f59c.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=research_memory/artifacts/81017081f08b4021b626338fabe1406d/18a4b61ceaff48b7801179af3539f59c.json)|90855ed57b7605c47dd29c5a0a96cdf92e5c15fb9b5c081070fa927cc76a3e13|81017081f08b4021b626338fabe1406d|
|[research_memory/artifacts/81017081f08b4021b626338fabe1406d/ceadfdae8f844023b2fa5b40fee2520e.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=research_memory/artifacts/81017081f08b4021b626338fabe1406d/ceadfdae8f844023b2fa5b40fee2520e.json)|08b7ba34353455cc56e53f1e12898d43e1d720491f255198b0597bc0953b479f|f78a9af0a497421cad791ca55cdbd76e|
|[experiment_runs/df9f79bf6fef4d03a0aea4dfde37f429/folds.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=experiment_runs/df9f79bf6fef4d03a0aea4dfde37f429/folds.json)|a192a562c5634d363c33fc97fd918787c287f1e0795b74c14e38e480334b08a6|df9f79bf6fef4d03a0aea4dfde37f429|
|[experiment_runs/df9f79bf6fef4d03a0aea4dfde37f429/results.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=experiment_runs/df9f79bf6fef4d03a0aea4dfde37f429/results.json)|748ad6d6d16f66a99768486c9490a16dc0bdcf43b096bdab036a0b991799965b|df9f79bf6fef4d03a0aea4dfde37f429|
|[experiment_runs/df9f79bf6fef4d03a0aea4dfde37f429/selection_sets.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=experiment_runs/df9f79bf6fef4d03a0aea4dfde37f429/selection_sets.json)|9a4113b8b352af154683a39c8c05731dec72e42bb8e25d24683b8871e70b6bba|df9f79bf6fef4d03a0aea4dfde37f429|
|[experiment_runs/df9f79bf6fef4d03a0aea4dfde37f429/split_indices.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=experiment_runs/df9f79bf6fef4d03a0aea4dfde37f429/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|df9f79bf6fef4d03a0aea4dfde37f429|
|[research_memory/artifacts/81017081f08b4021b626338fabe1406d/7a13758618b64c629f13bf73e566af54.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=research_memory/artifacts/81017081f08b4021b626338fabe1406d/7a13758618b64c629f13bf73e566af54.json)|d38c60462a30d1ad095984ccdc0a37db6e7d63e234b91db8c60bca8c96b509d3|df9f79bf6fef4d03a0aea4dfde37f429|
|[experiment_runs/12b500379f704c6bae367571d4cbffef/folds.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=experiment_runs/12b500379f704c6bae367571d4cbffef/folds.json)|974f4609a59266f8d33097450d1b42a6b75bb4fdb620253fc4d80c11dfe00db1|12b500379f704c6bae367571d4cbffef|
|[experiment_runs/12b500379f704c6bae367571d4cbffef/results.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=experiment_runs/12b500379f704c6bae367571d4cbffef/results.json)|174257f33cf7cbc56e5edec1c45daee9d4401eda4baf8bece29f4ae27d253db7|12b500379f704c6bae367571d4cbffef|
|[experiment_runs/12b500379f704c6bae367571d4cbffef/selection_sets.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=experiment_runs/12b500379f704c6bae367571d4cbffef/selection_sets.json)|e45e5179c5eba7504de5a6578e2baf3869ac02549a648a752573d80b294cb711|12b500379f704c6bae367571d4cbffef|
|[experiment_runs/12b500379f704c6bae367571d4cbffef/split_indices.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=experiment_runs/12b500379f704c6bae367571d4cbffef/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|12b500379f704c6bae367571d4cbffef|
|[research_memory/artifacts/81017081f08b4021b626338fabe1406d/952394459536467a9f0e669574d944c7.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=research_memory/artifacts/81017081f08b4021b626338fabe1406d/952394459536467a9f0e669574d944c7.json)|4b233ee3512133ae2924db807b42b83772b55e95577a5a2a5248edbf15ac0db5|12b500379f704c6bae367571d4cbffef|
|[research_memory/artifacts/81017081f08b4021b626338fabe1406d/92ae9a2d82d14b2397359e1bc6132c6e.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=research_memory/artifacts/81017081f08b4021b626338fabe1406d/92ae9a2d82d14b2397359e1bc6132c6e.json)|8546881e67311a9579b77c54cde020d93f5b055fd78932452112f0a7e1ef8339|81017081f08b4021b626338fabe1406d|
|[research_memory/artifacts/81017081f08b4021b626338fabe1406d/3f6858fd342c42198aa766d720665d68.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=research_memory/artifacts/81017081f08b4021b626338fabe1406d/3f6858fd342c42198aa766d720665d68.json)|f882d394e85cff832768943a54f87f6b0921c56ade1055d8389328733bed0e4d|f78a9af0a497421cad791ca55cdbd76e|
|[experiment_runs/f78a9af0a497421cad791ca55cdbd76e/folds.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=experiment_runs/f78a9af0a497421cad791ca55cdbd76e/folds.json)|5287e060f9101ad2668413785a23c59cb0202639002e211e422a3687bbd2d431|f78a9af0a497421cad791ca55cdbd76e|
|[experiment_runs/f78a9af0a497421cad791ca55cdbd76e/results.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=experiment_runs/f78a9af0a497421cad791ca55cdbd76e/results.json)|4780e91eb51ba52ed3ed0c025977cae9bc5e5c8427a92da5e9e2304cad843eea|f78a9af0a497421cad791ca55cdbd76e|
|[experiment_runs/f78a9af0a497421cad791ca55cdbd76e/selection_sets.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=experiment_runs/f78a9af0a497421cad791ca55cdbd76e/selection_sets.json)|d061ca4aa87b33b9c4998a8bea6859998f307ed9ea227a71b119235cfa4dc3dd|f78a9af0a497421cad791ca55cdbd76e|
|[experiment_runs/f78a9af0a497421cad791ca55cdbd76e/split_indices.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=experiment_runs/f78a9af0a497421cad791ca55cdbd76e/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|f78a9af0a497421cad791ca55cdbd76e|
|[research_memory/artifacts/81017081f08b4021b626338fabe1406d/376906ce5a3e410eabebac73566df23c.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=research_memory/artifacts/81017081f08b4021b626338fabe1406d/376906ce5a3e410eabebac73566df23c.json)|bf675156eacb5710898551251ac44bb6dffba40ac7d38e115834031a8fe4da7c|f78a9af0a497421cad791ca55cdbd76e|
|[research_memory/artifacts/81017081f08b4021b626338fabe1406d/9cb9303ee4d54c3dacf0df33dbca2518.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=research_memory/artifacts/81017081f08b4021b626338fabe1406d/9cb9303ee4d54c3dacf0df33dbca2518.json)|928faf903640a78ed45095d776401ae390e6d38a963aefbad28e3f384524f568|81017081f08b4021b626338fabe1406d|
|[research_memory/artifacts/81017081f08b4021b626338fabe1406d/bfa78b5b93624e659045bedaec0368ba.json](/api/v1/agent/tasks/81017081f08b4021b626338fabe1406d/artifacts?path=research_memory/artifacts/81017081f08b4021b626338fabe1406d/bfa78b5b93624e659045bedaec0368ba.json)|7a657c9c5803ab04bb4ecc51a898e248527df9b42030940f69402ef5194a05d3|81017081f08b4021b626338fabe1406d|

## 复现
下载工件 ZIP，核对 manifest.json 中的 SHA-256。配置、随机种子、划分摘要及版本见实验 results.json 与 split_indices.json；源表达矩阵需按数据来源许可另行导入。
错误或终止原因：无。未达到的目标保留在目标评价中，不解释为成功。