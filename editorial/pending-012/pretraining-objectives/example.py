"""Exact information comparison on a positive, noisy-parity distribution."""
import itertools
import json
import numpy as np


def distribution(noise=.1):
    if not 0<noise<1:raise ValueError('Noise must be in (0,1)')
    rows=np.array(list(itertools.product([0,1],repeat=3)))
    p=np.array([(1-noise if (a^b)==c else noise)/4 for a,b,c in rows])
    return rows,p


def conditional(rows,p,target,observed=()):
    target=tuple(target);observed=tuple(observed)
    if not target or len(set(target+observed))!=len(target+observed) or not set(target+observed)<=set(range(rows.shape[1])):
        raise ValueError('Target and observed index sets must be disjoint and valid')
    q=[]
    for row in rows:
        context=np.all(rows[:,observed]==row[list(observed)],axis=1)
        matches=np.all(rows[:,target]==row[list(target)],axis=1)
        q.append(p[context & matches].sum()/p[context].sum())
    return np.array(q)


def entropy(rows,p,target,observed=()):
    q=conditional(rows,p,target,observed)
    return float(-p@np.log(q))


def demo():
    rows,p=distribution()
    ar=[entropy(rows,p,[i],range(i)) for i in range(3)]
    mlm=[entropy(rows,p,[i],[j for j in range(3) if j!=i]) for i in range(3)]
    independent=sum(entropy(rows,p,[i],[0]) for i in (1,2))
    joint=entropy(rows,p,[1,2],[0])
    # Scores below use different visible evidence and target units.
    return dict(rows=rows.tolist(),probabilities=p.tolist(),autoregressive_terms=ar,
                autoregressive_per_token=float(np.mean(ar)),single_mask_terms=mlm,
                two_missing_independent_total=independent,two_missing_joint_total=joint,
                two_missing_joint_per_token=joint/2, independent_extra_nats=independent-joint,
                joint_entropy=float(-p@np.log(p)),
                scope='Exact Bayes conditional entropies in nats, no fitted model or cross-objective performance ranking')


if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
