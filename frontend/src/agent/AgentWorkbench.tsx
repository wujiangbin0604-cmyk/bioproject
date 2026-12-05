import { useCallback, useEffect, useMemo, useState } from 'react';
import { Alert, Button, Checkbox, Input, InputNumber, Modal, Progress, Select, Spin, Tag } from '@arco-design/web-react';
import { Link, useSearchParams } from 'react-router-dom';
import type { EChartsOption } from 'echarts';
import { api, getErrorMessage } from '../api/client';
import type { Dataset } from '../api/platform';
import { names, number } from '../api/platform';
import { AccountMenu } from '../accounts/AuthProvider';
import { EChart } from '../components/EChart';
import { HeatmapExplorer } from '../components/charts/HeatmapExplorer';
import { Icon } from '../components/ui/Icon';
import { artifactUrl, defaults, getTask, stateLabels, stopped, toolLabels } from './api';
import type { Constraints, ResearchRequest, ResearchTask } from './api';
import './agent.less';

const methodNames: Record<string, string> = { anova: 'ANOVA', variance: 'Variance', coefficient: 'SVM 系数', srg: 'SRG 原版', srg_v2: 'SRG 修订版', mrmr: 'mRMR MID' };
const examples = ['自主选择一个已导入数据集，建立分类实验', '最多 20 个特征，比较 ANOVA、SRG 和 mRMR', '比较噪声与缺失扰动下的分类鲁棒性'];

