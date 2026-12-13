import type { Measurement } from './api';

export const metrics = {
  macro_f1: 'Macro-F1',
  jaccard_mean: 'Jaccard',
  mean_abs_correlation: '冗余',
  n_features: '特征数',
};
export type Metric = keyof typeof metrics;

export function rankResults<T extends Measurement>(rows: T[], metric: Metric): T[] {
  const direction = metric === 'mean_abs_correlation' || metric === 'n_features' ? 1 : -1;
  return [...rows].sort((a,b) => {
    const x = a[metric], y = b[metric];
    if (x == null) return y == null ? 0 : 1;
    return y == null ? -1 : (x-y)*direction;
  });
}
