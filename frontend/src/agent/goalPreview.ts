import type { Constraints } from './api';

// Preview the same stricter-of-two limits as agent/planner.py. Never rewrite the request.
export function goalPreview(goal: string, limits: Constraints, datasets: string[]) {
  const text = goal.toLowerCase();
  const dataset = datasets.find(key => text.includes(key.toLowerCase()));
  const count = text.match(/(?:最多|不超过|上限)\s*(\d+)\s*个?(?:基因|特征)|top\s*(\d+)/)
    ?? text.match(/(\d+)\s*个?(?:基因|特征)/);
  const k = Number(count?.[1] ?? count?.[2]);
  const f1 = text.match(/(?:f1|性能|准确率)\s*(?:达到|>=|≥|目标|为)?\s*(0\.\d+|\d{2,3}%)/)?.[1];
  const target = f1 ? parseFloat(f1) / (f1.endsWith('%') ? 100 : 1) : 0;
  return {
    dataset,
    features: k >= 1 && k <= 500 ? Math.min(limits.max_features, k) : limits.max_features,
    score: Math.max(limits.target_macro_f1, target),
  };
}
