"""Training-only, bounded-candidate stability/redundancy selector."""
import warnings
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_selection import f_classif, mutual_info_classif
from sklearn.model_selection import StratifiedShuffleSplit
from sklearn.utils.validation import check_X_y, check_array, check_is_fitted


def rank_score(values):
    order = np.argsort(-values, kind='stable')
    result = np.empty(len(values), float)
    result[order] = np.linspace(1, 0, len(values))
    return result


class SRGSelector(TransformerMixin, BaseEstimator):
    def __init__(self, k=50, alpha=1., beta=.5, penalty=.5, n_resamples=20,
                 fraction=.8, candidate_top_m=300, random_state=42, relevance='anova'):
        self.k=k; self.alpha=alpha; self.beta=beta; self.penalty=penalty
        self.n_resamples=n_resamples; self.fraction=fraction
        self.candidate_top_m=candidate_top_m; self.random_state=random_state; self.relevance=relevance

    def fit(self, X, y):
        names = np.asarray(X.columns, dtype=object) if hasattr(X, 'columns') else None
        X,y=check_X_y(X,y, dtype=float)
        if len(np.unique(y)) < 2: raise ValueError('At least two classes required')
        if not 1 <= self.k <= self.candidate_top_m <= 500: raise ValueError('Require 1 <= K <= M <= 500')
        if min(self.alpha,self.beta,self.penalty)<0 or self.n_resamples<1 or not 0<self.fraction<1:
            raise ValueError('Invalid weights/resampling settings')
        self.n_features_in_=X.shape[1]
        if names is not None: self.feature_names_in_=names
        valid=np.flatnonzero(np.ptp(X,axis=0)>0)
        if len(valid)<self.k: raise ValueError('Not enough nonconstant features')
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            f=f_classif(X[:,valid],y)[0]
        if not np.isfinite(f).all(): raise ValueError('Nonfinite ANOVA score on nonconstant feature')
        m=min(self.candidate_top_m,len(valid))
        self.candidates_=valid[np.argsort(-f,kind='stable')[:m]]
        self.relevance_=np.linspace(1,0,m)
        self.frequency_=np.zeros(m)
        self.subsamples_=[];self.resample_diagnostics_=[]
        sampler=StratifiedShuffleSplit(n_splits=self.n_resamples,train_size=self.fraction,random_state=self.random_state)
        for idx,_ in sampler.split(X,y):
            self.subsamples_.append(idx)
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                sub=f_classif(X[idx][:,valid],y[idx])[0]
            finite=np.isfinite(sub)
            self.resample_diagnostics_.append({'nonfinite_count':int((~finite).sum()),'constant_count':int((np.ptp(X[idx][:,valid],axis=0)==0).sum())})
            if finite.sum()<m:raise ValueError('Insufficient finite subsample scores')
            sub=np.where(finite,sub,-np.inf)
            top=valid[np.argsort(-sub,kind='stable')[:m]]
            self.frequency_+=np.isin(self.candidates_,top)/self.n_resamples
        if self.relevance=='mi':
            mi=mutual_info_classif(X[:,self.candidates_],y,random_state=self.random_state,n_jobs=1)
            self.relevance_=rank_score(mi)
        elif self.relevance!='anova': raise ValueError('Unknown relevance')
        self.correlation_=np.corrcoef(X[:,self.candidates_],rowvar=False)
        if not np.isfinite(self.correlation_).all(): raise ValueError('Invalid candidate correlation')
        chosen=[]; scores=[]; redundancies=[]
        base=self.alpha*self.relevance_+self.beta*self.frequency_
        for _ in range(self.k):
            d=np.abs(self.correlation_[:,chosen]).mean(axis=1) if chosen else np.zeros(m)
            score=base-self.penalty*d
            score[chosen]=-np.inf
            j=int(np.argmax(score)); chosen.append(j);scores.append(score[j]);redundancies.append(d[j])
        self.order_=np.asarray(chosen);self.scores_=np.asarray(scores);self.redundancies_=np.asarray(redundancies)
        self.selected_=self.candidates_[self.order_]
        self.diagnostics_={'constant_features':int(X.shape[1]-len(valid)), 'candidate_count':m}
        return self

    def transform(self,X):
        check_is_fitted(self,'selected_')
        X=check_array(X,dtype=float)
        if X.shape[1]!=self.n_features_in_: raise ValueError('Feature count mismatch')
        return X[:,self.selected_]

    def get_support(self,indices=False):
        check_is_fitted(self,'selected_')
        if indices:return self.selected_.copy()
        mask=np.zeros(self.n_features_in_,bool);mask[self.selected_]=True;return mask

    def get_feature_names_out(self,input_features=None):
        check_is_fitted(self,'selected_')
        names=np.asarray(input_features if input_features is not None else getattr(self,'feature_names_in_',
                         [f'gene_{i}' for i in range(self.n_features_in_)]))
        if len(names)!=self.n_features_in_:raise ValueError('Feature names mismatch')
        return names[self.selected_]
