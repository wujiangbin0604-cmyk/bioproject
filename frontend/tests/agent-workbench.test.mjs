import test from 'node:test';
import assert from 'node:assert/strict';
import { helixAngle } from '../src/agent/motion.ts';
import { goalPreview } from '../src/agent/goalPreview.ts';
import { splitReportSections } from '../src/agent/reportSections.ts';

test('report sections include evidence headings in both report formats', () => {
  for (const report of [
    '# Report\n## 实验结果\n|实验 ID|\n## 证据引用\n|工件|SHA-256|',
    '# Report\n## Results\n|实验 ID|\n## Reproducibility\n### 证据引用\n|工件|SHA-256|',
  ]) {
    const sections = splitReportSections(report);
    assert.ok(sections.some(s => s.startsWith('证据引用\n|工件|SHA-256|')));
    assert.ok(sections.some(s => /^(实验结果|Results)\n/.test(s)));
  }
});
import { foldSeries, stageStatus } from '../src/agent/stages.ts';

test('each model has independent folds and missing points remain empty', () => {
  assert.deepEqual(foldSeries([
    { algorithm:'a',fold:2,macro_f1:.92 }, { algorithm:'b',fold:1,macro_f1:.85 },
  ],3), [{algorithm:'a',scores:[null,.92,null]}, {algorithm:'b',scores:[.85,null,null]}]);
});

test('timeline represents actual tool states, even after an interruption', () => {
  const task = { status:'running', calls:[{name:'create_experiment',arguments:{selection:'anova'},status:'running'}] };
  assert.equal(stageStatus(task,0),'pending');
  assert.equal(stageStatus(task,1),'completed');
  assert.equal(stageStatus(task,2),'running');
  assert.equal(stageStatus({...task,status:'paused'},2),'stopped');
  assert.equal(stageStatus({...task,status:'cancelled'},2),'stopped');
  assert.equal(stageStatus({...task,status:'failed'},2),'failed');
  assert.equal(stageStatus({...task,status:'completed',report:'report.md'},4),'completed');
});

test('DNA makes one turn every 20 seconds independently of frame rate', () => {
  assert.ok(Math.abs(helixAngle(10000) - helixAngle(0) - Math.PI) < 1e-10);
  assert.equal(helixAngle(20000), helixAngle(0));
  assert.equal(helixAngle(124567), helixAngle(4567));
});
test('preview respects stricter task limits without changing the submitted form', () => {
  const limits = { target_macro_f1: .9, max_features: 50 };
  const preview = text => goalPreview(text, limits, ['gse45827']);
  assert.deepEqual(preview('GSE45827 最多 20 个特征，Macro-F1 ≥ 0.85'),
    { dataset:'gse45827', features:20, score:.9 });
  assert.deepEqual(preview('Top 100，性能达到 94%'), { dataset:undefined, features:50, score:.94 });
  assert.deepEqual(limits, { target_macro_f1:.9, max_features:50 });
});

import { rankResults } from '../src/agent/ranking.ts';

test('metric ranking retains ties, excludes no rows and keeps missing measurements last', () => {
  const rows = [
    { name:'a',macro_f1:.8,mean_abs_correlation:null },
    { name:'b',macro_f1:.9,mean_abs_correlation:.5 },
    { name:'c',macro_f1:.9,mean_abs_correlation:.1 },
  ];
  assert.deepEqual(rankResults(rows,'macro_f1').map(r=>r.name),['b','c','a']);
  assert.deepEqual(rankResults(rows,'mean_abs_correlation').map(r=>r.name),['c','b','a']);
  assert.equal(rows[0].name,'a');
});
