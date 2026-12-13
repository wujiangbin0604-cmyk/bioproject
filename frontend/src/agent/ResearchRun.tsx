import { useState } from 'react';
import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { Alert, Button, Progress, Spin, Tag } from '@arco-design/web-react';
import type { Dataset } from '../api/platform';
import { names } from '../api/platform';
import { Icon } from '../components/ui/Icon';
import { EChart } from '../components/EChart';
import { HeatmapExplorer } from '../components/charts/HeatmapExplorer';
import { stateLabels, stopped, toolLabels, methodNames } from './api';
import type { ResearchTask } from './api';
import { stages, atStage, stageStatus, foldSeries, callState } from './stages';

function Strand() {
  return <svg className="agent-strand" aria-hidden="true" viewBox="0 0 160 28" preserveAspectRatio="none">
    {[1,-1].map(side => <polyline key={side} fill="none" strokeWidth="3" strokeLinecap="round" strokeDasharray=".5 4"
      stroke={side === 1 ? '#10b7a3' : '#58b8d8'}
      points={Array.from({length:81},(_,i) => [i*2,14+side*10*Math.sin(i*Math.PI/40)].join(',')).join(' ')} />)}
  </svg>;
}

function Validation({ task }: { task: ResearchTask }) {
  const experiment = task.current_experiment;
  const folds = experiment?.folds ?? [];
  const count = task.request.folds;
  const series = foldSeries(folds, count);
  const target = task.request.constraints.target_macro_f1;
  const call = task.calls.find(c => c.experiment_id === experiment?.experiment_id && c.name === 'create_experiment');
  const method = String(call?.arguments.selection ?? '');
  const models = Array.isArray(call?.arguments.algorithms) ? call.arguments.algorithms : task.request.algorithms;
  return <section className="agent-results agent-live">
    <div className="agent-section-heading">
      <h2>实时交叉验证</h2>
      <Tag color="cyan">{folds.length} / {count * models.length} 折{models.length > 1 && '（合计）'}</Tag>
    </div>
    <EChart style={{height:250}} notMerge={false} option={{
      color:['#029b82','#4888de','#a26bda','#d79b37'], tooltip:{trigger:'axis'},
      grid:{left:44,right:26,top:38,bottom:series.length>1 ? 60 : 32},
      legend:{show:series.length>1,bottom:0,type:'scroll'},
      xAxis:{type:'category', data:Array.from({length:count},(_,i) => '第 ' + (i+1) + ' 折')},
      yAxis:{type:'value',min:0,max:1,name:'Macro-F1'},
      series:[
        ...series.map(({algorithm,scores}) => ({
          id:algorithm, name:names[algorithm] ?? algorithm, type:'line' as const, data:scores,
          symbolSize:9, lineStyle:{width:2.5}, areaStyle:series.length===1 ? {opacity:.1} : undefined,
        })),
        {name:'目标', type:'line',symbol:'none', data:Array(count).fill(target),lineStyle:{type:'dashed',color:'#d39234'},itemStyle:{color:'#d39234'}},
      ],
    }} />
    <p className="agent-scope">{folds.length ? '已完成的验证折' : '等待首个验证折'}　·　目标 Macro-F1 ≥ {target}</p>
    <div className="agent-model"><span>特征方案 <b>{methodNames[method] ?? '待确定'}</b></span>
      <span>模型 <b>{models.map(m=> names[m] ?? m).join('、')}</b></span></div>
  </section>;
}

interface Props {
  task: ResearchTask;
  chosen?: Dataset;
  busy: boolean;
  control: (action: string) => Promise<void>;
  children: ReactNode;
}

