"""Adapters for audited offline research code; no import of CLI scripts or holdout data."""
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from .srg_original import SRGSelector
from .research_methods import RevisedSRGSelector, anova_order, discretize, mi_statistics, mrmr_greedy

class ResearchSelector(TransformerMixin, BaseEstimator):
    def __init__(self, method='srg_v2', k=50, seed=42):
        self.method, self.k, self.seed = method, k, seed

    def fit(self, X, y):
        self.n_features_in_ = X.shape[1]
        self.n_samples_seen_ = len(X)
        candidates = max(self.k, min(300, X.shape[1]))
        if self.method in {'srg', 'srg_v2'}:
            cls = SRGSelector if self.method == 'srg' else RevisedSRGSelector
            self.selector_ = cls(k=self.k, candidate_top_m=candidates, random_state=self.seed, n_resamples=20).fit(X,y)
            self.mask_ = self.selector_.get_support()
            selected = self.selector_.selected_
            values = self.selector_.scores_
        elif self.method == 'mrmr':
            order, self.diagnostics_ = anova_order(X,y)
            if len(order) < self.k:
                raise ValueError('mRMR有效特征不足')
            pool = order[:candidates]
            states, _, _ = discretize(X[:,pool])
            relevance, redundancy = mi_statistics(states,y)
            order, values, _ = mrmr_greedy(relevance,redundancy,self.k,criterion='MID')
            selected = pool[order]
            self.mask_ = np.zeros(X.shape[1],bool)
            self.mask_[selected] = True
        else:
            raise ValueError('未知研究选择方法')
        self.scores_ = np.full(X.shape[1],-np.inf)
        self.scores_[selected] = values
        return self

    def transform(self,X):
        if X.shape[1] != self.n_features_in_:
            raise ValueError('特征维度不匹配')
        return X[:,self.mask_]

    def get_support(self):
        return self.mask_
