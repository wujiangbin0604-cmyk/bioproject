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
        lines=['# GeneScope 3.0 科研报告', '', f"任务：`{key}`", f"\n科研目标：{s['request']['goal']}",
            f"\n数据集：{s['dataset_id']}；版本：{s['dataset_version']}",
            f"\n决策提供商：{s['provider']}；搜索模式：{s['request']['mode']}",
            '\n## 协议与解释范围',
            '策略选择仅使用允许的开发数据内交叉验证。PANCAN 161 例保留值不读取；GEO 沿用官方适配器及患者分组。',
            '自适应搜索复用内部验证，最优分数可能存在选择乐观偏差，不能作为独立泛化或临床有效性证据。CV 折相关，稳定性为训练折名单的描述性 Jaccard。',
            '扰动仅为模拟噪声和整列缺失，不能替代外部队列验证；缺失替换和缩放参数均来自对应训练折。',
            '\n## 预算与目标', '```json',json.dumps(s['request']['constraints'],ensure_ascii=False,indent=2),'```',
            f"实验尝试：{s['experiment_attempts']}；预留拟合次数：{s['used_fits']}；运行秒数：{s['elapsed_seconds']:.2f}",
            '\n## 实验结果', '|实验 ID|方法|模型|K|开发 CV Macro-F1|训练折 Jaccard|平均绝对相关|', '|---|---|---|---:|---:|---:|---:|']
        for e in s['experiments']:
            for r in e['results']:
                fmt=lambda n:'未计算' if n is None else f'{n:.6f}'
                lines.append(f"|{e['experiment_id']}|{e['configuration']['selection']}|{r['algorithm']}|{r['n_features']}|{fmt(r['macro_f1'])}|{fmt(r['jaccard_mean'])}|{fmt(r['mean_abs_correlation'])}|")
        lines+=['\n## 目标评价', '```json',json.dumps(s['evaluation'],ensure_ascii=False,indent=2),'```', '\n## 决策记录']
        if s.get('search_guidance'):
            lines+=['\n## 搜索阶段与预算', '```json',json.dumps(s['search_guidance'],ensure_ascii=False,indent=2),'```']
        lines += [f"- {d}" for d in s['decisions']]
        lines += ['\n## 扰动结果']
        for call in s['calls']:
            if call['name']=='evaluate_robustness' and call['status']=='completed':
                lines += [f"实验 `{call['output']['experiment_id']}`",'```json',json.dumps(call['output']['curves'],ensure_ascii=False,indent=2),'```']
        lines+=['\n## 证据引用', '|工件|SHA-256|实验 ID|', '|---|---|---|']
        lines += [f"|[{e['path']}](/api/v1/agent/tasks/{key}/artifacts?path={e['path']})|{e['sha256']}|{e.get('experiment_id') or key}|" for e in s['evidence'] if not e['path'].endswith(('report.md','.zip'))]
        lines += ['\n## 复现', '下载工件 ZIP，核对 manifest.json 中的 SHA-256。配置、随机种子、划分摘要及版本见实验 results.json 与 split_indices.json；源表达矩阵需按数据来源许可另行导入。',
                  f"错误或终止原因：{s.get('error') or '无'}。未达到的目标保留在目标评价中，不解释为成功。"]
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