export function ResearchRun({ task, chosen, busy, control, children }: Props) {
  const [selected, setSelected] = useState<number | null>(null);
  const [all, setAll] = useState(false);
  const active = !stopped(task.status);
  const changing = task.status.endsWith('_requested');
  const paused = task.status === 'paused';
  const expression = task.calls.find(c => c.name==='analyze_gene_expression' && c.status==='completed')?.output?.heatmap;
  const calls = task.calls.filter(c => selected === null || atStage(c.name,selected)).reverse();
  const plans = task.plans.filter(p => selected === null || atStage(p.name,selected));
  const limits = task.request.constraints;
  const id = task.dataset_id ?? task.request.dataset_id;
  const current = task.calls.at(-1);
  const live = task.current_experiment;
  const message = active && live?.status === 'running' ? live.stage
    : active && current?.status==='running' ? toolLabels[current.name] ?? current.name
    : active ? task.decisions.at(-1) ?? '正在理解研究目标' : stateLabels[task.status];
  const showValidation = active && (live || current?.name === 'create_experiment');
  const controls = active || paused;
  const status = stages.map((_,i) => stageStatus(task,i));

  return <>
    <section className="agent-run">
      <div className="agent-run-title">
        <h1>{id ? id.toUpperCase() + ' 科研任务' : '科研任务'}</h1>
        <span role="status" className={'agent-status '+task.status}>
          <i className={active ? 'agent-pulse' : 'agent-dot'} />{stateLabels[task.status]}
        </span>
        {controls && <div className="agent-actions">
          <Button disabled={busy || changing} onClick={() => void control(paused?'resume':'pause')}>{paused?'恢复任务':'暂停'}</Button>
          <Button disabled={busy || changing} status="danger" onClick={() => void control('cancel')}>取消</Button>
        </div>}
      </div>
      <p>{task.request.goal}</p>
      {task.error && <Alert type={task.status === 'failed' ? 'error' : 'warning'} content={task.error} />}
      <div className="agent-timeline" role="group" aria-label="按研究阶段查看记录">
        {stages.map((stage,i) => <button type="button" key={stage.label}
          className={status[i]} aria-pressed={selected===i}
          onClick={() => {setSelected(selected===i ? null : i);setAll(false)}}>
          {i>0 && (status[i-1]==='completed' ? <Strand /> : <span className="agent-dash" />)}
          <span className="agent-node">{status[i]==='completed' ? <Icon name="check" size={19} />
            : status[i]==='failed' ? '!' : status[i]==='stopped' ? 'Ⅱ' : i+1}</span>
          {stage.label}
        </button>)}
      </div>
      <div className="agent-budget">
        <span>实验 <b>{task.experiment_attempts} / {limits.max_experiments}</b></span>
        <span>拟合 {task.used_fits} / {limits.max_fits}</span>
        <span>工具 {task.calls.length} / {limits.max_tool_calls}</span>
        <span><Icon name="timer" size={15} /> {task.elapsed_seconds.toFixed(1)} / {limits.max_seconds} 秒</span>
        <button onClick={() => document.getElementById('agent-log')?.scrollIntoView({block:'start'})}>查看运行日志 <Icon name="chevron" size={14} /></button>
      </div>
      {active && <div className="agent-current">
        <span>{message}</span>
        <Progress percent={Math.round(live?.status === 'running' ? live.progress : task.progress)} showText />
      </div>}
    </section>
    <div className="agent-run-grid">
      <div className="agent-running-body">
        {showValidation && <Validation task={task} />}
        {children}
        <section className="agent-plan" id="agent-log">
          <div className="agent-section-heading"><h2>动态科研计划</h2>
            {selected===null ? <span>{task.plans.length} 次决策</span> : <button onClick={()=>setSelected(null)}>查看全部阶段</button>}
          </div>
          {!plans.length && <p className="agent-scope">{selected===null ? '等待首个计划事件' : '该阶段暂无计划记录'}</p>}
          <ol>{plans.map(p => <li key={p.revision}>
            <span className="agent-plan-index">{p.revision}</span>
            <div><strong>{toolLabels[p.name] ?? p.name}</strong><p>{p.reason}</p></div>
          </li>)}</ol>
        </section>
        {task.assistant_stream && <section className="agent-stream" aria-live="polite"><h2>Agent 决策摘要</h2><p>{task.assistant_stream}</p></section>}
      </div>
      <aside className="agent-inspector">
        <div className="agent-section-heading"><h2>研究现场</h2><Tag color="cyan">{active ? '实时' : '任务记录'}</Tag></div>
        {chosen ? <details className="agent-source">
          <summary>{chosen.name}</summary>
          <p>{chosen.samples ?? '—'} 样本 · {chosen.features?.toLocaleString() ?? '—'} 特征 · {chosen.classes ?? '—'} 类别</p>
          <p>{chosen.split_protocol}</p>
          <a href={chosen.source_url} target="_blank" rel="noreferrer">查看数据来源</a>
        </details> : <p className="agent-scope">等待数据集绑定</p>}
        {expression && <HeatmapExplorer data={expression} compact />}
        <div className="agent-section-heading"><h3>{selected===null ? '工具调用' : stages[selected].label}</h3>
          {selected!==null && <button onClick={()=>setSelected(null)}>全部调用</button>}
        </div>
        {!calls.length && <p className="agent-scope">暂无工具记录</p>}
        <ol className="agent-tool-log">{calls.slice(0, all ? undefined : 4).map(c =>
          <li key={c.call_id} className={c.status}>
            {c.status === 'running' && active ? <Spin size={15}/> : <Icon name={c.status === 'completed' ? 'check' : 'close'} size={15}/>}
            <details><summary><strong>{toolLabels[c.name] ?? c.name}</strong><small>{callState(c)}</small></summary>
              <code>{JSON.stringify(c.arguments, null, 2)}</code>
              {c.experiment_id && <Link to={'/monitor/'+c.experiment_id}>实验 {c.experiment_id.slice(0,12)}</Link>}
              {c.error && <p className="agent-error">{c.error}</p>}
            </details>
          </li>)}</ol>
        {calls.length>4 && <button className="agent-more" onClick={()=>setAll(!all)}>{all?'收起调用':'展开全部 '+calls.length+' 次调用'}</button>}
        <div className="agent-meta">
          <p>任务 {task.task_id}</p><p>数据版本 {task.dataset_version ?? '待绑定'}</p><p>{task.provider}</p>
        </div>
      </aside>
    </div>
  </>;
}
