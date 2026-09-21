"""Original score-fusion fixture; these scores are authored, not model outputs."""
import json
import math
A={0:12.,5:11.,3:10.,1:2.,7:1.}
B={4:.95,7:.9,3:.89,2:.2,0:.1}
RELEVANT={0,4,5,7}

def order(scores):
    if any(type(i) is not int or not math.isfinite(s) for i,s in scores.items()):
        raise ValueError('integer IDs and finite scores required')
    return sorted(scores,key=lambda i:(-scores[i],i))

def rrf(rankings,constant=60.):
    if not math.isfinite(constant) or constant<0:raise ValueError('nonnegative constant required')
    scores={}
    for ranking in rankings:
        if any(type(i) is not int for i in ranking) or len(ranking)!=len(set(ranking)):
            raise ValueError('each list must contain unique integer IDs')
        for rank,i in enumerate(ranking,1):scores[i]=scores.get(i,0.)+1/(constant+rank)
    return scores

def blend(a,b,weight=.5,normalize=False):
    order(a);order(b)
    if not math.isfinite(weight) or not 0<=weight<=1:raise ValueError('weight in [0,1] required')
    ids=set(a)|set(b);rows=[]
    for source in [a,b]:
        values={i:source.get(i,0.) for i in ids}
        if normalize and values:
            lo=min(values.values());span=max(values.values())-lo
            values={i:(v-lo)/span if span else 0. for i,v in values.items()}
        rows.append(values)
    return {i:weight*rows[0][i]+(1-weight)*rows[1][i] for i in ids}

def demo():
    a=order(A);b=order(B);fused=order(rrf([a,b]));scaled={i:100*s for i,s in B.items()}
    rows=[]
    for depth in [1,3,5]:
        pool=set(a[:depth])|set(b[:depth]);rank=order(rrf([a[:depth],b[:depth]]))[:4]
        rows.append(dict(depth=depth,pool_size=len(pool),candidate_recall=len(pool&RELEVANT)/4,
                         ids=rank,relevance_recall=len(set(rank)&RELEVANT)/4))
    return dict(a=a,b=b,rrf=fused,rrf_scaled=order(rrf([a,order(scaled)])),
        raw=order(blend(A,B)),raw_scaled=order(blend(A,scaled)),
        normalized=order(blend(A,B,normalize=True)),normalized_scaled=order(blend(A,scaled,normalize=True)),
        precision_at4=[len(set(r[:4])&RELEVANT)/4 for r in [a,b,fused]],depths=rows,
        scope='Authored two-ranker score tables; missing scores filled with zero before optional min-max normalization.')

if __name__=='__main__':print(json.dumps(demo(),sort_keys=True,allow_nan=False))
