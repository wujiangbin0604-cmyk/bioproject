import { useMemo, useState } from 'react';
import { Alert, Button, Card, Empty, Input, Select, Slider, Spin, Table, Tag } from '@arco-design/web-react';
import type { EChartsOption } from 'echarts';
import { ChartPanel } from '../components/ChartPanel';
import { useLiveResource } from '../hooks/useLiveResource';
import type { Envelope } from '../types/api';
import '../styles/robustness.less';

type Row = Record<string, string | number>;
type Artifact = {
  status?: string; protocol?: unknown; summary: Row[]; folds: Row[]; robustness: Row[]; features: Row[];
  correlation?: { method: string; k: number; seed: number; fold: number; labels: string[]; matrix: number[][] };
};
const methods: Record<string, string> = { B0: 'B0 · ANOVA', B1: 'B1 · 判别 + 稳定性', B2: 'B2 · 判别 − 冗余', B3: 'B3 · SRG-FS', B4: 'B4 · MI–Pearson 对照' };
const colors = ['#397fe8', '#8970ce', '#23a598', '#d89745', '#91a1b9'];
const fmt = (value: unknown, digits = 4) => typeof value === 'number' && Number.isFinite(value) ? value.toFixed(digits) : '—';
const avg = (rows: Row[], key: string) => { const values = rows.map(r => Number(r[key])).filter(Number.isFinite); return values.length ? values.reduce((a, b) => a + b, 0) / values.length : NaN; };
const methodKeys = Object.keys(methods);

function lines(rows: Row[], xKey: string, yKey: string, xLabel: string): EChartsOption {
  const xs = [...new Set(rows.map(r => Number(r[xKey])))].sort((a, b) => a - b);
  return { color: colors, tooltip: { trigger: 'axis' }, legend: { type: 'scroll', bottom: 0 },
    grid: { left: 55, right: 20, top: 25, bottom: 72 }, xAxis: { type: 'category', name: xLabel, nameLocation: 'middle', nameGap: 28, data: xs },
    yAxis: { type: 'value', min: 0, max: 1, name: 'Macro-F1' },
    series: methodKeys.map(method => ({ name: methods[method], type: 'line' as const, symbolSize: 7,
      data: xs.map(x => { const subset = rows.filter(r => r.method === method && Number(r[xKey]) === x); const v = avg(subset, yKey); return Number.isFinite(v) ? v : null; }) })) };
}

