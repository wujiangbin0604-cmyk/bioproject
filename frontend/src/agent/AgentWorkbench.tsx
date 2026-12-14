import { flushSync } from 'react-dom';
import { useCallback, useEffect, useMemo, useState } from 'react';
import { Alert, Button, Checkbox, Input, InputNumber, Modal, Select, Spin } from '@arco-design/web-react';
import { Link, useSearchParams } from 'react-router-dom';
import type { EChartsOption } from 'echarts';
import { api, getErrorMessage } from '../api/client';
import type { Dataset } from '../api/platform';
import { names } from '../api/platform';
import { AccountMenu } from '../accounts/AuthProvider';
import { EChart } from '../components/EChart';
import { ReportPreview } from './ReportPreview';
import { ResearchResults } from './ResearchResults';
import { ResearchRun } from './ResearchRun';
import { Icon } from '../components/ui/Icon';
import { artifactUrl, defaults, getTask, stateLabels, stopped, methodNames } from './api';
import type { Constraints, ResearchRequest, ResearchTask } from './api';
import { ResearchHero } from './ResearchHero';
import { DatasetPreview } from './DatasetPreview';
import { goalPreview } from './goalPreview';
import { usePreferences } from '../hooks/usePreferences';
import './agent.less';
import './workbench.less';
import './run.less';
import './results.less';


const examples = ['自主选择一个已导入数据集，建立分类实验', '最多 20 个特征，比较 ANOVA、SRG 和 mRMR', '比较噪声与缺失扰动下的分类鲁棒性'];

