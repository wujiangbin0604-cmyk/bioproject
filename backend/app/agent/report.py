import json
import zipfile
from .memory import dumps

class ReportGenerator:
    def __init__(self, project, memory, evidence):
        self.project, self.memory, self.evidence=project,memory,evidence

    def generate(self, key):
        s=self.memory.get(key)
        folder=self.memory.root/'artifacts'/key
        folder.mkdir(parents=True,exist_ok=True)
        lines=['# GeneScope 3.0 科研报告', '', f"任务：`{key}`", '\n## Research Objective', f"\n科研目标：{s['request']['goal']}",
            '\n## Data and Methods', f"\n数据集：{s['dataset_id']}；版本：{s['dataset_version']}",
            f"\n决策提供商：{s['provider']}；搜索模式：{s['request']['mode']}",
            '分类管线在各训练折内拟合特征选择与标准化；候选按开发侧交叉验证评价。',
            '\n## Experimental Configuration', '```json',json.dumps(s['request']['constraints'],ensure_ascii=False,indent=2),'```',
            f"实验尝试：{s['experiment_attempts']}；预留拟合次数：{s['used_fits']}；运行秒数：{s['elapsed_seconds']:.2f}",
            '\n## Results', '|实验 ID|方法|模型|K|开发 CV Macro-F1|训练折 Jaccard|平均绝对相关|', '|---|---|---|---:|---:|---:|---:|']
        for e in s['experiments']:
            for r in e['results']:
                fmt=lambda n:'未计算' if n is None else f'{n:.6f}'
                lines.append(f"|{e['experiment_id']}|{e['configuration']['selection']}|{r['algorithm']}|{r['n_features']}|{fmt(r['macro_f1'])}|{fmt(r['jaccard_mean'])}|{fmt(r['mean_abs_correlation'])}|")
        lines += ['\n### 扰动结果']
        for call in s['calls']:
            if call['name']=='evaluate_robustness' and call['status']=='completed':
                lines += [f"实验 `{call['output']['experiment_id']}`",'```json',json.dumps(call['output']['curves'],ensure_ascii=False,indent=2),'```']
        lines+=['\n### 目标评价', '```json',json.dumps(s['evaluation'],ensure_ascii=False,indent=2),'```', '\n## Discussion']
        if s.get('search_guidance'):
            lines+=['\n### 搜索阶段与预算', '```json',json.dumps(s['search_guidance'],ensure_ascii=False,indent=2),'```']
        lines += [f"- {d}" for d in s['decisions']]
        lines += ['\n## Limitations',
                  '自动搜索复用内部验证，最佳开发分数存在选择乐观偏差；CV 折相关，Jaccard 描述训练折名单重合。外部队列验证尚待开展。']
        if s['dataset_id'] == 'pancan':
            lines += ['搜索限定为固定 640 例开发样本；161 例历史保留值由独立评价流程管理，原保留样本存在早期探索接触。']
        if any(c['name']=='evaluate_robustness' and c['status']=='completed' for c in s['calls']):
            lines += ['扰动限于模拟高斯噪声与整列缺失，缩放和替换参数来自训练折；真实缺失机制与跨平台迁移仍需验证。']
        lines += ['\n## Conclusion',
                  f"目标评价与终止状态见上述记录。错误或终止原因：{s.get('error') or '无'}。"]
        lines+=['\n## Reproducibility', '\n### 证据引用', '|工件|SHA-256|实验 ID|', '|---|---|---|']
        lines += [f"|[{e['path']}](/api/v1/agent/tasks/{key}/artifacts?path={e['path']})|{e['sha256']}|{e.get('experiment_id') or key}|" for e in s['evidence'] if not e['path'].endswith(('report.md','.zip'))]
        lines += ['\n### 复现步骤', '下载工件 ZIP，核对 manifest.json 中的 SHA-256。配置、随机种子、划分摘要及版本见实验 results.json 与 split_indices.json；源表达矩阵需按数据来源许可另行导入。',
                  '目标达成情况按目标评价逐项报告。']
        path=folder/'report.md'
        path.write_text('\n'.join(lines),encoding='utf-8')
        return path

    def export(self,key):
        s=self.memory.get(key)
        folder=self.memory.root/'artifacts'/key
        folder.mkdir(parents=True,exist_ok=True)
        path=folder/'research_artifacts.zip'
        manifest=[]
        with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as archive:
            for e in s['evidence']:
                if e['path'].endswith('.zip'):
                    continue
                source=self.evidence.resolve(key,e['path'])
                archive.write(source,e['path'])
                manifest.append(e)
            archive.writestr('manifest.json',dumps(manifest))
            archive.writestr('task.json',dumps(s))
        return path
