import { displaySplitProtocol } from '../../utils/presentation';
import { useEffect, useRef, useState } from 'react';
import { Button, Descriptions, Form, InputNumber, Message, Select, Slider, Space, Tag } from '@arco-design/web-react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import type { Config, Dataset, Task } from '../../api/platform';
import { names } from '../../api/platform';
import { api, getErrorMessage } from '../../api/client';
import { useLiveResource } from '../../hooks/useLiveResource';
import { readStored, writeStored } from '../../hooks/usePreferences';
import { defaultConfig, allowedK, ALGORITHMS, validateExperiment } from '../../utils/experiment';
import { GlassCard } from '../../components/ui/GlassCard';
import { GradientButton } from '../../components/ui/GradientButton';
import { PageTitle } from '../../components/ui/PageTitle';
import { ErrorState, LoadingSkeleton } from '../../components/ui/States';
import { Icon } from '../../components/ui/Icon';
import { ExperimentStepper } from '../../components/lab/ExperimentStepper';
import { ModelSelectionCard } from '../../components/lab/ModelSelectionCard';
import { ExperimentStatus } from '../../components/ui/ExperimentStatus';

const DRAFT = 'genescope-experiment-draft-v2';
export default function ModelLabPage() {
  const navigate = useNavigate(), [params] = useSearchParams();
  const [config, setConfig] = useState<Config>(() => {
    const saved = readStored<Partial<Config> | null>(DRAFT, {}) ?? {};
    const draft = Object.fromEntries(Object.entries(defaultConfig).map(([k, value]) => { const v = saved[k as keyof Config]; return [k, k === 'algorithms' ? Array.isArray(v) ? v.filter(a => typeof a === 'string' && ALGORITHMS.includes(a)) : value : k === 'max_depth' && v === null ? null : typeof v === typeof value ? v : value]; })) as unknown as Config;
    return { ...draft, ...(params.get('dataset') ? { dataset_id: params.get('dataset')! } : {}) };
  });
  const [step, setStep] = useState(0), [showErrors, setShowErrors] = useState(false), [busy, setBusy] = useState(false), [error, setError] = useState('');
  const submitting = useRef(false);
  const datasets = useLiveResource<{ items: Dataset[] }>('/api/v1/datasets');
  const capabilities = useLiveResource<{ limits: { max_concurrent_tasks: number; numeric_threads: number; memory_limit_mb: number; timeout_seconds: number } }>('/api/v1/lab/capabilities');
  const selected = datasets.data?.items.find(d => d.dataset_id === config.dataset_id), ks = allowedK(selected);
  const errors = validateExperiment(config, selected);
  const plannedFits = config.folds * config.repeats * config.algorithms.length;
  const update = <K extends keyof Config>(key: K, value: Config[K]) => setConfig(old => ({ ...old, [key]: value }));
  useEffect(() => writeStored(DRAFT, config), [config]);
  const validStep = () => (step === 0 ? ['dataset_id'] : step === 1 ? ['algorithms', 'selection', 'k'] : ['folds', 'seed', 'repeats', 'c', 'gamma', 'n_estimators', 'max_depth']).every(key => !errors[key]);
  function next() { setShowErrors(true); if (validStep()) { setStep(s => Math.min(3, s + 1)); setShowErrors(false); } }
  async function start() {
    setShowErrors(true); if (Object.keys(errors).length || submitting.current) return;
    submitting.current = true; setBusy(true); setError('');
    try { const { data } = await api.post<Task>('/api/v1/experiments', config); Message.success(`实验已创建：${data.task_id.slice(0, 12)}`); navigate(`/monitor/${data.task_id}`); }
    catch (e) { setError(getErrorMessage(e)); } finally { submitting.current = false; setBusy(false); }
  }
  const field = (key: string) => ({ validateStatus: showErrors && errors[key] ? 'error' as const : undefined, help: showErrors ? errors[key] : undefined });
  return <div className="workspace-page"><PageTitle icon="flask" title="模型实验室" description="选择数据与算法，配置评价协议，启动可复现的机器学习实验。" extra={<Button onClick={() => { setConfig(defaultConfig); setStep(0); setError(''); setShowErrors(false); }}>重置配置</Button>} />
    <ErrorState message={datasets.error} /><GlassCard className="lab-stepper-card"><ExperimentStepper step={step} onChange={setStep} /></GlassCard>
    <div className="lab-workspace"><GlassCard className="lab-config-panel" title={<><Icon name={step === 0 ? 'database' : step === 1 ? 'flask' : step === 2 ? 'settings' : 'check'} />{['选择研究数据集', '算法与特征方案', '参数与评价协议', '确认实验配置'][step]}</>} extra={<span className="step-counter">{step + 1} / 4</span>}>
      <Form layout="vertical"><div key={step} className="content-enter lab-step-content">
        {step === 0 && <>{datasets.loading ? <LoadingSkeleton rows={5} /> : <div className="lab-dataset-options">{datasets.data?.items.map(d => <button type="button" key={d.dataset_id} disabled={d.status !== 'ready'} className={`lab-dataset-option ${config.dataset_id === d.dataset_id ? 'is-selected' : ''}`} aria-pressed={config.dataset_id === d.dataset_id} onClick={() => update('dataset_id', d.dataset_id)}><span><Icon name="database" size={22} /><strong>{d.name}</strong>{config.dataset_id === d.dataset_id && <Icon name="check" size={17} />}</span><small>{d.task_definition}</small><div><Tag>{d.samples ?? '—'} 样本</Tag><Tag>{d.features?.toLocaleString() ?? '—'} 特征</Tag><ExperimentStatus status={d.status} /></div></button>)}</div>}{showErrors && <ErrorState message={errors.dataset_id} />}<p className="small-note">待导入数据集请先在数据集中心导入，标签和患者分组确认后才可训练。</p><Button type="text" onClick={() => navigate('/datasets')}>前往数据集中心 <Icon name="arrow" size={14} /></Button></>}
        {step === 1 && <><Form.Item label="分类模型 · 可多选" {...field('algorithms')}><div className="model-card-grid">{ALGORITHMS.map(a => <ModelSelectionCard key={a} algorithm={a} selected={config.algorithms.includes(a)} onSelect={() => update('algorithms', config.algorithms.includes(a) ? config.algorithms.filter(v => v !== a) : [...config.algorithms, a])} />)}</div></Form.Item><Form.Item label="特征选择方法" {...field('selection')}><Select aria-label="特征选择方法" value={config.selection} onChange={v => update('selection', v)} options={['none', 'anova', 'variance', 'coefficient'].map(v => ({ value: v, label: names[v] }))} /></Form.Item><Form.Item label="特征数量 K" {...field('k')}><div className="k-control"><span className="k-current">K = {config.selection === 'none' ? '全部' : config.k}</span><Slider aria-label="特征数量滑块" disabled={config.selection === 'none' || !ks.length} min={0} max={Math.max(1, ks.length - 1)} value={Math.max(0, ks.indexOf(config.k))} step={1} marks={Object.fromEntries(ks.map((k, i) => [i, String(k)]))} onChange={v => update('k', ks[Number(v)] ?? ks[0])} formatTooltip={v => `K = ${ks[Number(v)] ?? ks[0]}`} /><InputNumber aria-label="特征数量 K" disabled={config.selection === 'none'} value={config.k} min={20} max={ks.at(-1) ?? 1000} onChange={v => update('k', v)} /></div><p className="small-note">候选值：{ks.join(' / ')}。每个训练折会再次核验有效特征数；拖动仅更新配置。</p></Form.Item></>}
        {step === 2 && <><div className="form-two-columns"><Form.Item label="交叉验证折数" {...field('folds')}><InputNumber aria-label="交叉验证折数" value={config.folds} min={2} max={10} precision={0} onChange={v => update('folds', v)} /></Form.Item><Form.Item label="随机种子" {...field('seed')}><InputNumber aria-label="随机种子" value={config.seed} min={0} max={2147483647} precision={0} onChange={v => update('seed', v)} /></Form.Item></div><Form.Item label="重复交叉验证" {...field('repeats')}><Select aria-label="重复轮数" value={config.repeats} onChange={v => update('repeats', v)} options={[1, 2, 3, 4, 5].map(v => ({ value: v, label: v === 1 ? '不重复 · 一轮CV' : `${v} 轮重复CV` }))} /></Form.Item><div className="protocol-callout"><Icon name="info" size={18} /><div><strong>{selected?.dataset_id === 'gse44076' ? '患者分组交叉验证' : '分层交叉验证'}</strong><p>{displaySplitProtocol(selected?.split_protocol)}</p></div></div><details className="advanced-options" open><summary>模型高级参数</summary><div className="form-two-columns"><Form.Item label="SVM / LR：C" {...field('c')}><InputNumber aria-label="正则化参数 C" disabled={config.algorithms.every(a => a === 'random_forest')} value={config.c} min={.001} max={100} onChange={v => update('c', v)} /></Form.Item><Form.Item label="RBF：gamma" {...field('gamma')}><Select aria-label="RBF gamma" disabled={!config.algorithms.includes('rbf_svm')} value={config.gamma} onChange={v => update('gamma', v)} options={['scale', 'auto']} /></Form.Item><Form.Item label="Random Forest：树数量" {...field('n_estimators')}><InputNumber aria-label="树数量" disabled={!config.algorithms.includes('random_forest')} value={config.n_estimators} min={10} max={300} precision={0} onChange={v => update('n_estimators', v)} /></Form.Item><Form.Item label="Random Forest：最大深度" {...field('max_depth')}><InputNumber aria-label="树最大深度" disabled={!config.algorithms.includes('random_forest')} value={config.max_depth ?? undefined} min={1} max={30} precision={0} onChange={v => update('max_depth', v)} /></Form.Item></div></details></>}
        {step === 3 && <><div className="confirmation-heading"><span><Icon name="check" size={24} /></span><div><h3>配置已就绪</h3><p>确认数据、算法与评价范围后启动真实计算。</p></div></div><Descriptions column={1} data={[{ label: '数据集', value: selected?.name }, { label: '分类任务', value: selected?.task_definition }, { label: '模型', value: config.algorithms.map(a => names[a]).join(' / ') }, { label: '特征选择', value: `${names[config.selection]} / K=${config.selection === 'none' ? '全部' : config.k}` }, { label: '评价', value: `${config.folds}折 × ${config.repeats}轮 / 随机种子 ${config.seed}` }, { label: '共享划分', value: '所有所选模型共用同一组训练/验证索引' }]} /><p className="small-note">实验完成后生成模型、特征排名与交叉验证结果。</p>{showErrors && Object.keys(errors).length > 0 && <ErrorState message={Object.values(errors)[0]} />}</>}
      </div><ErrorState message={error} /><div className="lab-navigation"><Button disabled={step === 0 || busy} onClick={() => { setStep(v => v - 1); setShowErrors(false); }}>上一步</Button><span>配置自动保存在本浏览器</span>{step < 3 ? <GradientButton onClick={next}>下一步 <Icon name="arrow" size={16} /></GradientButton> : <GradientButton loading={busy} disabled={!selected || busy} onClick={start}>开始实验 <Icon name="arrow" size={16} /></GradientButton>}</div></Form>
    </GlassCard><aside className="lab-summary"><GlassCard title={<><Icon name="features" /> 当前实验摘要</>}><div className="summary-dataset"><span><Icon name="database" size={26} /></span><div><h3>{selected?.name ?? '选择数据集'}</h3><small>{selected?.platform} · {selected?.features?.toLocaleString() ?? '—'} 个输入特征</small></div></div><div className="summary-pipeline"><span>特征选择</span><Icon name="arrow" size={13} /><span>标准化</span><Icon name="arrow" size={13} /><span>分类器</span></div><p className="small-note">每折重新拟合完整 Pipeline；Random Forest不需要标准化。</p><div className="summary-k"><span>特征数量配置</span><strong>{config.selection === 'none' ? selected?.features?.toLocaleString() ?? '—' : config.k}</strong></div><div className="summary-model-list">{config.algorithms.map(a => <span key={a}><Icon name="check" size={14} />{names[a]}</span>)}</div><dl className="summary-fields"><div><dt>CV折数</dt><dd>{config.folds}</dd></div><div><dt>重复轮次</dt><dd>{config.repeats}</dd></div><div><dt>总折拟合</dt><dd>{plannedFits} / 100</dd></div><div><dt>随机种子</dt><dd>{config.seed}</dd></div></dl>
      <div className="lab-fit-budget" aria-live="polite">
        <progress max={100} value={Math.max(0, Math.min(100, plannedFits))} aria-label="折拟合预算" />
        <span>{config.algorithms.length} 个模型 × {config.folds} 折 × {config.repeats} 轮</span>
        {plannedFits > 100 && <strong> 超出 {plannedFits-100} 次，请减少模型或重复轮次。</strong>}
      </div>
    </GlassCard><GlassCard title={<><Icon name="monitor" /> 运行资源</>}><div className="resource-chips"><span>并发 {capabilities.data?.limits.max_concurrent_tasks ?? '—'}</span><span>数值线程 {capabilities.data?.limits.numeric_threads ?? '—'}</span><span>{capabilities.data?.limits.memory_limit_mb ?? '—'} MiB / 任务</span></div><p className="small-note">进度由真实训练事件更新。任务完成后可查看模型表现、特征稳定性并导出结果。</p><Space wrap><Button type="text" onClick={() => navigate('/experiments')}>查看历史实验</Button><Button type="text" onClick={() => navigate('/legacy/lab')}>原冻结模型实验室</Button></Space></GlassCard></aside></div>
  </div>;
}
