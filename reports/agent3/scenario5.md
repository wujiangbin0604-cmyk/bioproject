# GeneScope 3.0 科研报告

任务：`83122848192546c8a306aceb2d51da0c`

科研目标：scenario5:引用历史实验生成科研报告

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
实验尝试：0；预留拟合次数：0；运行秒数：2.42

## 实验结果
|实验 ID|方法|模型|K|开发 CV Macro-F1|训练折 Jaccard|平均绝对相关|
|---|---|---|---:|---:|---:|---:|
|f6d6f9168a684f8396a3c252684c1f83|anova|linear_svc|20|0.951680|0.365079|0.578865|
|cfec9492706d443db3a321968a3d56a5|srg_v2|linear_svc|20|0.942810|0.398042|0.564343|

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
    },
    {
      "algorithm": "linear_svc",
      "macro_f1": 0.9428099114889621,
      "macro_f1_std": 0.040313881694101085,
      "n_features": 20,
      "jaccard_mean": 0.39804171988080034,
      "mean_abs_correlation": 0.5643427135527594,
      "fit_seconds": 3.6163314000004902,
      "model_id": "61d51dd79eea4558879b5e89489cd14f",
      "experiment_id": "cfec9492706d443db3a321968a3d56a5",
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
|[research_memory/artifacts/83122848192546c8a306aceb2d51da0c/9c6f0e726c754969b00be21e1fd404f6.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=research_memory/artifacts/83122848192546c8a306aceb2d51da0c/9c6f0e726c754969b00be21e1fd404f6.json)|40531619bfc7d01c9bf6c9a7f86dc0b83f032f0b43e87e1192b820c233ed305f|83122848192546c8a306aceb2d51da0c|
|[research_memory/artifacts/83122848192546c8a306aceb2d51da0c/51b853f4d0f84a2896a54d7765e535fa.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=research_memory/artifacts/83122848192546c8a306aceb2d51da0c/51b853f4d0f84a2896a54d7765e535fa.json)|c3dfeb97a1dd0027f0756da643e34dcfd0f6c6a1839876278b9203720275aef4|83122848192546c8a306aceb2d51da0c|
|[research_memory/artifacts/83122848192546c8a306aceb2d51da0c/adc819e7fc944e968983e2f20aefce2c.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=research_memory/artifacts/83122848192546c8a306aceb2d51da0c/adc819e7fc944e968983e2f20aefce2c.json)|b81c31c73a00edb7f18b71a16d008036b01da0073730086a078638275a4a9cb5|83122848192546c8a306aceb2d51da0c|
|[research_memory/artifacts/83122848192546c8a306aceb2d51da0c/0b807008ab1648a0857b7b9ac4bf2463.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=research_memory/artifacts/83122848192546c8a306aceb2d51da0c/0b807008ab1648a0857b7b9ac4bf2463.json)|90855ed57b7605c47dd29c5a0a96cdf92e5c15fb9b5c081070fa927cc76a3e13|83122848192546c8a306aceb2d51da0c|
|[research_memory/artifacts/83122848192546c8a306aceb2d51da0c/fbdae0b74d0c46308e5aee36971b5c8a.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=research_memory/artifacts/83122848192546c8a306aceb2d51da0c/fbdae0b74d0c46308e5aee36971b5c8a.json)|72f47800362c5afda238f6d2411c1432eeed1d20c58cdc6cb8b460072700f9ca|f6d6f9168a684f8396a3c252684c1f83|
|[experiment_runs/cfec9492706d443db3a321968a3d56a5/folds.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=experiment_runs/cfec9492706d443db3a321968a3d56a5/folds.json)|78f7cd194330ca6fe42aedf2b63abe7109c30df8136a72bee757fedae9da10b1|cfec9492706d443db3a321968a3d56a5|
|[experiment_runs/cfec9492706d443db3a321968a3d56a5/results.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=experiment_runs/cfec9492706d443db3a321968a3d56a5/results.json)|ee372182f79e9903bf5fd4302dd8d8bb8c10ce509b548557f3c4d8ecac814e07|cfec9492706d443db3a321968a3d56a5|
|[experiment_runs/cfec9492706d443db3a321968a3d56a5/selection_sets.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=experiment_runs/cfec9492706d443db3a321968a3d56a5/selection_sets.json)|44be9e4e94363bfd092fde23c9de8a520dc5fbd85323eb69b931c6adce50760d|cfec9492706d443db3a321968a3d56a5|
|[experiment_runs/cfec9492706d443db3a321968a3d56a5/split_indices.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=experiment_runs/cfec9492706d443db3a321968a3d56a5/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|cfec9492706d443db3a321968a3d56a5|
|[research_memory/artifacts/83122848192546c8a306aceb2d51da0c/cc2fee99759d4934911f231b07bacc7e.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=research_memory/artifacts/83122848192546c8a306aceb2d51da0c/cc2fee99759d4934911f231b07bacc7e.json)|b7751eb17a6ceb75c22d13ee69f3258d666347f5bf84cdfeeef1675555baa18a|cfec9492706d443db3a321968a3d56a5|
|[research_memory/artifacts/83122848192546c8a306aceb2d51da0c/aefcb3c5354447f7a6281f82978c29cc.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=research_memory/artifacts/83122848192546c8a306aceb2d51da0c/aefcb3c5354447f7a6281f82978c29cc.json)|5adbe62e36cb36dd8fd3fd401753210d75a4d109694cc800cf54565f289cccfe|83122848192546c8a306aceb2d51da0c|
|[research_memory/artifacts/83122848192546c8a306aceb2d51da0c/1204f582af7d437cbeba4c4ed9a5457b.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=research_memory/artifacts/83122848192546c8a306aceb2d51da0c/1204f582af7d437cbeba4c4ed9a5457b.json)|8d7c0839f1a3ff56d57286c5edbd61eaf3c569a7a737f4bc6543642f999a2845|f6d6f9168a684f8396a3c252684c1f83|
|[experiment_runs/f6d6f9168a684f8396a3c252684c1f83/folds.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=experiment_runs/f6d6f9168a684f8396a3c252684c1f83/folds.json)|0a33f39ba12a11bce251f86d18c99769351080993ce24ed5db295ef2fc4321e9|f6d6f9168a684f8396a3c252684c1f83|
|[experiment_runs/f6d6f9168a684f8396a3c252684c1f83/results.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=experiment_runs/f6d6f9168a684f8396a3c252684c1f83/results.json)|1b2e1da395c7c76f6503a9708d10e572735f96651fd37ab2e0ed30d663185cf1|f6d6f9168a684f8396a3c252684c1f83|
|[experiment_runs/f6d6f9168a684f8396a3c252684c1f83/selection_sets.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=experiment_runs/f6d6f9168a684f8396a3c252684c1f83/selection_sets.json)|d061ca4aa87b33b9c4998a8bea6859998f307ed9ea227a71b119235cfa4dc3dd|f6d6f9168a684f8396a3c252684c1f83|
|[experiment_runs/f6d6f9168a684f8396a3c252684c1f83/split_indices.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=experiment_runs/f6d6f9168a684f8396a3c252684c1f83/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|f6d6f9168a684f8396a3c252684c1f83|
|[research_memory/artifacts/83122848192546c8a306aceb2d51da0c/ac42e8d8667a485187b265f8618a929a.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=research_memory/artifacts/83122848192546c8a306aceb2d51da0c/ac42e8d8667a485187b265f8618a929a.json)|62fd316a16564e701c4b3bf48323ad7ca860583a53732673f2c40831cab0c9ac|f6d6f9168a684f8396a3c252684c1f83|
|[research_memory/artifacts/83122848192546c8a306aceb2d51da0c/b756289705434eb08e54466dc7024efa.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=research_memory/artifacts/83122848192546c8a306aceb2d51da0c/b756289705434eb08e54466dc7024efa.json)|072f1a2f9bd909eabf7d43cd938cf59ca7cc856deb8d10237dbf49e10b7815a9|83122848192546c8a306aceb2d51da0c|
|[research_memory/artifacts/83122848192546c8a306aceb2d51da0c/87f89810cf274c09b1c13a281ecdd214.json](/api/v1/agent/tasks/83122848192546c8a306aceb2d51da0c/artifacts?path=research_memory/artifacts/83122848192546c8a306aceb2d51da0c/87f89810cf274c09b1c13a281ecdd214.json)|4cf5def2f239a1ecc3b8bad1426ce3cc7016cab89a8dfb4b39af903ebe1fbe67|83122848192546c8a306aceb2d51da0c|

## 复现
下载工件 ZIP，核对 manifest.json 中的 SHA-256。配置、随机种子、划分摘要及版本见实验 results.json 与 split_indices.json；源表达矩阵需按数据来源许可另行导入。
错误或终止原因：无。未达到的目标保留在目标评价中，不解释为成功。