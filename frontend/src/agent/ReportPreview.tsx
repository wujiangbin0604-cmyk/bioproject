import { useState } from 'react';
import { Button } from '@arco-design/web-react';
import { artifactUrl } from './api';
import type { ResearchTask } from './api';
import { splitReportSections } from './reportSections';

export function ReportPreview({ report,task }: { report: string; task:ResearchTask }) {
  const [raw,setRaw] = useState(false);
  // Support both the original report and the current research report's nested sections.
  const [intro,...sections] = splitReportSections(report);
  const files = task.evidence.filter(e => !e.path.endsWith('report.md') && !e.path.endsWith('.zip'));
  return <div className="agent-reader">
    <Button size="small" onClick={()=>setRaw(!raw)}>{raw ? '按章节阅读' : '查看原文'}</Button>
    <div className="agent-report-preview">
      {raw ? <pre>{report}</pre> : <>
        <pre>{intro.replace(/^# /,'').replaceAll('\x60','').trim()}</pre>
        {sections.map((section,i)=>{
          const [title,...lines] = section.split('\n');
          const evidence = title.trim()==='证据引用';
          const results = title.trim()==='实验结果' || title.trim()==='Results';
          const data = lines.filter(line=>line.startsWith('|')).map(line=>line.slice(1,-1).split('|'));
          return <details key={i} open={i===0 || results}>
            <summary>{title}{evidence && ' · SHA-256'}</summary>
            {evidence ? files.map(f=><a className="agent-file" key={f.path} href={artifactUrl(task.task_id, f.path)}>
              {f.path}<small>{f.sha256}</small>
            </a>) : results && data.length>1 ?
              <div className="agent-report-table"><table>
                <thead><tr>{data[0].map((col,j)=><th key={j}>{col}</th>)}</tr></thead>
                <tbody>{data.slice(2).map((row,j)=><tr key={j}>{row.map((cell,k)=><td key={k}>{cell}</td>)}</tr>)}</tbody>
              </table></div> :
              <pre>{lines.join('\n').replace(/^\x60{3}(?:json)?$/gm,'').trim() || '本次任务没有此项记录。'}</pre>}
          </details>;
        })}
      </>}
    </div>
  </div>;
}
