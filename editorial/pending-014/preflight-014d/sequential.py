"""Original sparse finite-order next-item model with explicit suffix backoff."""
import json
from collections import Counter
import numpy as np


def sequence(values, vocabulary):
    s=list(values)
    if any(not isinstance(i,(int,np.integer)) or isinstance(i,(bool,np.bool_)) or not 0<=i<vocabulary for i in s):
        raise ValueError('integer item IDs within the vocabulary required')
    return s


def fit(sessions, vocabulary=5, order=2, alpha=.5):
    if not isinstance(vocabulary,int) or vocabulary<1 or not isinstance(order,int) or order<0 or not np.isfinite(alpha) or alpha<=0:
        raise ValueError('positive vocabulary/smoothing and nonnegative order required')
    counts={};transitions=0
    for raw in sessions:
        s=sequence(raw,vocabulary)
        for t in range(1,len(s)):
            for depth in range(min(order,t)+1):
                context=tuple(s[t-depth:t]) if depth else ()
                if context not in counts:counts[context]=np.zeros(vocabulary)
                counts[context][s[t]]+=1
            transitions+=1
    return dict(counts=counts,vocabulary=vocabulary,order=order,alpha=float(alpha),transitions=transitions)


def predict(model,prefix):
    s=sequence(prefix,model['vocabulary']);counts=model['counts'];chosen=()
    for depth in range(min(len(s),model['order']),-1,-1):
        key=tuple(s[-depth:]) if depth else ()
        if key in counts:chosen=key;break
    row=counts.get(chosen,np.zeros(model['vocabulary']));alpha=model['alpha']
    return (row+alpha)/(row.sum()+alpha*len(row)),chosen


def evaluate(model,cases):
    if not cases:raise ValueError('nonempty held-out cases required')
    hits=[];nll=[]
    for prefix,target in cases:
        sequence([target],model['vocabulary']);p,_=predict(model,prefix)
        hits.append(int(np.argmax(p)==target));nll.append(-float(np.log(p[target])))
    return dict(hit_at_1=float(np.mean(hits)),nll=float(np.mean(nll)),cases=len(cases))


def before(events, cutoff):
    if any(len(row)!=2 or not isinstance(row[0],int) for row in events):raise ValueError('integer time/item pairs required')
    if any(events[i][0]>=events[i+1][0] for i in range(len(events)-1)):raise ValueError('strict time order required')
    return [item for time,item in events if time<=cutoff]


def demo():
    train=[[0,1,3]]*12+[[2,1,4]]*12+[[0,2,1,4]]*6
    heldout=[([0,1],3),([2,1],4)]*4
    rows=[]
    for order in [0,1,2]:
        m=fit(train,order=order);row=dict(order=order,**evaluate(m,heldout))
        row['probabilities']=[predict(m,p)[0].tolist() for p in [[0,1],[2,1]]];rows.append(row)
    model=fit(train);p,context=predict(model,[4,4,1])
    events=[(1,0),(2,1),(3,3),(4,4)]
    return dict(rows=rows,training_sessions=len(train),training_transitions=model['transitions'],
                prefix_at_2=before(events,2),backoff_context=list(context),backoff_probabilities=p.tolist(),
                same_bag=[dict(prefix=s,bag=dict(Counter(s)),probabilities=predict(model,s)[0].tolist()) for s in [[0,1],[1,0]]])


if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))
