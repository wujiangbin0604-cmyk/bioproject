import { useEffect, useState } from 'react';
import { Alert, Button, Card, Select, Space, Spin, Table, Tag, Tooltip } from '@arco-design/web-react';
import type { EChartsOption } from 'echarts';
import { ChartPanel } from '../components/ChartPanel';
import '../styles/formal-v2.less';

type Method = { id: string; label: string; canonical: string; alias: boolean };
type Summary = { method: string; k: number; clean_f1_mean: number; clean_f1_sd: number; jaccard_mean: number; jaccard_std: number; redundancy_mean: number; noise_drop_mean: number; random_drop_mean: number; important_drop_mean: number; shift_drop_mean: number };
type Curve = { method: string; k: number; kind: string; strength: number; f1_mean: number; drop_mean: number; between_fold_drop_sd: number; effective_seed_instances: number };
type Formal = { status: string; scope: { evaluation: string }; methods: Method[]; summary: Summary[]; curves: Curve[];
  jaccard_matrices: { k: number; methods: string[]; values: number[][] }[];
  diagnosis: { saturated_winner_steps: number; candidate_saturation_min: number; candidate_saturation_max: number };
  selection_changes: { new_method: string; reference: string; k: number; different_sets: number; same_sets: number; mean_replaced_genes: number }[];
  provenance: { file: string; sha256: string }[] };
const canonicalIds = ['B0','B3','R1','R3','mRMR_MID','mRMR_MIQ'];
const palette: Record<string,string> = { B0:'#317dc1',B3:'#ce8b3d',R1:'#8e70b6',R3:'#279687',mRMR_MID:'#cc6576',mRMR_MIQ:'#55a2b7' };
const short: Record<string,string> = { B0:'B0 · ANOVA',B1:'B1（=B0）',B2:'B2（=B3）',B3:'B3（=B2）',R1:'R1',R3:'R3',mRMR_MID:'MID',mRMR_MIQ:'MIQ' };
const kinds = ['noise','random_drop','important_drop','shift'];
const kindLabels: Record<string,string> = { noise:'高斯测量噪声',random_drop:'随机特征缺失',important_drop:'重要性优先删除',shift:'系统性表达偏移' };
const fixed = (v: number, digits=5) => v.toFixed(digits);

