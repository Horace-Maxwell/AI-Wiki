"""Explicit chrF-style scoring, aggregation and exact paired empirical resampling.

Not SacreBLEU-compatible: one reference, stated empty/order rules and 0–1 scale.
No statistical guarantee follows from tiny invented examples.
"""
from collections import Counter
from itertools import product
import json
import math
import unicodedata
import numpy as np


def config(order=3,beta=2.,whitespace=False,lowercase=False):
    if type(order) is not int or not 1<=order<=6:raise ValueError('Order must be 1–6')
    if isinstance(beta,bool) or not isinstance(beta,(int,float)) or not math.isfinite(beta) or not 0<beta<=10:raise ValueError('Beta must be in (0,10]')
    if type(whitespace) is not bool or type(lowercase) is not bool:raise ValueError('Flags must be boolean')
    return dict(order=order,beta=float(beta),whitespace=whitespace,lowercase=lowercase)


def sentence_stats(hypothesis,reference,options):
    options=config(**options)
    def clean(s):
        if not isinstance(s,str) or len(s)>200:raise ValueError('Use text of at most 200 code points')
        if options['lowercase']:s=s.casefold()
        return s if options['whitespace'] else ''.join(s.split())
    h=clean(hypothesis);r=clean(reference);rows=[]
    for n in range(1,options['order']+1):
        a=Counter(h[i:i+n] for i in range(len(h)-n+1));b=Counter(r[i:i+n] for i in range(len(r)-n+1))
        rows.append([sum((a & b).values()),sum(a.values()),sum(b.values())])
    return np.array(rows,dtype=np.int64)


def from_stats(rows,beta):
    # Rows are internal validated integer counts; orders lacking either side are excluded.
    active=rows[(rows[:,1]>0)&(rows[:,2]>0)]
    if not len(active):return dict(precision=0.,recall=0.,score=0.,effective_order=0)
    p=float(np.mean(active[:,0]/active[:,1]));r=float(np.mean(active[:,0]/active[:,2]));den=beta*beta*p+r
    return dict(precision=p,recall=r,score=(1+beta*beta)*p*r/den if den else 0.,effective_order=len(active))


def corpus(hypotheses,references,options=None):
    c=config(**({} if options is None else options))
    if not isinstance(hypotheses,(list,tuple)) or not isinstance(references,(list,tuple)) or len(hypotheses)!=len(references) or not 1<=len(hypotheses)<=64:raise ValueError('Use 1–64 aligned sentence pairs')
    rows=np.array([sentence_stats(h,r,c) for h,r in zip(hypotheses,references)])
    result=from_stats(rows.sum(axis=0),c['beta']);result['macro']=float(np.mean([from_stats(row,c['beta'])['score'] for row in rows]))
    result['signature']=f"teaching-chrf-v1|nrefs:1|order:{c['order']}|beta:{c['beta']}|space:{c['whitespace']}|casefold:{c['lowercase']}|eff:both-nonempty|empty:0|scale:0-1|unicode:{unicodedata.unidata_version}"
    result['counts']=rows.tolist();return result


def paired_bootstrap(a,b,references,options=None):
    if not 1<=len(references)<=5:raise ValueError('Exact enumeration is limited to 1–5 aligned items')
    c=config(**({} if options is None else options));ra=corpus(a,references,c);rb=corpus(b,references,c)
    sa=np.array(ra['counts']);sb=np.array(rb['counts']);n=len(references);deltas=[]
    for indices in product(range(n),repeat=n):
        counts=np.bincount(indices,minlength=n)
        x=np.einsum('i,ijk->jk',counts,sa);y=np.einsum('i,ijk->jk',counts,sb)
        deltas.append(from_stats(x,c['beta'])['score']-from_stats(y,c['beta'])['score'])
    values=sorted(deltas)
    def quantile(q):return values[max(0,math.ceil(q*len(values))-1)]
    return dict(observed=ra['score']-rb['score'],resamples=n**n,mean=float(np.mean(values)),
                interval95=[quantile(.025),quantile(.975)],positive_fraction=sum(x>0 for x in values)/len(values),
                minimum=values[0],maximum=values[-1],
                scope='Exact empirical paired resampling distribution; positive_fraction is not a p-value or probability of real-world superiority.')


def demo():
    refs=['abcdefghij','xy'];a=['abcdefghij','zz'];b=['abcdxxxxxx','xy'];c=config(order=1,beta=1)
    # A preserves the long item; B preserves the short item. Same lengths on both sides.
    reference='The room is not open.';wrong='The room is open.'
    return dict(aggregation=dict(references=refs,a=a,b=b,A=corpus(a,refs,c),B=corpus(b,refs,c)),
                negation=dict(reference=reference,candidate=wrong,score=corpus([wrong],[reference])),
                settings=[corpus(['A B'],['ab'],config(order=2,whitespace=space,lowercase=case)) for space,case in [(False,False),(False,True),(True,True)]],
                paired=paired_bootstrap(a,b,refs,c),identical=paired_bootstrap(a,a,refs,c))


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