export default function AgentWorkbench() {
  const [params, setParams] = useSearchParams();
  const id = params.get('task');
  const [task, setTask] = useState<ResearchTask>();
  const [history, setHistory] = useState<ResearchTask[]>([]);
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [goal, setGoal] = useState('');
  const [dataset, setDataset] = useState<string>();
  const [constraints, setConstraints] = useState<Constraints>(defaults);
  const [methods, setMethods] = useState(['anova', 'variance', 'srg_v2', 'mrmr']);
  const [algorithms, setAlgorithms] = useState(['linear_svc']);
  const [advanced, setAdvanced] = useState(false);
  const [busy, setBusy] = useState(false), [error, setError] = useState('');
  const [connection, setConnection] = useState('正在连接');
  const [provider, setProvider] = useState('');
  const [streamEpoch, setStreamEpoch] = useState(0);
  const [report, setReport] = useState<string>();
  const [reportOpen, setReportOpen] = useState(false);
  const [mobileNav, setMobileNav] = useState(false);
  const [conversation, setConversation] = useState<{ role: string; content: string; task_id: string }[]>([]);
  const [mode, setMode] = useState<'adaptive' | 'fixed'>('adaptive');

  const refresh = useCallback(async () => {
    const [h, d, c] = await Promise.all([api.get<{items: ResearchTask[]}>('/api/v1/agent/tasks'), api.get<{items: Dataset[]}>('/api/v1/datasets'), api.get<{provider: string}>('/api/v1/agent/capabilities')]);
    setHistory(h.data.items); setDatasets(d.data.items); setProvider(c.data.provider);
  }, []);
  useEffect(() => { void refresh().catch(e => setError(getErrorMessage(e))); }, [refresh]);
  useEffect(() => {
    if (!id) { setTask(undefined); setConversation([]); return; }
    let live = true;
    const source = new EventSource(`/api/v1/agent/tasks/${id}/events`);
    source.addEventListener('snapshot', event => {
      if (!live) return;
      const data = JSON.parse((event as MessageEvent).data) as ResearchTask;
      setTask(data); setConnection('实时连接');
      if (stopped(data.status)) { source.close(); void refresh().catch(() => {}); }
    });
    source.onerror = () => { if (live) setConnection('正在重连'); };
    void getTask(id).then(async data => {
      if (live) setTask(data);
      const messages = await api.get<{items: typeof conversation}>(`/api/v1/agent/sessions/${data.session_id}`);
      if (live) setConversation(messages.data.items);
    }).catch(e => { if (live) setError(getErrorMessage(e)); });
    // Recover snapshots if an intermediary buffers SSE; EventSource still handles reconnection/cursors.
    const timer = window.setInterval(() => { if (source.readyState !== EventSource.OPEN) void getTask(id).then(d => { if (live) setTask(d); }).catch(() => {}); }, 4000);
    return () => { live = false; source.close(); clearInterval(timer); };
  }, [id, streamEpoch, refresh]);

  const run = async () => {
    if (!goal.trim() || busy) return;
    setBusy(true); setError('');
    try {
      const body: ResearchRequest = { goal, dataset_id: dataset ?? null, constraints, methods, algorithms, folds: 3, seed: 42, mode };
      const result = task ? await api.post<ResearchTask>(`/api/v1/agent/tasks/${task.task_id}/messages`, { content: goal }) : await api.post<ResearchTask>('/api/v1/agent/tasks', body);
      setTask(result.data); setParams({ task: result.data.task_id }); setGoal('');
      void refresh();
    } catch (e) { setError(getErrorMessage(e)); } finally { setBusy(false); }
  };
  const control = async (action: string) => {
    if (!id) return;
    setBusy(true); setError('');
    try { setTask((await api.post<ResearchTask>(`/api/v1/agent/tasks/${id}/${action}`)).data); setStreamEpoch(n => n + 1); }
    catch (e) { setError(getErrorMessage(e)); } finally { setBusy(false); }
  };
  const showReport = async () => {
    if (!id) return;
    try { setReport((await api.get<string>(`/api/v1/agent/tasks/${id}/report`)).data); setReportOpen(true); }
    catch (e) { setError(getErrorMessage(e)); }
  };
  const chosen = datasets.find(d => d.dataset_id === (task?.dataset_id ?? dataset));
  const expression = task?.calls.find(c => c.name === 'analyze_gene_expression' && c.status === 'completed')?.output?.heatmap;
  const measured = task?.experiments.flatMap(e => e.results.map(r => ({ ...r, label: `${methodNames[e.configuration.selection]} K${r.n_features} / ${names[r.algorithm]}`, experiment_id: e.experiment_id }))) ?? [];
  const compareOption = useMemo<EChartsOption>(() => ({
    color: ['#168d81'], tooltip: { trigger: 'axis' }, grid: { left: 65, right: 18, bottom: 85, top: 15 },
    xAxis: { type: 'category', data: measured.map(r => r.label), axisLabel: { rotate: 23, fontSize: 10, width: 140, overflow: 'truncate' } },
    yAxis: { type: 'value', min: 0, max: 1, name: 'Macro-F1' },
    series: [{ type: 'bar', barMaxWidth: 42, data: measured.map(r => r.macro_f1), itemStyle: { borderRadius: [4, 4, 0, 0] } }],
  }), [task?.experiments]);
  const curves = task?.calls.filter(c => c.name === 'evaluate_robustness' && c.status === 'completed').flatMap(c => (c.output?.curves ?? []).map(v => ({ ...v, label: `${c.output?.experiment_id?.slice(0, 6)} ${names[v.algorithm]} ${v.mechanism === 'noise' ? '噪声' : '缺失'}` }))) ?? [];
  const robustOption = useMemo<EChartsOption>(() => {
    const labels = [...new Set(curves.map(c => c.label))];
    return { tooltip: { trigger: 'axis' }, legend: { type: 'scroll', bottom: 0 }, grid: { left: 50, right: 20, top: 20, bottom: 70 },
      xAxis: { type: 'value', name: '扰动强度' }, yAxis: { type: 'value', min: 0, max: 1, name: 'Macro-F1' },
      series: labels.map(label => ({ name: label, type: 'line', data: curves.filter(c => c.label === label).map(c => [c.strength, c.macro_f1]) })) };
  }, [task?.calls]);
  const active = task && !stopped(task.status);
  const liveFolds = task?.current_experiment?.folds ?? [];
  const liveOption: EChartsOption = { color: ['#168d81'], tooltip: { trigger: 'axis' }, grid: { left: 45, right: 20, bottom: 35, top: 25 },
    xAxis: { type: 'category', name: '已完成折', data: liveFolds.map((_, i) => String(i + 1)) },
    yAxis: { type: 'value', min: 0, max: 1, name: 'Macro-F1' },
    series: [{ type: 'line', data: liveFolds.map(f => f.macro_f1), symbolSize: 7 }] };
  const budgetField = (key: keyof Constraints, label: string, min: number, max: number, step = 1, optional = false) => <label className="agent-field" key={key}><span>{label}</span><InputNumber aria-label={label} value={constraints[key] ?? undefined} min={min} max={max} step={step} placeholder={optional ? '不限制' : ''} onChange={v => setConstraints(c => ({ ...c, [key]: v ?? (optional ? null : defaults[key]) }))} /></label>;

  return <div className="agent-app">
    <header className="agent-header"><button className="agent-menu" onClick={() => setMobileNav(v => !v)} aria-label="打开科研导航"><Icon name="menu" /></button>
      <Link to="/" className="agent-brand"><Icon name="dna" size={28} /><strong>GeneScope</strong><span>3.0</span></Link>
      <span className="agent-product">自主生物信息学科研工作台</span><div className="agent-header-end"><span className="agent-connection"><i />{id ? connection : '科研工作台'}</span><AccountMenu /></div>
    </header>
    <aside className={`agent-nav ${mobileNav ? 'is-open' : ''}`}>
      <Button type="primary" long icon={<Icon name="flask" />} onClick={() => { setParams({}); setTask(undefined); setGoal(''); setMobileNav(false); }}>新建科研任务</Button>
      <h2>科研空间</h2><nav aria-label="科研导航"><Link to="/" className="selected"><Icon name="dna" />Agent 工作台</Link><Link to="/datasets"><Icon name="database" />数据集中心</Link><Link to="/lab"><Icon name="flask" />实验工作台</Link><Link to="/experiments"><Icon name="history" />实验档案</Link><Link to="/predict"><Icon name="target" />样本预测</Link><Link to="/research/formal-v2"><Icon name="features" />原有研究档案</Link><Link to="/games/gene-hunter"><Icon name="game" />基因猎手</Link><Link to="/overview"><Icon name="grid" />平台总览</Link></nav>
      <h2>历史会话 <span>{history.length}</span></h2><div className="agent-history">{history.length ? history.slice(0, 40).map(h => <button key={h.task_id} className={id === h.task_id ? 'current' : ''} onClick={() => { setTask(undefined); setParams({ task: h.task_id }); setMobileNav(false); }}><strong>{h.request.goal}</strong><small>{stateLabels[h.status]} · {new Date(h.created_at).toLocaleDateString('zh-CN')}</small></button>) : <p>从一个科研问题开始。任务和证据会自动保存在这里。</p>}</div>
      <div className="agent-nav-foot"><Icon name="check" size={15} /><span>每个结论，都有实验依据</span></div>
    </aside>
    <main className="agent-main">
      <div className="agent-page-top"><div><span className="agent-breadcrumb">科研空间 / Agent 工作台</span><h1>{task ? '研究正在形成证据' : '从问题出发，让实验回答。'}</h1></div><Tag color="cyan">{task?.provider ?? (provider === 'openai' ? '大模型工具调用' : '自适应策略 · 无 LLM')}</Tag></div>
      {error && <Alert type="error" content={error} closable onClose={() => setError('')} />}
      {!task && <section className="agent-welcome"><div className="agent-molecule"><Icon name="dna" size={48} /></div><h2>你的下一项基因表达研究</h2><p>描述目标、特征预算与验证要求。Agent 将规划实验、调用真实工具，并记录每一次调整的依据。</p><div className="agent-examples">{examples.map((e, i) => <button key={e} onClick={() => { setGoal(e); if (i === 1) setConstraints(c => ({ ...c, max_features: 20 })); if (i === 2) setConstraints(c => ({ ...c, max_robustness_drop: .1 })); }}><Icon name={i === 0 ? 'database' : i === 1 ? 'features' : 'flask'} size={19} /><span>{e}</span></button>)}</div></section>}
      {task && <>
        <section className="agent-goal"><span>研究目标</span><p>{task.request.goal}</p><small>任务 {task.task_id} · 数据版本 {task.dataset_version ?? '待绑定'}</small></section>
        <section className="agent-run"><div className="agent-section-heading"><h2><span className={active ? 'agent-pulse' : 'agent-dot'} />{stateLabels[task.status]}</h2><div className="agent-actions">{active && <><Button size="small" loading={busy} onClick={() => void control('pause')}>暂停</Button><Button size="small" status="danger" onClick={() => void control('cancel')}>取消</Button></>}{task.status === 'paused' && <><Button size="small" onClick={() => void control('resume')}>恢复任务</Button><Button size="small" onClick={() => void control('cancel')}>取消</Button></>}</div></div>
          <Progress percent={Math.round(task.current_experiment?.progress ?? task.progress)} showText status={task.status === 'failed' ? 'error' : 'normal'} />
          <p>{task.current_experiment?.stage ?? task.decisions[task.decisions.length - 1] ?? '正在理解研究目标'}</p><div className="agent-budget"><span>实验 {task.experiment_attempts}/{task.request.constraints.max_experiments}</span><span>拟合 {task.used_fits}/{task.request.constraints.max_fits}</span><span>工具 {task.calls.length}/{task.request.constraints.max_tool_calls}</span><span>{task.elapsed_seconds.toFixed(1)} / {task.request.constraints.max_seconds} 秒</span></div>
          {task.error && <Alert type={task.status === 'failed' ? 'error' : 'warning'} content={task.error} />}
        </section>
        {active && liveFolds.length > 0 && <section className="agent-results"><h2>实时交叉验证</h2><EChart option={liveOption} style={{ height: 230 }} /><p className="agent-scope">每个点对应一个实际完成的验证折。</p></section>}
        <section className="agent-plan"><div className="agent-section-heading"><h2>动态科研计划</h2><span>已记录 {task.plans.length} 次决策</span></div><ol>{task.plans.map((p, i) => <li key={p.revision}><span className={`agent-plan-index ${task.calls[i]?.status ?? ''}`}>{task.calls[i]?.status === 'completed' ? '✓' : p.revision}</span><div><strong>{toolLabels[p.name] ?? p.name}</strong><p>{p.reason}</p></div>{task.calls[i]?.status === 'running' && <Spin size={14} />}</li>)}</ol></section>
        {task.assistant_stream && <section className="agent-stream" aria-live="polite"><strong>Agent 决策摘要</strong><p>{task.assistant_stream}</p></section>}
        {measured.length > 0 && <section className="agent-results"><div className="agent-section-heading"><h2>实验结果</h2><Tag color={task.evaluation?.target_met ? 'green' : 'orange'}>{task.evaluation?.target_met ? '已达到设定目标' : '继续核对目标要求'}</Tag></div><p className="agent-scope">开发集内部验证。自动搜索后的最优分数尚需独立数据验证。</p><div className="agent-table-wrap"><table><thead><tr><th>方案 / 模型</th><th>K</th><th>Macro-F1</th><th>Jaccard</th><th>冗余</th></tr></thead><tbody>{measured.map((r, i) => <tr key={i}><td><Link to={`/monitor/${r.experiment_id}`}>{r.label}</Link><small>实验 {r.experiment_id.slice(0, 12)}</small></td><td>{r.n_features}</td><td>{number(r.macro_f1)}</td><td>{number(r.jaccard_mean)}</td><td>{number(r.mean_abs_correlation)}</td></tr>)}</tbody></table></div><EChart option={compareOption} style={{ height: 280 }} />
          {task.evaluation?.best && <p className="agent-verdict">候选目标检查：{Object.entries(task.evaluation.best.checks).map(([k, v]) => `${({ performance: '性能', features: '特征数', stability: '稳定性', redundancy: '冗余', robustness: '鲁棒性' } as Record<string, string>)[k]} ${v ? '✓' : '待满足'}`).join('　')}</p>}
        </section>}
        {curves.length > 0 && <section className="agent-results"><h2>噪声与缺失扰动</h2><EChart option={robustOption} style={{ height: 300 }} /><p className="agent-scope">验证折选中特征的高斯噪声 / 整列缺失；缩放与替换均由训练折确定。</p></section>}
        {task.report && stopped(task.status) && <section className="agent-report-card"><Icon name="check" size={25} /><div><h2>科研报告与证据已保存</h2><p>包含实验配置、真实指标、决策记录及 SHA-256 工件引用。</p><Button onClick={() => void showReport()}>预览报告</Button> <a className="agent-download" href={`/api/v1/agent/tasks/${task.task_id}/report?download=true`}>下载报告</a> {task.evidence.filter(e => e.path.endsWith('.zip')).map(e => <a key={e.path} className="agent-download" href={artifactUrl(task.task_id, e.path)}>下载工件 ZIP</a>)}</div></section>}
        {conversation.some(m => m.task_id !== task.task_id) && <details className="agent-context"><summary>本会话的前序研究上下文</summary>{conversation.filter(m => m.task_id !== task.task_id).map((m, i) => <p key={i}><strong>{m.role === 'user' ? '研究者' : 'Agent'}：</strong>{m.content}</p>)}</details>}
      </>}
      <section className="agent-composer"><Input.TextArea aria-label="科研目标" placeholder={task ? '继续追问，继承当前会话、数据集与实验上下文…' : '例如：在 GSE45827 上用最多 20 个特征比较多种方法，并评价噪声鲁棒性'} value={goal} onChange={setGoal} autoSize={{ minRows: 3, maxRows: 8 }} maxLength={4000} />
        {!task && <><div className="agent-composer-tools"><Select aria-label="研究数据集" value={dataset} onChange={setDataset} allowClear placeholder="Agent 自主选择数据集" options={datasets.map(d => ({ value: d.dataset_id, label: `${d.dataset_id.toUpperCase()}${d.status === 'ready' ? '' : ' · 待导入'}` }))} /><Button type="text" onClick={() => setAdvanced(v => !v)}>{advanced ? '收起研究约束' : '设置目标与预算'}</Button></div>
          {advanced && <div className="agent-constraints">{budgetField('target_macro_f1', '目标 Macro-F1', 0, 1, .01)}{budgetField('max_features', '最多特征数', 1, 500)}{budgetField('max_experiments', '最多实验次数', 1, 20)}{budgetField('max_seconds', '计算时间预算（秒）', 10, 7200)}{budgetField('min_stability', '最低稳定性 Jaccard', 0, 1, .05, true)}{budgetField('max_redundancy', '最高平均绝对相关', 0, 1, .05, true)}{budgetField('max_robustness_drop', '最大扰动 F1 退化', 0, 1, .01, true)}{budgetField('max_fits', '最多模型拟合次数', 3, 1000)}<label className="agent-field"><span>特征筛选策略</span><Select mode="multiple" aria-label="特征筛选策略" value={methods} onChange={setMethods} options={Object.entries(methodNames).map(([value, label]) => ({ value, label }))} /></label><label className="agent-field"><span>分类模型</span><Select mode="multiple" aria-label="分类模型" value={algorithms} onChange={setAlgorithms} options={['linear_svc', 'logistic_regression', 'random_forest', 'rbf_svm'].map(value => ({ value, label: names[value] }))} /></label><Checkbox checked={mode === 'fixed'} onChange={v => setMode(v ? 'fixed' : 'adaptive')}>固定工作流对照</Checkbox></div>}</>}
        <div className="agent-composer-footer"><span>{task ? '追问将创建同会话的新科研任务' : '真实实验 · 开发集验证 · 全程留存证据'}</span><Button type="primary" loading={busy} disabled={!goal.trim() || !!active || !methods.length || !algorithms.length} onClick={() => void run()} icon={<Icon name="play" size={15} />}>{task ? '继续研究' : '开始研究'}</Button></div>
      </section>
    </main>
    <aside className="agent-inspector"><section><div className="agent-section-heading"><h2>研究现场</h2><Tag size="small" color="cyan">实时证据</Tag></div><p className="agent-scope">由实际任务事件更新</p></section>
      <section><h3>数据集</h3>{chosen ? <><strong>{chosen.name}</strong><div className="agent-dataset-stats"><span>{chosen.samples ?? '—'}<small>样本</small></span><span>{chosen.features?.toLocaleString() ?? '—'}<small>特征</small></span><span>{chosen.classes ?? '—'}<small>类别</small></span></div><p className="agent-scope">{chosen.split_protocol}</p><a href={chosen.source_url} target="_blank" rel="noreferrer">查看数据来源</a><small className="agent-version">版本 {task?.dataset_version ?? chosen.version ?? '待导入'}</small></> : <p>开始研究后，Agent 会选择并核对数据集。</p>}</section>
      {expression && <section><h3>基因表达热图</h3><HeatmapExplorer data={expression} compact /></section>}
      <section><h3>工具调用 <span>{task?.calls.length ?? 0}</span></h3>{task?.calls.length ? <ol className="agent-tool-log">{task.calls.map(c => <li key={c.call_id}><span className={`agent-call-dot ${c.status}`} /><details><summary><strong>{toolLabels[c.name] ?? c.name}</strong><small>{c.status === 'running' ? '执行中' : c.status === 'completed' ? `${c.elapsed_seconds.toFixed(2)} 秒` : '执行失败'}</small></summary><code>{JSON.stringify(c.arguments, null, 2)}</code>{c.experiment_id && <Link to={`/monitor/${c.experiment_id}`}>实验 {c.experiment_id.slice(0, 12)}</Link>}{c.error && <p className="agent-error">{c.error}</p>}</details></li>)}</ol> : <div className="agent-empty-tools"><Icon name="flask" size={25} /><p>工具开始执行后，这里会显示进度、参数和实验引用。</p></div>}</section>
      <section><h3>科研证据与工件 <span>{task?.evidence.length ?? 0}</span></h3>{task?.evidence.length ? <div className="agent-evidence">{task.evidence.map((e, i) => <a key={`${e.path}_${i}`} href={artifactUrl(task.task_id, e.path)} title={`SHA-256: ${e.sha256}`}><Icon name="download" size={15} /><span>{e.path.split('/').pop()}<small>{e.sha256.slice(0, 16)}… · {(e.bytes / 1024).toFixed(1)} KB</small></span></a>)}</div> : <p>尚无工件。实验完成后可逐项下载和核对。</p>}</section>
    </aside>
    <Modal title="科研报告预览" visible={reportOpen} onCancel={() => setReportOpen(false)} footer={null} style={{ width: 'min(980px, 94vw)' }}><pre className="agent-report-preview">{report}</pre></Modal>
  </div>;
}
