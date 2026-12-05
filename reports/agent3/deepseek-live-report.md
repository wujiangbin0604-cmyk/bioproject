# GeneScope 3.0 科研报告

任务：`c831223ba320403e9380ddf52fd97482`

科研目标：核验GSE45827数据来源和质量，使用ANOVA Top20与LinearSVC完成一次3折内部交叉验证。完成后读取真实结果，生成科研报告并导出工件，不要重复训练。

数据集：gse45827；版本：214fa88857063900

决策提供商：openai-compatible；搜索模式：adaptive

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
  "max_seconds": 300,
  "max_tool_calls": 16,
  "max_fits": 8
}
```
实验尝试：1；预留拟合次数：4；运行秒数：30.50

## 实验结果
|实验 ID|方法|模型|K|开发 CV Macro-F1|训练折 Jaccard|平均绝对相关|
|---|---|---|---:|---:|---:|---:|
|73125337c0f147bcb810d96f287a72da|anova|linear_svc|20|0.951680|0.365079|0.578865|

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
    "fit_seconds": 0.33295619999989867,
    "model_id": "58f17cbdb1db48ae9890dc878e26df8a",
    "experiment_id": "73125337c0f147bcb810d96f287a72da",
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
      "fit_seconds": 0.33295619999989867,
      "model_id": "58f17cbdb1db48ae9890dc878e26df8a",
      "experiment_id": "73125337c0f147bcb810d96f287a72da",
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
- I'll start by inspecting the dataset source and then verify data quality.
- 数据集来源和质量已在 inspect_dataset 返回中确认。现在做一次独立的质量核验调用。
- 来源与质量已核验：GSE45827（GPL570，GC-RMA 官方预处理，130 样本×29873 探针，四类分层平衡，无缺失/重复/常量特征，已排除 25 个正常与细胞系样本）。现在按要求只跑一次 3 折 CV。
- 实验已完成（macro F1 0.9517 ± 0.0460，超过 0.85 目标），现在按要求读取真实结果，不重复训练。
- 已读取真实结果，现在生成报告并导出工件。
- 从未调用的状态看，报告已生成。现在导出工件。

## 扰动结果

## 证据引用
|工件|SHA-256|实验 ID|
|---|---|---|
|[research_memory/artifacts/c831223ba320403e9380ddf52fd97482/b90ccff02d6748319d8c6e3c6ef1829f.json](/api/v1/agent/tasks/c831223ba320403e9380ddf52fd97482/artifacts?path=research_memory/artifacts/c831223ba320403e9380ddf52fd97482/b90ccff02d6748319d8c6e3c6ef1829f.json)|c3dfeb97a1dd0027f0756da643e34dcfd0f6c6a1839876278b9203720275aef4|c831223ba320403e9380ddf52fd97482|
|[research_memory/artifacts/c831223ba320403e9380ddf52fd97482/12e04749d7394b788b52f08940f62bb7.json](/api/v1/agent/tasks/c831223ba320403e9380ddf52fd97482/artifacts?path=research_memory/artifacts/c831223ba320403e9380ddf52fd97482/12e04749d7394b788b52f08940f62bb7.json)|b81c31c73a00edb7f18b71a16d008036b01da0073730086a078638275a4a9cb5|c831223ba320403e9380ddf52fd97482|
|[research_memory/artifacts/c831223ba320403e9380ddf52fd97482/b1f94de797b8407e9fdf827bbd599990.json](/api/v1/agent/tasks/c831223ba320403e9380ddf52fd97482/artifacts?path=research_memory/artifacts/c831223ba320403e9380ddf52fd97482/b1f94de797b8407e9fdf827bbd599990.json)|72398930b0ab25c835682ccbc08cd3bbcb3319f41624f68e03045b585bfed12e|73125337c0f147bcb810d96f287a72da|
|[experiment_runs/73125337c0f147bcb810d96f287a72da/folds.json](/api/v1/agent/tasks/c831223ba320403e9380ddf52fd97482/artifacts?path=experiment_runs/73125337c0f147bcb810d96f287a72da/folds.json)|422f54763469a9c800a2ea34d2aa3dd7ec6ac944e18135098188928495b5c236|73125337c0f147bcb810d96f287a72da|
|[experiment_runs/73125337c0f147bcb810d96f287a72da/results.json](/api/v1/agent/tasks/c831223ba320403e9380ddf52fd97482/artifacts?path=experiment_runs/73125337c0f147bcb810d96f287a72da/results.json)|bd71e7a5dbcf5cc35715d44a528329d2b92f084d86acd4474109374023c70763|73125337c0f147bcb810d96f287a72da|
|[experiment_runs/73125337c0f147bcb810d96f287a72da/selection_sets.json](/api/v1/agent/tasks/c831223ba320403e9380ddf52fd97482/artifacts?path=experiment_runs/73125337c0f147bcb810d96f287a72da/selection_sets.json)|d061ca4aa87b33b9c4998a8bea6859998f307ed9ea227a71b119235cfa4dc3dd|73125337c0f147bcb810d96f287a72da|
|[experiment_runs/73125337c0f147bcb810d96f287a72da/split_indices.json](/api/v1/agent/tasks/c831223ba320403e9380ddf52fd97482/artifacts?path=experiment_runs/73125337c0f147bcb810d96f287a72da/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|73125337c0f147bcb810d96f287a72da|
|[research_memory/artifacts/c831223ba320403e9380ddf52fd97482/d1499bc5ab084439b56100ce5556f0d6.json](/api/v1/agent/tasks/c831223ba320403e9380ddf52fd97482/artifacts?path=research_memory/artifacts/c831223ba320403e9380ddf52fd97482/d1499bc5ab084439b56100ce5556f0d6.json)|0576e4a2a71a67fb0ee497458fb381bdc9027ddb25e8738c7859f2f8910ae5a9|73125337c0f147bcb810d96f287a72da|
|[research_memory/artifacts/c831223ba320403e9380ddf52fd97482/b417859659f945008d6f9bfe5ba51089.json](/api/v1/agent/tasks/c831223ba320403e9380ddf52fd97482/artifacts?path=research_memory/artifacts/c831223ba320403e9380ddf52fd97482/b417859659f945008d6f9bfe5ba51089.json)|bde3268a720b7f854129c6fada589028ffcb8a7b5f733a32e7702834b9bd31df|c831223ba320403e9380ddf52fd97482|
|[research_memory/artifacts/c831223ba320403e9380ddf52fd97482/394d07d811df4a2a91abd1aefa72d371.json](/api/v1/agent/tasks/c831223ba320403e9380ddf52fd97482/artifacts?path=research_memory/artifacts/c831223ba320403e9380ddf52fd97482/394d07d811df4a2a91abd1aefa72d371.json)|1ecf7378403f1322494a56da4147c5fcc6635fb180a5d2c3afbd9c9db655f3a1|c831223ba320403e9380ddf52fd97482|

## 复现
下载工件 ZIP，核对 manifest.json 中的 SHA-256。配置、随机种子、划分摘要及版本见实验 results.json 与 split_indices.json；源表达矩阵需按数据来源许可另行导入。
错误或终止原因：无。未达到的目标保留在目标评价中，不解释为成功。