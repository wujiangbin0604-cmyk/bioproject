import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Tag } from '@arco-design/web-react';
import { names, number } from '../api/platform';
import { useWorkspace } from '../hooks/useWorkspace';
import { Icon } from '../components/ui/Icon';
import { methodNames } from './api';
import type { ResearchTask } from './api';
import { metrics, rankResults } from './ranking';
import type { Metric } from './ranking';

const checks: Record<string,string> = {
  performance:'性能', features:'特征数', stability:'稳定性', redundancy:'冗余', robustness:'鲁棒性',
};

export function ResearchResults({ task }: { task: ResearchTask }) {
  const { selectDataset } = useWorkspace();
  const chooseSource = () => { if (task.dataset_id) selectDataset(task.dataset_id); };
  const [metric,setMetric] = useState<Metric>('macro_f1');
  const [selection,setSelection] = useState('');
  const rows = rankResults(task.experiments.flatMap(experiment => experiment.results.map(r => ({
    ...r, id:experiment.experiment_id, key:experiment.experiment_id + '-' + r.model_id,
    method:methodNames[experiment.configuration.selection] ?? experiment.configuration.selection,
    model:names[r.algorithm] ?? r.algorithm, reused:experiment.reused,
  }))), metric);
  const current = rows.find(row=>row.key===selection) ?? rows[0];
  if (!current) return null;
  const best = task.evaluation?.best;
  const ids = [...new Set(rows.map(row => row.id))].slice(0,12);
  const max = metric === 'n_features' ? Math.max(...rows.map(row=> row.n_features),1) : 1;
  const lower = metric === 'mean_abs_correlation' || metric === 'n_features';
  return <section className="agent-results agent-ranking">
    <div className="agent-section-heading">
      <h2>实验结果</h2>
      {task.evaluation && <Tag color={task.evaluation.target_met ? 'green' : 'orange'}>
        {task.evaluation.target_met ? '已达到设定目标' : '仍有目标未满足'}
      </Tag>}
    </div>
    <div className="agent-metrics" role="group" aria-label="结果排序指标">
      {(Object.keys(metrics) as Metric[]).map(key=><button key={key} aria-pressed={key===metric}
        onClick={()=>{setSelection('');setMetric(key)}}>{metrics[key]}</button>)}
      <small>{lower ? '从低到高' : '从高到低'}</small>
    </div>
    <div className="agent-ranks">
      {rows.map((row,i) => <button key={row.key} aria-pressed={row.key===current.key} onClick={()=>setSelection(row.key)}>
        <span>{i+1}</span><span>{row.method} · K{row.n_features} / {row.model}</span>
        <b>{row[metric]==null ? '未计算' : metric==='n_features' ? row.n_features : number(row[metric])}</b>
        <span className="agent-track"><i style={{width: ((row[metric] ?? 0) / max * 100)+'%'}} /></span>
      </button>)}
    </div>
    <div className="agent-result-info" aria-live="polite">
      <Link to={'/monitor/'+current.id}>{current.method} / {current.model}　实验 {current.id.slice(0,8)} ↗</Link>
      <span>{current.reused ? '复用已验证结果' : '本次计算'} · 拟合 {number(current.fit_seconds)} 秒</span>
    </div>
    <div className="agent-table-wrap">
      <table><thead><tr><th>方案 / 模型</th><th>K</th><th>Macro-F1</th><th>Jaccard</th><th>冗余</th></tr></thead>
        <tbody>{rows.map(row => <tr key={row.key} className={row.key===current.key ? 'selected' : ''}>
          <td><Link to={'/monitor/'+row.id}>{row.method} / {row.model}</Link><small>实验 {row.id.slice(0,12)}</small></td>
          <td>{row.n_features}</td><td>{number(row.macro_f1)}</td><td>{number(row.jaccard_mean)}</td><td>{number(row.mean_abs_correlation)}</td>
        </tr>)}</tbody>
      </table>
    </div>
    {best && <p className="agent-verdict">候选实验 {best.experiment_id.slice(0,8)}　{Object.entries(best.checks)
      .map(([k,v]) => (checks[k] ?? k) + (v ? ' ✓' : ' 待满足')).join('　')}</p>}
    <p className="agent-scope">开发集内部验证。自动搜索后的最优分数仍需独立数据验证。</p>
    <div className="agent-result-info">
      <Link className="agent-compare" onClick={chooseSource} to={'/comparison?ids='+ids.join(',')}><Icon name="compare" /> 查看模型对比{task.experiments.length>12 ? '（前 12 项）' : ''}</Link>
      {current.model_id && task.dataset_id && <Link className="agent-compare" onClick={chooseSource} to={'/predict?dataset='+task.dataset_id+'&model='+current.model_id}>
        <Icon name="target" /> 用所选模型预测
      </Link>}
    </div>
  </section>;
}
