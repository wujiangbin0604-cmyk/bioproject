"""Training-only frequency and discrete empirical-MI mRMR selection."""
import numpy as np
from sklearn.feature_selection import f_classif
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.model_selection import StratifiedShuffleSplit
from sklearn.utils.validation import check_X_y,check_array,check_is_fitted
import warnings

def anova_order(X,y):
    valid=np.flatnonzero(np.ptp(X,axis=0)>0)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        scores=f_classif(X[:,valid],y)[0]
    finite=np.isfinite(scores)
    order=valid[finite][np.argsort(-scores[finite],kind='stable')]
    return order,{'constant_count':int(X.shape[1]-len(valid)), 'nonfinite_nonconstant_count':int((~finite).sum())}

def frequency_k(X,y,candidates,subsamples,budgets):
    counts=np.zeros((len(budgets),len(candidates)),float);diagnostics=[]
    for idx in subsamples:
        order,diag=anova_order(X[idx],y[idx]);diagnostics.append(diag)
        if len(order)<max(budgets):raise ValueError('Insufficient valid subsample features')
        for j,k in enumerate(budgets):counts[j]+=np.isin(candidates,order[:k])/len(subsamples)
    return counts,diagnostics

def greedy(relevance,frequency,correlation,k,beta=.5,penalty=.5):
    relevance=np.asarray(relevance,float);frequency=np.asarray(frequency,float);correlation=np.asarray(correlation,float)
    if relevance.ndim!=1 or frequency.shape!=relevance.shape or correlation.shape!=(len(relevance),len(relevance)) or not 1<=k<=len(relevance):raise ValueError('Invalid score shapes or budget')
    if not all(np.isfinite(a).all() for a in [relevance,frequency,correlation]) or min(beta,penalty)<0:raise ValueError('Invalid scores or weights')
    chosen=[];scores=[];redundancy=[]
    for _ in range(k):
        d=np.zeros(len(relevance)) if not chosen else np.abs(correlation[:,chosen]).mean(axis=1)
        v=relevance+beta*frequency-penalty*d;v[chosen]=-np.inf
        j=int(np.argmax(v));chosen.append(j);scores.append(v[j]);redundancy.append(d[j])
    return np.array(chosen),np.array(scores),np.array(redundancy)

def discretize(X):
    mean=np.mean(X,axis=0);std=np.std(X,axis=0,ddof=0)
    lower=mean-std;upper=mean+std
    # Boundary equality belongs to the central state; thresholds training-only.
    states=np.where(X<lower,0,np.where(X>upper,2,1)).astype(np.int8)
    return states,lower,upper

def empirical_mi(a,b):
    """Plug-in MI in nats from exact empirical joint counts, zero terms omitted."""
    a=np.asarray(a);b=np.asarray(b)
    if a.ndim!=1 or b.ndim!=1 or len(a)!=len(b) or not len(a):raise ValueError('MI requires equally sized nonempty vectors')
    _,a=np.unique(a,return_inverse=True);_,b=np.unique(b,return_inverse=True)
    table=np.bincount(a*(b.max()+1)+b,minlength=(a.max()+1)*(b.max()+1)).reshape(a.max()+1,b.max()+1).astype(float)
    p=table/table.sum();den=p.sum(axis=1)[:,None]*p.sum(axis=0)[None,:];nz=p>0
    return float(np.sum(p[nz]*np.log(p[nz]/den[nz])))

def mi_statistics(states,y):
    m=states.shape[1];relevance=np.array([empirical_mi(states[:,j],y) for j in range(m)])
    redundancy=np.empty((m,m))
    for j in range(m):
        for q in range(j+1):redundancy[j,q]=redundancy[q,j]=empirical_mi(states[:,j],states[:,q])
    return relevance,redundancy

def mrmr_greedy(relevance,redundancy,k,criterion='MID',epsilon=1e-12):
    if criterion not in ['MID','MIQ']:raise ValueError('criterion must be MID or MIQ')
    relevance=np.asarray(relevance,float);redundancy=np.asarray(redundancy,float)
    if relevance.ndim!=1 or redundancy.shape!=(len(relevance),len(relevance)) or not 1<=k<=len(relevance):raise ValueError('Invalid MI shapes or budget')
    if not np.isfinite(relevance).all() or not np.isfinite(redundancy).all() or epsilon<=0:raise ValueError('Invalid MI values or epsilon')
    chosen=[];scores=[];ds=[]
    for _ in range(k):
        d=np.zeros(len(relevance)) if not chosen else redundancy[:,chosen].mean(axis=1)
        score=relevance.copy() if not chosen else relevance-d if criterion=='MID' else relevance/(d+epsilon)
        score[chosen]=-np.inf;j=int(np.argmax(score));chosen.append(j);scores.append(score[j]);ds.append(d[j])
    return np.array(chosen),np.array(scores),np.array(ds)

class RevisedSRGSelector(TransformerMixin,BaseEstimator):
    def __init__(self,k=50,beta=.5,penalty=.5,candidate_top_m=300,n_resamples=20,fraction=.8,random_state=42):
        self.k=k;self.beta=beta;self.penalty=penalty;self.candidate_top_m=candidate_top_m
        self.n_resamples=n_resamples;self.fraction=fraction;self.random_state=random_state
    def fit(self,X,y):
        names=np.asarray(X.columns) if hasattr(X,'columns') else None
        X,y=check_X_y(X,y,dtype=float)
        if len(np.unique(y))<2:raise ValueError('Need at least two classes')
        if not 1<=self.k<=self.candidate_top_m<=500 or min(self.beta,self.penalty)<0 or self.n_resamples<1:raise ValueError('Invalid configuration')
        order,self.diagnostics_=anova_order(X,y)
        if len(order)<self.k:raise ValueError('Insufficient valid features')
        self.candidates_=order[:self.candidate_top_m];self.relevance_=np.linspace(1,0,len(self.candidates_))
        sampler=StratifiedShuffleSplit(n_splits=self.n_resamples,train_size=self.fraction,random_state=self.random_state)
        self.subsamples_=[idx for idx,_ in sampler.split(X,y)]
        self.frequency_,self.resample_diagnostics_=frequency_k(X,y,self.candidates_,self.subsamples_,[self.k])
        self.frequency_=self.frequency_[0];self.correlation_=np.atleast_2d(np.corrcoef(X[:,self.candidates_],rowvar=False))
        self.order_,self.scores_,self.redundancies_=greedy(self.relevance_,self.frequency_,self.correlation_,self.k,self.beta,self.penalty)
        self.selected_=self.candidates_[self.order_];self.n_features_in_=X.shape[1]
        if names is not None:self.feature_names_in_=names
        return self
    def transform(self,X):
        check_is_fitted(self,'selected_');X=check_array(X,dtype=float)
        if X.shape[1]!=self.n_features_in_:raise ValueError('Feature count mismatch')
        return X[:,self.selected_]
    def get_support(self,indices=False):
        check_is_fitted(self,'selected_')
        if indices:return self.selected_.copy()
        mask=np.zeros(self.n_features_in_,bool);mask[self.selected_]=True;return mask
    def get_feature_names_out(self,input_features=None):
        check_is_fitted(self,'selected_');names=np.asarray(input_features if input_features is not None else getattr(self,'feature_names_in_',[f'gene_{i}' for i in range(self.n_features_in_)]))
        return names[self.selected_]
