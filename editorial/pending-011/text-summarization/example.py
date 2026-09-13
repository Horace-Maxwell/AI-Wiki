"""Original extractive teaching baseline: sentence graph and redundancy penalty.

Jaccard edges deliberately differ from the original TextRank overlap/log-length
weights. No abstractive generator, semantic truth checker or corpus benchmark.
"""
from collections import Counter
import json
import re
import numpy as np


def tokens(text):
    if not isinstance(text,str) or len(text)>10000:raise ValueError('Use a short English teaching string')
    return re.findall(r'[a-z0-9]+',text.lower())


def sentences(values):
    if isinstance(values,str):raise ValueError('Supply a list of already split sentences')
    values=list(values)
    if len(values)>64:raise ValueError('At most64 sentences')
    for value in values:tokens(value)
    return values


def similarity(values):
    values=sentences(values);sets=[set(tokens(x)) for x in values];w=np.zeros((len(values),len(values)))
    for i in range(len(values)):
        for j in range(i):
            union=sets[i]|sets[j]
            w[i,j]=w[j,i]=len(sets[i]&sets[j])/len(union) if union else 0.
    return w


def rank(w,damping=.85,tolerance=1e-10,max_steps=5000):
    w=np.asarray(w,dtype=float)
    if w.ndim!=2 or w.shape[0]!=w.shape[1] or not 1<=len(w)<=64 or not np.isfinite(w).all() or (w<0).any():
        raise ValueError('Use a finite nonnegative square graph with1..64 vertices')
    if isinstance(damping,bool) or not np.isfinite(damping) or not 0<=damping<=.99:raise ValueError('Damping must be in[0,.99]')
    if not np.isfinite(tolerance) or not 1e-14<=tolerance<=1e-3:raise ValueError('Tolerance must be in[1e-14,1e-3]')
    if isinstance(max_steps,bool) or not isinstance(max_steps,int) or not 1<=max_steps<=10000:raise ValueError('Use1..10000 iterations')
    n=len(w);scale=w.max(1,keepdims=True)
    scaled=np.divide(w,scale,out=np.zeros_like(w),where=scale>0);mass=scaled.sum(1,keepdims=True)
    transition=np.divide(scaled,mass,out=np.full_like(w,1/n),where=mass>0)
    transition=damping*transition+(1-damping)/n;score=np.full(n,1/n)
    for step in range(1,max_steps+1):
        score=score@transition
        residual=float(np.abs(score@transition-score).sum());bound=residual/(1-damping)
        if bound<=tolerance:break
    return dict(scores=score,transition=transition,iterations=step,residual=residual,l1_error_bound=bound,converged=bound<=tolerance)


def select(values,scores,w,budget=20,relevance_weight=.7):
    values=sentences(values);scores=np.asarray(scores,dtype=float);w=np.asarray(w,dtype=float);n=len(values)
    if scores.shape!=(n,) or w.shape!=(n,n) or not np.isfinite(scores).all() or (scores<0).any() or not np.isfinite(w).all() or ((w<0)|(w>1)).any():raise ValueError('Invalid sentence scores/similarities')
    if isinstance(budget,bool) or not isinstance(budget,int) or not 0<=budget<=4096:raise ValueError('Use a token budget in0..4096')
    if isinstance(relevance_weight,bool) or not np.isfinite(relevance_weight) or not 0<=relevance_weight<=1:raise ValueError('Weight must be in[0,1]')
    relevance=scores/scores.max() if n and scores.max()>0 else np.zeros(n)
    costs=[len(tokens(x)) for x in values];selected=[];steps=[];remaining=budget
    while True:
        choices=[]
        for i in range(n):
            if i in selected or costs[i]==0 or costs[i]>remaining:continue
            redundancy=max((w[i,j] for j in selected),default=0.)
            gain=float(relevance_weight*relevance[i]-(1-relevance_weight)*redundancy)
            choices.append((-gain,i,redundancy))
        if not choices:break
        negative,i,redundancy=min(choices)
        if -negative<=0:break
        selected.append(i);remaining-=costs[i];steps.append(dict(sentence=i,gain=-negative,redundancy=float(redundancy),cost=costs[i]))
    order=sorted(selected)
    return dict(selection_order=selected,source_order=order,text=' '.join(values[i] for i in order),used_tokens=budget-remaining,steps=steps)


def rouge1(prediction,reference):
    """Single-reference unigram overlap only; not the complete ROUGE package."""
    p=Counter(tokens(prediction));r=Counter(tokens(reference));npred=sum(p.values());nref=sum(r.values())
    if not nref:raise ValueError('The reference must contain tokens')
    overlap=sum((p&r).values());precision=overlap/npred if npred else 0.;recall=overlap/nref
    return dict(overlap=overlap,predicted_tokens=npred,reference_tokens=nref,precision=precision,recall=recall,f1=2*overlap/(npred+nref))


def demo():
    docs=['Ada opened the observatory on Monday.',
          'The observatory opened on Monday for school visitors.',
          'Bo repaired the telescope on Tuesday.',
          'The telescope repair was delayed by rain.',
          'Ada said no public visits would happen on Tuesday.']
    w=similarity(docs);r=rank(w);chosen=select(docs,r['scores'],w,budget=18)
    reference='The observatory opened on Monday. No public visits would happen on Tuesday.'
    # A deliberately bad negation deletion can retain substantial unigram overlap.
    faithful='No public visits would happen on Tuesday.';negation_deleted='Public visits would happen on Tuesday.'
    return dict(sentences=docs,weights=w.tolist(),scores=r['scores'].tolist(),iterations=r['iterations'],
        residual=r['residual'],l1_error_bound=r['l1_error_bound'],converged=r['converged'],
        summary=chosen,rouge1=rouge1(chosen['text'],reference),
        negation_example=dict(reference=faithful,candidate=negation_deleted,rouge1=rouge1(negation_deleted,faithful)),
        conditions='Five invented sentences; Jaccard graph; English regex tokens;18-token budget; no semantic correctness score')


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
