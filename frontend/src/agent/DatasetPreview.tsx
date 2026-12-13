import { useState } from 'react';
import { Link } from 'react-router-dom';
import type { Dataset } from '../api/platform';
import { HeatmapExplorer } from '../components/charts/HeatmapExplorer';
import { Icon } from '../components/ui/Icon';
import { useLiveResource } from '../hooks/useLiveResource';

export function DatasetPreview({ data, ready }: { data?: Dataset; ready: number }) {
  const [open, setOpen] = useState(false);
  const summary = useLiveResource<Dataset>(data?.status === 'ready' ? '/api/v1/datasets/' + data.dataset_id + '/summary' : null);
  const heatmap = summary.data?.heatmap;
  if (!data || data.status !== 'ready') return <Link className="agent-strip is-auto" to="/datasets">
    <Icon name="database" size={20} />
    <span>{data ? data.name + ' 待导入' : ready ? 'Agent 将从 ' + ready + ' 个已就绪的数据集中选择' : '前往数据集中心导入数据'}</span>
    <Icon name="chevron" />
  </Link>;
  return <section className="agent-data-preview">
    <button type="button" className="agent-strip" aria-expanded={open} onClick={() => setOpen(v => !v)}>
      {heatmap && <span aria-hidden="true" className="agent-mini-map">
        {heatmap.values.slice(-5).flatMap((row, i) => row.slice(0, 18).map((v, j) =>
          <i key={i + '-' + j} style={{ background: v >= 0 ? '#009c90' : '#8775df', opacity: Math.min(1, .12 + Math.abs(v) / 2.6) }} />))}
      </span>}
      <span className="agent-data-title">{data.name}<small><Icon name="check" size={14} /> 已就绪</small></span>
      <span className="agent-stats">{[[data.samples,'样本'],[data.features,'特征'],[data.classes,'类别']].map(([n,label]) =>
        <span key={label}><b>{n?.toLocaleString() ?? '—'}</b> {label}</span>)}</span>
      <Icon name="chevron" />
    </button>
    {open && <div className="agent-detail">
      <p>{data.split_protocol}　<a href={data.source_url} target="_blank" rel="noreferrer">查看数据来源</a></p>
      {summary.loading ? '正在读取表达矩阵…' : summary.error || <HeatmapExplorer data={heatmap} />}
    </div>}
  </section>;
}