export default function RobustnessPage() {
  const [refresh, setRefresh] = useState(0), [k, setK] = useState(50), [method, setMethod] = useState('B3');
  const [fold, setFold] = useState('all'), [query, setQuery] = useState(''), [threshold, setThreshold] = useState(0.7);
  const [kind, setKind] = useState('noise'), [strength, setStrength] = useState(0.2), [step, setStep] = useState(0);
  const resource = useLiveResource<Envelope<Artifact>>('/api/v1/robustness/results', { refresh });
  const [corrSeed, corrFold] = (fold === 'all' ? '42/0' : fold).split('/');
  const corrResource = useLiveResource<Envelope<NonNullable<Artifact['correlation']>>>(`/api/v1/robustness/correlation?method=${method}&k=${k}&seed=${corrSeed}&fold=${corrFold}`, { refresh });
  const data = resource.data?.data;
  const summary = data?.summary ?? [], folds = data?.folds ?? [], robustness = data?.robustness ?? [];
  const selectedFolds = fold === 'all' ? folds : folds.filter(r => `${r.seed}/${r.fold}` === fold);
  const selectedRobustness = fold === 'all' ? robustness : robustness.filter(r => `${r.seed}/${r.fold}` === fold);
  const current = selectedFolds.filter(r => Number(r.k) === k && r.method === method);
  const currentSummary = summary.find(r => Number(r.k) === k && r.method === method);
  const features = (data?.features ?? []).filter(r => Number(r.k) === k && r.method === method && (fold === 'all' || `${r.seed}/${r.fold}` === fold) && String(r.gene).includes(query));
  const kinds = [...new Set(robustness.map(r => String(r.kind)))];
  const kindName: Record<string, string> = { noise: '高斯测量噪声', random_drop: '随机特征缺失', important_drop: '重要特征缺失', shift: '系统性表达偏移', drop_random: '随机特征缺失', drop_important: '重要特征缺失' };
  const chosenKind = kinds.includes(kind) ? kind : kinds[0] ?? kind;
  const strengths = [...new Set(selectedRobustness.filter(r => r.kind === chosenKind).map(r => Number(r.strength)))].sort((a,b) => a-b);
  const chosenStrength = strengths.includes(strength) ? strength : strengths[strengths.length - 1] ?? strength;
  const perturbed = selectedRobustness.filter(r => Number(r.k) === k && r.method === method && r.kind === chosenKind && Number(r.strength) === chosenStrength);
  const curveRows = [...selectedRobustness.filter(r=>Number(r.k)===k&&r.kind===chosenKind), ...selectedFolds.filter(r=>Number(r.k)===k).map(r=>({...r,strength:0}))];
  const overlapSets = methodKeys.map(m=>new Set((data?.features??[]).filter(r=>r.method===m&&Number(r.k)===k&&String(r.seed)===corrSeed&&String(r.fold)===corrFold).map(r=>String(r.gene))));
  const overlaps = overlapSets.flatMap((a,i)=>overlapSets.map((b,j)=>{const intersection=[...a].filter(v=>b.has(v)).length;const union=new Set([...a,...b]).size;return [i,j,union?intersection/union:0];}));
  const correlation = corrResource.data?.status === 'available' ? corrResource.data.data : undefined;
  const labels = correlation?.labels ?? [], matrix = correlation?.matrix ?? [];
  const heatmap = useMemo<EChartsOption>(() => ({ tooltip: { position: 'top' }, grid: { top: 15, bottom: 85, left: 85, right: 20 },
    xAxis: { type: 'category', data: labels, axisLabel: { show: labels.length <= 20, rotate: 60 } }, yAxis: { type: 'category', data: labels, axisLabel: { show: labels.length <= 50, fontSize: 9 } },
    visualMap: { min: -1, max: 1, calculable: true, orient: 'horizontal', left: 'center', bottom: 0, inRange: { color: ['#567fca', '#fff', '#b887cc'] } },
    series: [{ type: 'heatmap', data: matrix.flatMap((row, i) => row.map((v, j) => [j, i, v])) }] }), [labels, matrix]);
  const network = useMemo<EChartsOption>(() => ({ tooltip: {}, series: [{ type: 'graph', layout: 'circular', roam: true,
    label: { show: labels.length <= 25, fontSize: 10 }, emphasis: { focus: 'adjacency', label: { show: true } },
    data: labels.map(gene => ({ id: gene, name: gene, symbolSize: query && gene.includes(query) ? 24 : 10, itemStyle: { color: query && gene.includes(query) ? '#d89745' : '#648ace' } })),
    links: matrix.flatMap((row, i) => row.flatMap((value, j) => j > i && Math.abs(value) >= threshold ? [{ source: labels[i], target: labels[j], value: Number(value.toFixed(4)), lineStyle: { opacity: 0.35, width: 1 + Math.abs(value), color: value > 0 ? '#8d79bd' : '#23a598' } }] : [])) }] }), [labels, matrix, threshold, query]);
  const pipeline = ['当前训练折', 'ANOVA 判别排名 R', '分层重采样频率 S', '候选池相关性 D', '联合贪心选择 K', '标准化 + LinearSVC', '验证折受控扰动'];
  const explanation = ['验证样本和161例原保留样本不参与拟合。', '按训练折内分数排序归一化，处理常数与无效分数。', '只在当前训练折内部反复抽取80%样本。', '仅计算候选池相关性，惩罚与已入选特征的平均绝对相关性。', 'Score = R + 0.5S − 0.5D；固定权重，不反向挑选成绩。', '选择器和标准化器只拟合训练数据，C=1。', '噪声尺度、替代中位数与偏移尺度均来自训练折。'];
  return <div className="robustness-page">
    <header className="robustness-heading"><div><span className="robustness-kicker">640例开发集 · 独立研究扩展</span><h1>特征稳健性研究实验室</h1><p>比较判别能力、选择稳定性与特征冗余，观察同一组验证样本在受控扰动下的变化。</p></div><Tag color="blue">已有离线实验结果</Tag></header>
    <section className="robustness-protocol" aria-label="方法架构"><div className="robustness-flow">{pipeline.map((label, index) => <button key={label} aria-pressed={step === index} onClick={() => setStep(index)}><small>{index + 1}</small><span>{label}</span></button>)}</div><p>{explanation[step]}</p></section>
    <Alert type="info" content="此页面只查看真实离线实验，不触发现场计算。合成扰动不等于真实批次效应；匿名 gene_* 不代表已验证生物标志物。B4 为 MI–Pearson 同类对照，并非经典 mRMR。" />
    <div className="robustness-toolbar"><div className="robustness-field"><span>特征预算 K</span><Select aria-label="特征预算 K" value={k} onChange={setK} options={[10,20,50,100].map(v => ({ value: v, label: `${v} 个特征` }))} /></div><div className="robustness-field"><span>选择方案</span><Select aria-label="选择方案" value={method} onChange={setMethod} options={methodKeys.map(value => ({value,label:methods[value]}))} /></div><div className="robustness-field"><span>训练划分</span><Select aria-label="训练划分" value={fold} onChange={setFold} options={[{value:'all',label:'全部划分（描述性均值）'}, ...[...new Set(folds.map(r => `${r.seed}/${r.fold}`))].map(value => ({ value, label: `种子 / 折 ${value}` }))]} /></div><Button onClick={() => setRefresh(v => v + 1)}>刷新工件</Button></div>
    {resource.loading ? <Spin tip="正在读取真实实验工件…" /> : resource.error ? <Alert type="error" content={resource.error} /> : !data || resource.data?.status === 'unavailable' ? <Card><Empty description={resource.data?.message ?? '实验尚未就绪'} /></Card> : <>
      {resource.data?.status === 'partial' && <Alert type="warning" content="当前工件未标记完整，仅展示已经完成的实验；不要将部分结果解释为正式全部结果。" />}
      <div className="robustness-metrics">{[['干净数据 Macro-F1', avg(current,'macro_f1')], ['集合 Jaccard', currentSummary?.jaccard], ['平均绝对相关性', currentSummary?.redundancy], ['扰动后 Macro-F1', avg(perturbed,'macro_f1')]].map(([label,value]) => <div key={String(label)}><span>{label}</span><strong>{fmt(value)}</strong></div>)}</div>
      <div className="robustness-grid"><ChartPanel title="特征预算与分类能力" subtitle="共享外层划分；所有方法使用同一分类器，纵轴固定0–1" option={lines(selectedFolds, 'k','macro_f1','K')} />
      <ChartPanel title="稳定性与冗余对照" subtitle={`K=${k}，所有外层训练折的集合比较；Jaccard受预算影响`} option={{ tooltip: { trigger: 'axis' }, legend: { bottom: 0 }, grid: { left: 45, right: 15, bottom: 80, top: 25 }, xAxis: { type: 'category', data: methodKeys }, yAxis: { type:'value',min:0,max:1 }, series: ['jaccard','redundancy'].map((metric,i) => ({ type:'bar', name: i ? '平均绝对相关性' : '集合 Jaccard', itemStyle:{color:i?'#23a598':'#8970ce'}, data: methodKeys.map(m => { const value=summary.find(r=>r.method===m&&Number(r.k)===k)?.[metric]; return typeof value==='number'?value:null; }) })) }} /></div>
      <Card title="分类鲁棒性 · 已有实验条件查看" className="robustness-controls"><div className="robustness-perturb"><div className="robustness-field"><span>扰动类型</span><Select aria-label="扰动类型" value={chosenKind} onChange={setKind} options={kinds.map(value=>({value,label:kindName[value]??value}))} /></div><div><span>查看强度 {chosenStrength}（只切换已计算条件）</span><Slider aria-label="扰动强度" min={0} max={Math.max(1,strengths.length-1)} step={1} value={Math.max(0,strengths.indexOf(chosenStrength))} onChange={v=>setStrength(strengths[Number(v)]??0)} marks={Object.fromEntries(strengths.map((v,i)=>[i,String(v)]))} /></div></div><p>当前方法 {methods[method]}，K={k}；Macro-F1 下降 {fmt(avg(perturbed,'drop'))}，平均错误数 {fmt(avg(perturbed,'errors'),2)}，新增错误 {fmt(avg(perturbed,'new_errors'),2)}，纠正错误 {fmt(avg(perturbed,'corrected'),2)}。</p></Card>
      <div className="robustness-grid"><ChartPanel title="扰动强度与分类退化" subtitle={`${kindName[chosenKind]??chosenKind}；同一验证输入与固定扰动种子；K=${k}`} option={lines(curveRows,'strength','macro_f1','扰动强度')} />
      <ChartPanel title="逐折结果差异" subtitle="重复划分相互相关；散点为各折实测值，不是独立患者重复" option={{tooltip:{},legend:{bottom:0},grid:{left:50,right:20,bottom:60,top:20},xAxis:{type:'category',data:methodKeys},yAxis:{type:'value',min:0,max:1,name:'Macro-F1'},series:[{type:'scatter',symbolSize:9,itemStyle:{color:'#8970ce',opacity:.6},data:selectedFolds.filter(r=>Number(r.k)===k).map(r=>[String(r.method),Number(r.macro_f1)])}]}} /></div>
      <div className="robustness-grid"><ChartPanel title="同折特征集合交集" subtitle={`K=${k}，种子${corrSeed}/折${corrFold}；单元格为两方案入选集合的Jaccard`} option={{tooltip:{},grid:{left:45,right:20,top:15,bottom:75},xAxis:{type:'category',data:methodKeys},yAxis:{type:'category',data:methodKeys},visualMap:{min:0,max:1,orient:'horizontal',left:'center',bottom:0,inRange:{color:['#f0f6ff','#527bc5']}},series:[{type:'heatmap',data:overlaps,label:{show:true,formatter:(params)=>Number((params.value as number[])[2]).toFixed(2)}}]}} />
      <ChartPanel title="各癌种 Recall 变化" subtitle={`${methods[method]}，K=${k}；${kindName[chosenKind]??chosenKind} 强度${chosenStrength}`} option={{tooltip:{trigger:'axis'},legend:{bottom:0},grid:{left:45,right:20,top:20,bottom:60},xAxis:{type:'category',data:['BRCA','KIRC','COAD','LUAD','PRAD']},yAxis:{type:'value',min:0,max:1},series:[{type:'bar',name:'干净数据',data:['BRCA','KIRC','COAD','LUAD','PRAD'].map(c=>avg(current,`recall_${c}`)),itemStyle:{color:'#5289db'}},{type:'bar',name:'扰动后',data:['BRCA','KIRC','COAD','LUAD','PRAD'].map(c=>avg(perturbed,`recall_${c}`)),itemStyle:{color:'#8970ce'}}]}} /></div>
      <Card title="入选特征评分与记录"><Input value={query} onChange={setQuery} allowClear aria-label="搜索匿名特征" placeholder="搜索 gene_*；同时高亮相关性网络节点" style={{maxWidth:460,marginBottom:16}} /><p className="robustness-caption">当前筛选共 {features.length} 条记录。全部划分下，同一个特征可能出现多次；分数来自相应训练折。</p><Table rowKey={r=>`${r.seed}/${r.fold}/${r.gene}`} data={features} pagination={{pageSize:10,showTotal:true}} scroll={{x:850}} columns={[{title:'匿名特征',dataIndex:'gene'},{title:'种子',dataIndex:'seed'},{title:'折',dataIndex:'fold'},...['relevance','stability','redundancy','score'].map((key,i)=>({title:['判别排名 R','重采样频率 S','冗余 D','联合分数'][i],dataIndex:key,render:(v:unknown)=>fmt(v)}))]} /></Card>
      {correlation && <><div className="robustness-network-heading"><div><h2>训练侧表达相关性</h2><p>当前训练侧示例：{correlation.method}，K={correlation.k}，种子{correlation.seed}，折{correlation.fold}。上方选择全部划分时显示42/0；边仅表示相关性。</p></div><div className="robustness-field">网络边阈值 |r| ≥ {threshold.toFixed(2)}<Slider min={0.3} max={1} step={0.05} value={threshold} onChange={v=>setThreshold(Number(v))} /></div></div><div className="robustness-grid"><ChartPanel title="入选特征相关性热图" subtitle="Pearson r；只使用该折训练样本" option={heatmap} height={450} /><ChartPanel title="相关性网络" subtitle="可缩放、平移、悬停查看邻接关系；搜索框高亮特征" option={network} height={450} /></div></>}
      <details className="robustness-source"><summary>评价协议与结果来源</summary><pre>{JSON.stringify(data.protocol,null,2)}</pre><p>{resource.data?.source}</p><p>Jaccard、冗余与鲁棒性不能互相替代。缺失特征被替换为训练侧中位数；特征依赖不构成因果生物学证据。原161例保留样本未用于新方法选择。</p></details>
    </>}
  </div>;
}
