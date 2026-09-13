"""Original finite annotation-budget experiment, not a language benchmark.

Two invented varieties reverse a cue's label. A supplied transfer prior may
help the larger group while hurting the smaller group. Enumerate all subsets.
"""
import itertools
import json
import math
import numpy as np

CUES=('bright','dim')


def records(values,allow_empty=False):
    rows=[dict(r) for r in values]
    if not (0 if allow_empty else 1)<=len(rows)<=128:raise ValueError('Use a bounded sample list')
    for r in rows:
        if set(r)!={'id','group','cue','label'} or any(not isinstance(r[k],str) or not r[k] or len(r[k])>40 for k in ['id','group']) or r['cue'] not in CUES or type(r['label']) is not int or r['label'] not in (0,1):raise ValueError('Invalid invented annotation record')
    if len({r['id'] for r in rows})!=len(rows):raise ValueError('Annotation IDs must be unique')
    return rows


def fit(training,source_mean=None,strength=2.):
    rows=records(training,True);means=dict(zip(CUES,[.5,.5])) if source_mean is None else dict(source_mean)
    if set(means)!=set(CUES) or not all(np.isfinite(x) and 0<x<1 for x in means.values()):raise ValueError('One strict interior prior mean per cue required')
    if isinstance(strength,bool) or not np.isscalar(strength) or not np.isfinite(strength) or not 0<strength<=100:raise ValueError('Positive bounded prior strength required')
    counts={}
    for r in rows:
        key=(r['group'],r['cue']);success,total=counts.get(key,(0,0));counts[key]=(success+r['label'],total+1)
    return dict(counts=counts,prior=means,strength=float(strength),training_ids={r['id'] for r in rows})


def posterior(model,group,cue):
    if cue not in CUES or not isinstance(group,str) or not group:raise ValueError('Known cue and group name required')
    success,total=model['counts'].get((group,cue),(0,0));strength=model['strength'];mu=model['prior'][cue]
    alpha=strength*mu+success;beta=strength*(1-mu)+total-success;s=alpha+beta
    return dict(alpha=alpha,beta=beta,mean=alpha/s,variance=alpha*beta/(s*s*(s+1)),target_labels=total)


def evaluate(model,test):
    rows=records(test)
    if any(r['id'] in model['training_ids'] for r in rows):raise ValueError('Evaluation IDs overlap labeled training examples')
    groups={};correct=0
    for r in rows:
        # An exact .5 posterior is assigned class0, consistently in both methods.
        label=int(posterior(model,r['group'],r['cue'])['mean']>.5);ok=int(label==r['label'])
        previous,total=groups.get(r['group'],(0,0));groups[r['group']]=(previous+ok,total+1);correct+=ok
    per={g:dict(correct=c,total=n,accuracy=c/n) for g,(c,n) in sorted(groups.items())}
    return dict(micro=correct/len(rows),macro=sum(x['accuracy'] for x in per.values())/len(per),
                worst_group=min(x['accuracy'] for x in per.values()),per_group=per)


def learning_curve(pool,test,budgets,source_mean=None,strength=2.):
    pool=records(pool,True);test=records(test);budgets=list(budgets)
    if len(pool)>12 or not budgets or len(set(budgets))!=len(budgets) or any(type(k) is not int or not 0<=k<=len(pool) for k in budgets):raise ValueError('Enumerate unique budgets within a pool of at most12')
    if {r['id'] for r in pool}&{r['id'] for r in test}:raise ValueError('Hold evaluation IDs out of the annotation pool')
    out=[]
    for k in budgets:
        metrics=[]
        for selected in itertools.combinations(range(len(pool)),k):
            score=evaluate(fit([pool[i] for i in selected],source_mean,strength),test)
            metrics.append([score[key] for key in ('micro','macro','worst_group')])
        a=np.array(metrics)
        out.append(dict(budget=k,subsets=len(metrics),mean=dict(zip(('micro','macro','worst_group'),a.mean(axis=0).tolist())),
                        subset_std=dict(zip(('micro','macro','worst_group'),a.std(axis=0).tolist())),
                        minimum_macro=float(a[:,1].min()),maximum_macro=float(a[:,1].max())))
    return out


def invented_data():
    pool=[];test=[]
    for group,repeats in [('common',4),('rare',2)]:
        for cue in CUES:
            label=int(cue=='bright') if group=='common' else int(cue=='dim')
            for i in range(repeats):pool.append(dict(id=f'train-{group}-{cue}-{i}',group=group,cue=cue,label=label))
            for i in range(4 if group=='common' else 1):test.append(dict(id=f'test-{group}-{cue}-{i}',group=group,cue=cue,label=label))
    return pool,test


def demo():
    pool,test=invented_data();prior={'bright':.9,'dim':.1};budgets=[0,1,2,4,8,12]
    rare=[r for r in pool if r['group']=='rare' and r['cue']=='bright']
    updates=[posterior(fit(rare[:k],prior),'rare','bright') for k in range(3)]
    return dict(pool=pool,test=test,prior=prior,prior_strength=2.,
                scratch=learning_curve(pool,test,budgets),transfer=learning_curve(pool,test,budgets,prior),
                rare_bright_posteriors=updates,zero_label_transfer=evaluate(fit([],prior),test),
                conditions='All annotation subsets of a12-item invented pool; fixed disjoint10-item test set. Subset standard deviations are not confidence intervals for real languages. Group/cue features and source priors are supplied.')


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