export default function FormalV2Page() {
  const [data,setData]=useState<Formal>(),[error,setError]=useState(''),[k,setK]=useState(20);
  const [selected,setSelected]=useState(canonicalIds),[metric,setMetric]=useState('f1');
  useEffect(()=>{const controller=new AbortController();fetch('/research/formal_v2_summary.json',{signal:controller.signal}).then(async response=>{
    if(!response.ok)throw new Error('公开研究汇总尚未就绪，请检查发布包中的研究文件。');
    const payload=await response.json() as Formal;if(payload.status!=='verified')throw new Error('研究汇总尚未通过正式验收。');setData(payload);
  }).catch(e=>{if(!controller.signal.aborted)setError(e instanceof Error?e.message:'研究文件读取失败');});return()=>controller.abort();},[]);
  const rows=(data?.summary??[]).filter(r=>r.k===k&&selected.includes(data?.methods.find(m=>m.id===r.method)?.canonical??r.method));
  const actual=rows.filter(r=>selected.includes(r.method)&&!data?.methods.find(m=>m.id===r.method)?.alias);
  const matrix=data?.jaccard_matrices.find(m=>m.k===k);
  const matrixMethods=matrix?.methods.filter(m=>selected.includes(data?.methods.find(item=>item.id===m)?.canonical??m))??[];
  const heatData=matrixMethods.flatMap((a,i)=>matrixMethods.map((b,j)=>[j,i,matrix!.values[matrix!.methods.indexOf(a)][matrix!.methods.indexOf(b)]]));
  const base={tooltip:{trigger:'axis' as const},grid:{left:55,right:22,top:32,bottom:78},legend:{bottom:0,type:'scroll' as const},xAxis:{type:'category' as const,data:actual.map(r=>short[r.method])},yAxis:{type:'value' as const,min:0,max:1}};
  const cleanOption: EChartsOption={...base,series:[{name:'干净 Macro-F1',type:'bar',barMaxWidth:45,itemStyle:{color:'#4a8bd1'},data:actual.map(r=>r.clean_f1_mean)}]};
  const tradeOption: EChartsOption={...base,series:[{name:'选集 Jaccard',type:'bar',data:actual.map(r=>r.jaccard_mean),itemStyle:{color:'#9276bd'}},{name:'平均绝对相关性',type:'bar',data:actual.map(r=>r.redundancy_mean),itemStyle:{color:'#40a99a'}}]};
  const heatOption: EChartsOption={tooltip:{position:'top'},grid:{left:95,right:25,top:15,bottom:100},xAxis:{type:'category',data:matrixMethods.map(m=>short[m]),axisLabel:{rotate:35}},yAxis:{type:'category',data:matrixMethods.map(m=>short[m])},visualMap:{min:0,max:1,orient:'horizontal',left:'center',bottom:0,inRange:{color:['#f1f6fc','#2f71b4']}},series:[{type:'heatmap',data:heatData,label:{show:matrixMethods.length<=8,formatter:p=>Number((p.value as number[])[2]).toFixed(2)}}]};
  function curveOption(kind: string): EChartsOption {
    const curves=(data?.curves??[]).filter(c=>c.k===k&&c.kind===kind&&selected.includes(c.method)&&!data?.methods.find(m=>m.id===c.method)?.alias);
    const bound=Math.max(.002,...curves.map(c=>Math.abs(c.drop_mean)))*1.2;
    return {tooltip:{trigger:'axis'},legend:{type:'scroll',bottom:0},grid:{left:62,right:22,top:25,bottom:78},xAxis:{type:'value',name:'扰动强度',nameLocation:'middle',nameGap:30,min:0,max:.2},
      yAxis:{type:'value',name:metric==='f1'?'Macro-F1':'F1下降量',min:metric==='f1'?0:-bound,max:metric==='f1'?1:bound},
      series:selected.map(method=>{const clean=data?.summary.find(r=>r.k===k&&r.method===method);return {name:short[method],type:'line' as const,symbolSize:7,itemStyle:{color:palette[method]},lineStyle:{color:palette[method]},data:[[0,metric==='f1'?clean?.clean_f1_mean:0],...curves.filter(c=>c.method===method).sort((a,b)=>a.strength-b.strength).map(c=>[c.strength,metric==='f1'?c.f1_mean:c.drop_mean])]};})};
  }
  return <div className="formal-v2-page"><header className="formal-v2-header"><div><Tag color="blue">第二轮已验收 · 静态正式结果</Tag><h1>特征选择创新研究 · 第二轮正式结果</h1><p>研究高维表达数据中稳定性、冗余与鲁棒性的权衡，保留失效机制与负面发现。</p></div><a className="formal-v2-paper" href="/research/manuscript.md" download>下载公开研究正文（Markdown）</a></header>
    <Alert type="info" content="来源：640 例开发样本、15 个相关外层划分；不是独立临床或外部验证。本页只展示已完成实验，不执行现场计算。" />
    {error?<Alert type="error" content={error}/>:!data?<Spin tip="正在载入已验收研究工件…"/>:<>
      <div className="formal-v2-controls"><div><span>特征预算</span><Space><Button type={k===20?'primary':'secondary'} onClick={()=>setK(20)} aria-pressed={k===20}>K = 20</Button><Button type={k===50?'primary':'secondary'} onClick={()=>setK(50)} aria-pressed={k===50}>K = 50</Button></Space></div><div className="formal-v2-methods"><span>联动比较方法（6个真实方法）</span><Select aria-label="第二轮比较方法" mode="multiple" value={selected} onChange={setSelected} options={data.methods.filter(m=>!m.alias).map(m=>({value:m.id,label:m.label}))} allowClear /></div></div>
      <Card title={`K=${k} 方法贡献总表`} extra={<Tag>点击列标题排序</Tag>}><p className="formal-v2-note">B1 与 B0、B2 与 B3 的原选集和预测等价。别名行仅帮助解释消融，不增加实验数或创新数。下降量为干净 F1 − 扰动后 F1；负值保留。</p><Table data={rows} rowKey="method" pagination={false} scroll={{x:1160}} columns={[
        {title:'方法',dataIndex:'method',width:180,render:(value:string)=><Tooltip content={data.methods.find(m=>m.id===value)?.label}><span>{short[value]}{data.methods.find(m=>m.id===value)?.alias&&<Tag size="small">别名</Tag>}</span></Tooltip>},
        {title:'干净 Macro-F1',dataIndex:'clean_f1_mean',sorter:(a:Summary,b:Summary)=>a.clean_f1_mean-b.clean_f1_mean,render:(v:number,r:Summary)=><Tooltip content={`15折均值 ± SD：${fixed(v)} ± ${fixed(r.clean_f1_sd)}`}>{fixed(v)}</Tooltip>},
        ...([['jaccard_mean','选集 Jaccard'],['redundancy_mean','平均冗余'],['noise_drop_mean','噪声退化'],['random_drop_mean','随机缺失退化'],['important_drop_mean','重要性删除退化'],['shift_drop_mean','偏移退化']] as const).map(([key,title])=>({title,dataIndex:key,sorter:(a:Summary,b:Summary)=>a[key]-b[key],render:(v:number)=>fixed(v)}))
      ]}/><p className="formal-v2-note">退化列均为强度0.20。随机扰动先在每折内平均5个种子；重要性删除为确定性条件，重复种子已去重。Jaccard为15个训练选集之间105个相关集合对的描述性均值。</p></Card>
      <div className="formal-v2-grid"><ChartPanel title="干净数据分类表现" subtitle={`K=${k} · 纵轴固定0–1；微小差别请结合精确数值及SD`} option={cleanOption} empty={!actual.length}/><ChartPanel title="稳定性与特征冗余" subtitle={`K=${k} · 同预算分别评价；两项指标不能相互替代`} option={tradeOption} empty={!actual.length}/></div>
      <div className="formal-v2-grid formal-v2-matrix"><ChartPanel title="方法间特征重合矩阵" subtitle={`K=${k} · 同一训练折内两种方法的Jaccard，再对15折取均值；含明确别名`} option={heatOption} height={440} empty={!matrixMethods.length}/><Card title="从选集变化到实际收益"><h2>选集改变，不能直接解释为性能改善。</h2>{data.selection_changes.filter(r=>r.k===k).map(r=><p key={r.new_method}><strong>{r.new_method} 对比 {r.reference}</strong>：{r.different_sets}/15 折改变选集，每折平均替换 {r.mean_replaced_genes.toFixed(2)} 个特征。</p>)}<p>R3 未表现出普遍优越性。K20 下冗余约束 B2（与原 B3 等价）的重要性删除退化更小；成熟 mRMR 对照在部分条件下优于联合方案。</p><p>这些比较支持方法适用边界的实证分析，不支持“联合新算法全面获胜”的主张。</p></Card></div>
      <section className="formal-v2-robustness"><div className="formal-v2-section-title"><div><h2>分类鲁棒性 · 同规则受控扰动</h2><p>分类器保持固定，仅扰动验证输入；尺度与替代中位数来自对应训练折。</p></div><Select aria-label="鲁棒曲线显示指标" value={metric} onChange={setMetric} options={[{value:'f1',label:'扰动后 Macro-F1（0–1）'},{value:'drop',label:'F1下降量（0为中心）'}]} /></div><div className="formal-v2-grid">{kinds.map(kind=><ChartPanel key={kind} title={kindLabels[kind]} subtitle={`K=${k} · ${kind==='important_drop'?'每个模型按自身系数重要性删除，删除目标不同；不是完全相同输入损伤。':'5个固定随机场，折内平均后汇总15折。'}`} option={curveOption(kind)} empty={!selected.length}/>)}</div><p className="formal-v2-note">表格和图表均为描述性汇总；15个划分相互相关，不当作15组独立患者。选择“下降量”可查看微小退化或改善，图中0为中心，未删除负值。</p></section>
      <div className="formal-v2-grid"><Card title="原稳定性项为何失效？"><Tag color="purple">训练侧机制核对</Tag><h2>{data.diagnosis.saturated_winner_steps.toLocaleString()} 个贪心赢家步骤处于 S300 最大值</h2><p>15折中，原前100步赢家的 S300 均为1。每个300维候选池有 {data.diagnosis.candidate_saturation_min}–{data.diagnosis.candidate_saturation_max} 个频率饱和特征。稳定性项虽然进入评分，却未在实际赢家路径上增加排序区分。</p><p>修订为进入全特征 Top-K 的频率 S_K，可改变部分名单；对所有方法共享原训练侧重采样，权重固定，未按验证成绩反复调参。</p></Card><Card title="成熟方法对照与科学边界"><h2>mRMR：相关性与冗余都使用互信息</h2><p>MID 使用类别 MI 减去已选特征平均 MI；MIQ 使用两者之商，分母固定加 10⁻¹²。共享训练侧 ANOVA Top300 候选池，训练均值±标准差离散为三态；分类器仍使用连续表达。</p><p>这是共享候选池下的标准 MID/MIQ 目标，不是原作者程序逐位复现，也不等于无候选池限制的全特征 mRMR。</p></Card></div>
      <Card title="研究局限与公开证据"><ul><li>单来源五癌种分类；无健康对照、无真正独立外部队列验证。</li><li>原161例保留集存在早期探索接触限制，未用于本轮方法选择。</li><li>噪声、删除与表达偏移属于计算模拟，不等于真实测序批次效应实验。</li><li>匿名 gene_* 仅为表达特征标识，不是已验证生物标志物或因果致癌基因。</li><li>没有健康人群筛查或临床诊断证据。较低冗余或较高稳定性不保证更强鲁棒性。</li></ul><Space wrap><a href="/research/manuscript.md" download>公开研究正文</a><a href="/research/formal_v2_summary.json" download>去标识化汇总 JSON</a><a href="/research/formal_v2_summary.schema.json" download>完整 JSON Schema</a></Space><details><summary>正式工件来源与摘要校验</summary><p>正式预测复算、训练侧方法审计与贡献分析复算均为 PASS。下列只列公开汇总来源文件名及哈希，不包含私有路径。</p>{data.provenance.map(p=><p key={p.file} className="formal-v2-hash"><strong>{p.file}</strong><code>{p.sha256}</code></p>)}</details></Card>
    </>}
  </div>;
}