export default function AgentWorkbench() {
  const [params, setParams] = useSearchParams();
  const id = params.get('task');
  const [snapshot, setTask] = useState<ResearchTask>();
  const task = snapshot?.task_id === id ? snapshot : undefined;
  const [history, setHistory] = useState<ResearchTask[]>([]);
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [goal, setGoal] = useState('');
  const [dataset, setDataset] = useState<string>();
  const incoming = params.get('dataset');
  const selectedDataset = dataset ?? datasets.find(d => d.dataset_id === incoming)?.dataset_id;
  const [constraints, setConstraints] = useState<Constraints>(defaults);
  const [methods, setMethods] = useState(['anova', 'variance', 'srg_v2', 'mrmr']);
  const [algorithms, setAlgorithms] = useState(['linear_svc']);
  const [advanced, setAdvanced] = useState(false);
  const [busy, setBusy] = useState(false), [error, setError] = useState('');
  const [connection, setConnection] = useState('正在连接');
  const [provider, setProvider] = useState('');
  const [streamEpoch, setStreamEpoch] = useState(0);
  const [report, setReport] = useState<{id:string; text:string}>();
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
    if (!/^[0-9a-f]{32}$/.test(id)) { setError('无效的任务编号。请从历史会话重新选择。'); return; }
    setReportOpen(false);
    setConversation([]);
    setConnection('正在连接');
    let live = true, finished = false, revision = -1;
    let source: EventSource | undefined, timer: number | undefined;
    const accept = (data: ResearchTask) => {
      if (!live || finished || data.task_id !== id || data.revision < revision) return;
      revision = data.revision;
      setTask(old => old?.task_id === id && old.revision > data.revision ? old : data);
      if (stopped(data.status)) {
        finished = true;
        window.clearInterval(timer);
        setConnection('已同步');
        if (source) {
          // The server ends its response after the terminal snapshot. Avoid a
          // client reset while FastAPI is still writing the final event.
          if (source.readyState !== EventSource.OPEN) source.close();
          void refresh().catch(() => {});
        }
      }
    };
    const connect = () => {
      source = new EventSource(`/api/v1/agent/tasks/${id}/events`);
      source.addEventListener('snapshot', event => {
        if (!live || finished) return;
        setConnection('实时连接');
        accept(JSON.parse((event as MessageEvent).data) as ResearchTask);
      });
      source.onerror = () => {
        if (!live || finished) source?.close();
        else setConnection('正在重连');
      };
      timer = window.setInterval(() => {
        if (!finished && source?.readyState !== EventSource.OPEN) {
          void getTask(id).then(accept).catch(() => {});
        }
      }, 4000);
    };
    // Opening a saved report needs only the snapshot, never an SSE replay.
    void getTask(id).then(async data => {
      if (!live) return;
      accept(data);
      if (!finished) connect();
      const messages = await api.get<{items: typeof conversation}>(`/api/v1/agent/sessions/${data.session_id}`);
      if (live) setConversation(messages.data.items);
    }).catch(e => {
      if (!live) return;
      setError(getErrorMessage(e));
      if (!source && !finished && !e?.response) connect();
    });
    return () => {
      live = false;
      source?.close();
      window.clearInterval(timer);
    };
  }, [id, streamEpoch, refresh]);

  const run = async () => {
    if (!goal.trim() || busy || (id && !task)) return;
    setBusy(true); setError('');
    try {
      const body: ResearchRequest = { goal, dataset_id: selectedDataset ?? null, constraints, methods, algorithms, folds: 3, seed: 42, mode };
      const result = task ? await api.post<ResearchTask>(`/api/v1/agent/tasks/${task.task_id}/messages`, { content: goal }) : await api.post<ResearchTask>('/api/v1/agent/tasks', body);
      const enter = () => {
        setTask(result.data);
        setParams({ task: result.data.task_id });
        setGoal('');
        window.scrollTo(0, 0);
      };
      if (!task && document.startViewTransition && !settingsReduced) {
        await document.startViewTransition(() => flushSync(enter)).updateCallbackDone;
      } else enter();
      void refresh().catch(e => setError(getErrorMessage(e)));
    } catch (e) { setError(getErrorMessage(e)); } finally { setBusy(false); }
  };
  const control = async (action: string) => {
    if (!task) return;
    setBusy(true); setError('');
    try {
      const { data } = await api.post<ResearchTask>(`/api/v1/agent/tasks/${id}/${action}`);
      setTask(old => old?.task_id === id && old.revision <= data.revision ? data : old);
      // The stream remains valid while a pause or cancellation is pending.
      if (task.status === 'paused') {
        setStreamEpoch(n => n + 1);
        void refresh().catch(() => {});
      }
    }
    catch (e) { setError(getErrorMessage(e)); } finally { setBusy(false); }
  };
  const showReport = async () => {
    if (!task) return;
    try { setReport({id:task.task_id,text:(await api.get<string>(`/api/v1/agent/tasks/${id}/report`)).data}); setReportOpen(true); }
    catch (e) { setError(getErrorMessage(e)); }
  };
  const { settings, update, reduced: settingsReduced } = usePreferences();
  const preview = goalPreview(goal, constraints, datasets.map(d => d.dataset_id));
  const chosen = datasets.find(d => d.dataset_id === (task ? task.dataset_id : selectedDataset ?? preview.dataset));
  const collapsed = settings.collapsed;
  const setCollapsed = (value: boolean) => update({ collapsed:value });
  const reset = () => {
    window.scrollTo(0,0); setParams({}); setTask(undefined); setGoal(''); setMobileNav(false); setError('');
    setDataset(undefined); setConstraints(defaults); setAdvanced(false); setMode('adaptive');
    setMethods(['anova', 'variance', 'srg_v2', 'mrmr']); setAlgorithms(['linear_svc']);
  };
  const active = task && !stopped(task.status);
  const submit = <Button type="primary" loading={busy}
    disabled={goal.trim().length < 2 || !!active || (!task && (!methods.length || !algorithms.length))}
    onClick={() => void run()}>{task ? '继续研究' : '开始研究'} <Icon name="arrow" size={16} /></Button>;
  const curves = task?.calls.filter(c => c.name === 'evaluate_robustness' && c.status === 'completed').flatMap(c => (c.output?.curves ?? []).map(v => ({ ...v, label: `${c.output?.experiment_id?.slice(0, 6)} ${names[v.algorithm]} ${v.mechanism === 'noise' ? '噪声' : '缺失'}` }))) ?? [];
  const robustOption = useMemo<EChartsOption>(() => {
    const labels = [...new Set(curves.map(c => c.label))];
    return { tooltip: { trigger: 'axis' }, legend: { type: 'scroll', bottom: 0 }, grid: { left: 50, right: 20, top: 20, bottom: 70 },
      xAxis: { type: 'value', name: '扰动强度' }, yAxis: { type: 'value', min: 0, max: 1, name: 'Macro-F1' },
      series: labels.map(label => ({ name: label, type: 'line', data: curves.filter(c => c.label === label).map(c => [c.strength, c.macro_f1]) })) };
  }, [task?.calls]);

  const budgetField = (key: keyof Constraints, label: string, min: number, max: number, step = 1, optional = false) => <label className="agent-field" key={key}><span>{label}</span><InputNumber aria-label={label} value={constraints[key] ?? undefined} min={min} max={max} step={step} placeholder={optional ? '不限制' : ''} onChange={v => setConstraints(c => ({ ...c, [key]: v ?? (optional ? null : defaults[key]) }))} /></label>;

  return <div className={['agent-app', task ? 'has-task' : 'is-home', collapsed ? 'is-collapsed' : ''].join(' ')}>
    <header className="agent-header"><button className="agent-menu" onClick={() => setMobileNav(v => !v)} aria-label="打开科研导航"><Icon name="menu" /></button>
      <Link to="/" className="agent-brand"><Icon name="dna" size={28} /><strong>GeneScope</strong><span>3.0</span></Link>
      <span className="agent-product">科研空间　/　Agent 工作台</span>
      <div className="agent-header-end">
        <span className="agent-connection"><i />{id ? connection : provider ? (provider === 'openai' ? '大模型工具调用' : '自适应策略 · 无 LLM') : '正在连接'}</span>
        <button className="agent-theme" aria-label="切换明暗主题" onClick={() => update({ theme: settings.theme === 'dark' ? 'light' : 'dark' })}>
          <Icon name={settings.theme === 'dark' ? 'moon' : 'sun'} />
        </button>
        <AccountMenu />
      </div>
    </header>
    {mobileNav && <button className="agent-scrim" aria-label="关闭科研导航" onClick={() => setMobileNav(false)} />}
    <aside className={`agent-nav ${mobileNav ? 'is-open' : ''}`}>
      <Button type="primary" long onClick={reset}>＋ 新建研究</Button>
      <nav aria-label="科研导航">
        <Link to="/" className="selected" onClick={() => setMobileNav(false)}><Icon name="dna" />Agent 工作台</Link>
        <Link to="/datasets"><Icon name="database" />数据集中心</Link>
        <Link to="/lab"><Icon name="flask" />实验工作台</Link>
        <Link to="/comparison"><Icon name="compare" />模型对比</Link>
        <Link to="/experiments"><Icon name="history" />实验档案</Link>
        <Link to="/predict"><Icon name="target" />样本预测</Link>
        <Link to="/research/formal-v2"><Icon name="features" />原有研究档案</Link>
        <Link to="/games/gene-hunter"><Icon name="game" />基因猎手</Link>
        <Link to="/overview"><Icon name="grid" />平台总览</Link>
        <a href="/research/genescope3_manuscript.md" download><Icon name="features" />课程论文（最终提交稿）</a></nav>
      <h2>历史会话 <span>{history.length}</span></h2><div className="agent-history">{history.length ? history.slice(0, 40).map(h => <button key={h.task_id} className={id === h.task_id ? 'current' : ''} onClick={() => {
          if (h.task_id !== id) {
            setParams({ task: h.task_id }); setGoal(''); setError('');
          }
          setMobileNav(false); window.scrollTo(0, 0);
        }}><strong>{h.request.goal}</strong><small>{stateLabels[h.status]} · {new Date(h.created_at).toLocaleDateString('zh-CN')}</small></button>) : <p>从一个科研问题开始。任务和证据会自动保存在这里。</p>}</div>
      <div className="agent-nav-foot">
        <Link to="/settings"><Icon name="settings" /> 系统设置</Link>
        <button onClick={() => setCollapsed(true)}><Icon name="collapse" /> 收起侧栏</button>
      </div>
    </aside>
    {collapsed && <button className="agent-expand" aria-label="展开侧栏" onClick={() => setCollapsed(false)}><Icon name="menu" /></button>}
    <main className="agent-main">

      {error && <Alert type="error" content={error} closable onClose={() => setError('')} />}
      {!task && !id && <ResearchHero />}
      {!task && id && !error && <Spin tip="正在加载研究任务" />}
      {task && <>
        <ResearchRun task={task} chosen={chosen} control={control} busy={busy} key={task.task_id}>
          <ResearchResults task={task} />
          {curves.length > 0 && <section className="agent-results"><h2>噪声与缺失扰动</h2><EChart option={robustOption} style={{ height: 300 }} /><p className="agent-scope">验证折选中特征的高斯噪声 / 整列缺失；缩放与替换均由训练折确定。</p></section>}
          {task.report && stopped(task.status) && <section className="agent-report-card"><Icon name="check" size={25} /><div><h2>科研报告与证据已保存</h2><p>包含配置、指标、决策记录及工件引用。</p><Button onClick={() => void showReport()}>预览报告</Button> <a className="agent-download" href={`/api/v1/agent/tasks/${task.task_id}/report?download=true`}>下载报告</a> {task.evidence.filter(e => e.path.endsWith('.zip')).map(e => <a key={e.path} className="agent-download" href={artifactUrl(task.task_id, e.path)}>下载工件 ZIP</a>)}</div></section>}
        </ResearchRun>
        {task.evidence.length > 0 && <details className="agent-files"><summary>科研证据与工件（{task.evidence.length}）</summary>
          <div className="agent-evidence">{task.evidence.map((e, i) => <a key={`${e.path}_${i}`} href={artifactUrl(task.task_id, e.path)} title={`SHA-256: ${e.sha256}`}><Icon name="download" size={15} /><span>{e.path.split('/').pop()}<small>{e.sha256.slice(0, 16)}… · {(e.bytes / 1024).toFixed(1)} KB</small></span></a>)}</div>
        </details>}
        {conversation.some(m => m.task_id !== task.task_id) && <details className="agent-context"><summary>本会话的前序研究上下文</summary>{conversation.filter(m => m.task_id !== task.task_id).map((m, i) => <p key={i}><strong>{m.role === 'user' ? '研究者' : 'Agent'}：</strong>{m.content}</p>)}</details>}
      </>}
      {(task || !id) && <section className="agent-composer">
        <Input.TextArea aria-label="科研目标" placeholder={task ? '继续追问，继承当前会话、数据集与实验上下文…' : '例如，在 GSE45827 上比较三种特征选择方法，最多使用 20 个特征。'}
          value={goal} onChange={setGoal} autoSize={{ minRows: 2, maxRows: 8 }} maxLength={4000} />
        {!task && <>
          <div className="agent-chips">
            <button onClick={() => setAdvanced(true)}>特征数 ≤ {preview.features}</button>
            <button onClick={() => setAdvanced(true)}>Macro-F1 ≥ {preview.score}</button>
            {(preview.features !== constraints.max_features || preview.score !== constraints.target_macro_f1) &&
              <small>目标与预算取更严格的限制</small>}
          </div>
          {advanced && <div className="agent-constraints">{budgetField('target_macro_f1', '目标 Macro-F1', 0, 1, .01)}
              {budgetField('max_features', '最多特征数', 1, 500)}
              {budgetField('max_experiments', '最多实验次数', 1, 20)}
              {budgetField('max_seconds', '计算时间预算（秒）', 10, 7200)}
              {budgetField('min_stability', '最低稳定性 Jaccard', 0, 1, .05, true)}
              {budgetField('max_redundancy', '最高平均绝对相关', 0, 1, .05, true)}
              {budgetField('max_robustness_drop', '最大扰动 F1 退化', 0, 1, .01, true)}
              {budgetField('max_fits', '最多模型拟合次数', 3, 1000)}
              <label className="agent-field"><span>特征筛选策略</span><Select mode="multiple" aria-label="特征筛选策略" value={methods} onChange={setMethods} options={Object.entries(methodNames).map(([value, label]) => ({ value, label }))} /></label>
              <label className="agent-field"><span>分类模型</span><Select mode="multiple" aria-label="分类模型" value={algorithms} onChange={setAlgorithms} options={['linear_svc', 'logistic_regression', 'random_forest', 'rbf_svm'].map(value => ({ value, label: names[value] }))} /></label>
              <Checkbox checked={mode === 'fixed'} onChange={v => setMode(v ? 'fixed' : 'adaptive')}>固定工作流对照</Checkbox></div>}
        </>}
        <div className="agent-composer-footer">
          {task ? <span>追问将创建同会话的新科研任务</span> : <div className="agent-composer-tools">
            <Select aria-label="研究数据集" value={selectedDataset} allowClear onChange={value => {
              if (incoming) setParams({}, { replace: true });
              setDataset(value);
            }}
              placeholder={preview.dataset ? '识别到 ' + preview.dataset.toUpperCase() : 'Agent 自主选择数据集'}
              options={datasets.map(d => ({ value: d.dataset_id, label: d.dataset_id.toUpperCase() + (d.status === 'ready' ? '' : ' · 待导入') }))} />
            <Button type="text" aria-expanded={advanced} onClick={() => setAdvanced(v => !v)} icon={<Icon name="settings" size={16} />}>
              {advanced ? '收起研究约束' : '设置目标与预算'}
            </Button>
          </div>}
          {submit}
        </div>
      </section>}
      {!task && !id && <>
        <DatasetPreview key={chosen?.dataset_id} data={chosen} ready={datasets.filter(d => d.status === 'ready').length} />
        <section className="agent-examples">
          <h2>试试这些问题</h2>
          {examples.map((e, i) => <button key={e} title={e} onClick={() => {
            setGoal(e);
            if (i === 1) setConstraints(c => ({ ...c, max_features: 20 }));
            if (i === 2) setConstraints(c => ({ ...c, max_robustness_drop: .1 }));
          }}><Icon name={i === 0 ? 'flask' : i === 1 ? 'features' : 'target'} size={20} />
            {['建立分类实验', '精简特征数量', '评估模型鲁棒性'][i]}
          </button>)}
        </section>
      </>}
    </main>
    <Modal title="科研报告预览" visible={reportOpen && report?.id===id} unmountOnExit onCancel={() => setReportOpen(false)} footer={null} style={{ width: 'min(980px, 94vw)' }}>{report && task && <ReportPreview report={report.text} task={task} />}</Modal>
  </div>;
}
