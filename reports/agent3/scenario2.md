# GeneScope 3.0 科研报告

任务：`e0e51370f7944942bca1e614394d89b3`

科研目标：scenario2:指定特征预算比较筛选方法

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
实验尝试：2；预留拟合次数：8；运行秒数：22.30

## 实验结果
|实验 ID|方法|模型|K|开发 CV Macro-F1|训练折 Jaccard|平均绝对相关|
|---|---|---|---:|---:|---:|---:|
|f6d6f9168a684f8396a3c252684c1f83|anova|linear_svc|20|0.951680|0.365079|0.578865|
|cfec9492706d443db3a321968a3d56a5|srg_v2|linear_svc|20|0.942810|0.398042|0.564343|
|03ea52d1b5764af2a210eb2404f4f77e|mrmr|linear_svc|20|0.904772|0.165266|0.573845|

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
    },
    {
      "algorithm": "linear_svc",
      "macro_f1": 0.9047721055460993,
      "macro_f1_std": 0.014422575453679053,
      "n_features": 20,
      "jaccard_mean": 0.16526610644257703,
      "mean_abs_correlation": 0.5738451056610826,
      "fit_seconds": 6.080376000001706,
      "model_id": "803be91a16b34ab98b3654e2ddc04277",
      "experiment_id": "03ea52d1b5764af2a210eb2404f4f77e",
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
|[research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/73bc4383c67449faafab0f06d38f1b9b.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/73bc4383c67449faafab0f06d38f1b9b.json)|40531619bfc7d01c9bf6c9a7f86dc0b83f032f0b43e87e1192b820c233ed305f|e0e51370f7944942bca1e614394d89b3|
|[research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/057c288eea694718a47a0f6664dd4249.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/057c288eea694718a47a0f6664dd4249.json)|c3dfeb97a1dd0027f0756da643e34dcfd0f6c6a1839876278b9203720275aef4|e0e51370f7944942bca1e614394d89b3|
|[research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/95b3e608afc644239687ee77e80c8f27.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/95b3e608afc644239687ee77e80c8f27.json)|b81c31c73a00edb7f18b71a16d008036b01da0073730086a078638275a4a9cb5|e0e51370f7944942bca1e614394d89b3|
|[research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/1f4e628d1f71444093dbff85f66513f3.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/1f4e628d1f71444093dbff85f66513f3.json)|90855ed57b7605c47dd29c5a0a96cdf92e5c15fb9b5c081070fa927cc76a3e13|e0e51370f7944942bca1e614394d89b3|
|[research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/fd9701a0a5164235b651c451c4a888be.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/fd9701a0a5164235b651c451c4a888be.json)|72f47800362c5afda238f6d2411c1432eeed1d20c58cdc6cb8b460072700f9ca|f6d6f9168a684f8396a3c252684c1f83|
|[experiment_runs/cfec9492706d443db3a321968a3d56a5/folds.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=experiment_runs/cfec9492706d443db3a321968a3d56a5/folds.json)|78f7cd194330ca6fe42aedf2b63abe7109c30df8136a72bee757fedae9da10b1|cfec9492706d443db3a321968a3d56a5|
|[experiment_runs/cfec9492706d443db3a321968a3d56a5/results.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=experiment_runs/cfec9492706d443db3a321968a3d56a5/results.json)|ee372182f79e9903bf5fd4302dd8d8bb8c10ce509b548557f3c4d8ecac814e07|cfec9492706d443db3a321968a3d56a5|
|[experiment_runs/cfec9492706d443db3a321968a3d56a5/selection_sets.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=experiment_runs/cfec9492706d443db3a321968a3d56a5/selection_sets.json)|44be9e4e94363bfd092fde23c9de8a520dc5fbd85323eb69b931c6adce50760d|cfec9492706d443db3a321968a3d56a5|
|[experiment_runs/cfec9492706d443db3a321968a3d56a5/split_indices.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=experiment_runs/cfec9492706d443db3a321968a3d56a5/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|cfec9492706d443db3a321968a3d56a5|
|[research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/5cbfb7297c1e4fdda04aba36c1a49c7e.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/5cbfb7297c1e4fdda04aba36c1a49c7e.json)|cdcde889bc4b91067fdff9fe13671828a45526beeca6e6057d6aaa69ec32a6f5|cfec9492706d443db3a321968a3d56a5|
|[experiment_runs/03ea52d1b5764af2a210eb2404f4f77e/folds.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=experiment_runs/03ea52d1b5764af2a210eb2404f4f77e/folds.json)|41e9d0260f63c7ef7cd74eb5824b5123db9a4286e48cfe7f97f7c37e6abcea80|03ea52d1b5764af2a210eb2404f4f77e|
|[experiment_runs/03ea52d1b5764af2a210eb2404f4f77e/results.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=experiment_runs/03ea52d1b5764af2a210eb2404f4f77e/results.json)|4079f03ef3d99d47639995cdf4dd7b80439484a282f98463ced8f366d2945df3|03ea52d1b5764af2a210eb2404f4f77e|
|[experiment_runs/03ea52d1b5764af2a210eb2404f4f77e/selection_sets.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=experiment_runs/03ea52d1b5764af2a210eb2404f4f77e/selection_sets.json)|13c44654c6e43255840e8d49dbf89b95e2a6728e292f231fd0978f9fc4156d38|03ea52d1b5764af2a210eb2404f4f77e|
|[experiment_runs/03ea52d1b5764af2a210eb2404f4f77e/split_indices.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=experiment_runs/03ea52d1b5764af2a210eb2404f4f77e/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|03ea52d1b5764af2a210eb2404f4f77e|
|[research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/1ba2285bf4e84419ba7736d1f3a46b0f.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/1ba2285bf4e84419ba7736d1f3a46b0f.json)|30f4e4e043fd9ab3225e78d80dc05145135fb320c183327ce2e75a1a9947d429|03ea52d1b5764af2a210eb2404f4f77e|
|[research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/76a57f3a7b9f44abb8951538ab0dc019.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/76a57f3a7b9f44abb8951538ab0dc019.json)|090b08d489162268c07007aef863e93a94c9db04dd0dfb5a78405db6c0fa3531|e0e51370f7944942bca1e614394d89b3|
|[research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/bb6448d9706d4fffa44b882a0b82ebfc.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/bb6448d9706d4fffa44b882a0b82ebfc.json)|8d7c0839f1a3ff56d57286c5edbd61eaf3c569a7a737f4bc6543642f999a2845|f6d6f9168a684f8396a3c252684c1f83|
|[experiment_runs/f6d6f9168a684f8396a3c252684c1f83/folds.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=experiment_runs/f6d6f9168a684f8396a3c252684c1f83/folds.json)|0a33f39ba12a11bce251f86d18c99769351080993ce24ed5db295ef2fc4321e9|f6d6f9168a684f8396a3c252684c1f83|
|[experiment_runs/f6d6f9168a684f8396a3c252684c1f83/results.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=experiment_runs/f6d6f9168a684f8396a3c252684c1f83/results.json)|1b2e1da395c7c76f6503a9708d10e572735f96651fd37ab2e0ed30d663185cf1|f6d6f9168a684f8396a3c252684c1f83|
|[experiment_runs/f6d6f9168a684f8396a3c252684c1f83/selection_sets.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=experiment_runs/f6d6f9168a684f8396a3c252684c1f83/selection_sets.json)|d061ca4aa87b33b9c4998a8bea6859998f307ed9ea227a71b119235cfa4dc3dd|f6d6f9168a684f8396a3c252684c1f83|
|[experiment_runs/f6d6f9168a684f8396a3c252684c1f83/split_indices.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=experiment_runs/f6d6f9168a684f8396a3c252684c1f83/split_indices.json)|77022ce376f7ef7f5f3f0864e49f7c7585df4cb47a37411125414b1b74c03471|f6d6f9168a684f8396a3c252684c1f83|
|[research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/a3d81ae8d5234b8ca9709d82b51c0da9.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/a3d81ae8d5234b8ca9709d82b51c0da9.json)|62fd316a16564e701c4b3bf48323ad7ca860583a53732673f2c40831cab0c9ac|f6d6f9168a684f8396a3c252684c1f83|
|[research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/11caed442d5e4cbfb7ccb5bc45de9f24.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/11caed442d5e4cbfb7ccb5bc45de9f24.json)|6cd0a248e4040af424e10f315add2963c510b0625c41c96b925ae045cf3a59c8|e0e51370f7944942bca1e614394d89b3|
|[research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/3f369cea5c6a430c8dba766bed3926ae.json](/api/v1/agent/tasks/e0e51370f7944942bca1e614394d89b3/artifacts?path=research_memory/artifacts/e0e51370f7944942bca1e614394d89b3/3f369cea5c6a430c8dba766bed3926ae.json)|06a1f8acf126f51894cef6163e16bb05cc8d7b899cedf6f659d167f614c738d0|e0e51370f7944942bca1e614394d89b3|

## 复现
下载工件 ZIP，核对 manifest.json 中的 SHA-256。配置、随机种子、划分摘要及版本见实验 results.json 与 split_indices.json；源表达矩阵需按数据来源许可另行导入。
错误或终止原因：无。未达到的目标保留在目标评价中，不解释为成功。