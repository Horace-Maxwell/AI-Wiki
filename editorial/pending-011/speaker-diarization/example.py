"""Original small clustering and overlap-aware time scoring; no audio inference."""
import itertools
import json
import numpy as np


def finite(value):
    return type(value) in (int,float) and np.isfinite(value)


def segments(rows):
    if not isinstance(rows,(list,tuple)) or len(rows)>32:raise ValueError('At most32 explicit segments')
    out=[]
    for row in rows:
        if not isinstance(row,(list,tuple)) or len(row)!=3:raise ValueError('Use start,end,label triples')
        start,end,label=row
        if not finite(start) or not finite(end) or not 0<=start<end<=100:
            raise ValueError('Finite half-open intervals in [0,100] seconds')
        if not isinstance(label,str) or not 1<=len(label)<=24:raise ValueError('Short speaker labels required')
        out.append((float(start),float(end),label))
    if len({x[2] for x in out})>6:raise ValueError('At most6 speakers per annotation')
    out.sort()
    for label in {x[2] for x in out}:
        chosen=sorted((a,b) for a,b,c in out if c==label)
        if any(b>c for (a,b),(c,d) in zip(chosen,chosen[1:])):
            raise ValueError('Overlapping tracks with the same label must first be merged')
    return out


def score(reference,hypothesis,region=(0.,10.),collar=0.,skip_overlap=False):
    ref,hyp=segments(reference),segments(hypothesis)
    if not isinstance(region,(list,tuple)) or len(region)!=2 or not all(finite(x) for x in region) or not 0<=region[0]<region[1]<=100:
        raise ValueError('Explicit nonempty evaluation region in [0,100]')
    if not finite(collar) or not 0<=collar<=2 or type(skip_overlap) is not bool:
        raise ValueError('Collar full width0..2 and Boolean overlap policy')
    lo,hi=region;boundaries=[t for a,b,_ in ref for t in (a,b)]
    edges={float(lo),float(hi)}
    for a,b,_ in ref+hyp:edges.update([max(lo,min(hi,a)),max(lo,min(hi,b))])
    for t in boundaries:edges.update([max(lo,min(hi,t-collar/2)),max(lo,min(hi,t+collar/2))])
    edges=sorted(edges);atoms=[]
    for a,b in zip(edges,edges[1:]):
        mid=(a+b)/2;r={c for x,y,c in ref if x<=mid<y};h={c for x,y,c in hyp if x<=mid<y}
        if collar and any(abs(mid-t)<collar/2 for t in boundaries):continue
        if skip_overlap and len(r)>1:continue
        atoms.append(dict(start=a,end=b,reference=sorted(r),hypothesis=sorted(h)))
    rl=sorted({x for atom in atoms for x in atom['reference']});hl=sorted({x for atom in atoms for x in atom['hypothesis']})
    n=max(len(rl),len(hl));overlap=np.zeros((n,n))
    for atom in atoms:
        dt=atom['end']-atom['start']
        for h in atom['hypothesis']:
            for r in atom['reference']:overlap[hl.index(h),rl.index(r)]+=dt
    # Exhaustive bounded assignment, not a claimed cubic Hungarian implementation.
    best=();mass=-1.
    for assignment in itertools.permutations(range(n)):
        value=sum(overlap[i,j] for i,j in enumerate(assignment))
        if value>mass:mass=value;best=assignment
    mapping={h:(rl[best[i]] if best[i]<len(rl) and overlap[i,best[i]]>0 else None) for i,h in enumerate(hl)}
    total=dict(reference=0.,correct=0.,miss=0.,false_alarm=0.,confusion=0.,evaluated_time=0.)
    for atom in atoms:
        r,h=atom['reference'],atom['hypothesis'];dt=atom['end']-atom['start']
        correct=sum(mapping[label] in r for label in h)
        counts=dict(reference=len(r),correct=correct,miss=max(0,len(r)-len(h)),
                    false_alarm=max(0,len(h)-len(r)),confusion=min(len(r),len(h))-correct)
        atom['counts']=counts;total['evaluated_time']+=dt
        for key,value in counts.items():total[key]+=dt*value
    errors=total['miss']+total['false_alarm']+total['confusion']
    return dict(**total,error_time=errors,der=errors/total['reference'] if total['reference'] else None,
                mapping=mapping,cooccurrence=overlap.tolist(),atoms=atoms,
                collar_full_width=collar,skip_overlap=skip_overlap)


def agglomerate(embeddings,threshold=.3):
    raw=np.asarray(embeddings)
    if raw.ndim!=2 or raw.dtype.kind not in 'fiu' or not 1<=len(raw)<=12 or not 1<=raw.shape[1]<=8:
        raise ValueError('Use1..12 small real embeddings')
    x=raw.astype(float)
    if not np.isfinite(x).all() or np.max(abs(x))>20 or not finite(threshold) or not 0<=threshold<=2:
        raise ValueError('Finite vectors and cosine-distance threshold0..2')
    norm=np.linalg.norm(x,axis=1)
    if (norm<1e-10).any():raise ValueError('Nonzero embeddings required')
    x=x/norm[:,None];distance=np.clip(1-x@x.T,0,2)
    groups=[(i,) for i in range(len(x))];trace=[]
    while len(groups)>1:
        candidates=[(float(distance[np.ix_(a,b)].mean()),i,j) for i,a in enumerate(groups) for j,b in enumerate(groups) if i<j]
        value,i,j=min(candidates)
        if value>threshold:break
        trace.append(dict(left=list(groups[i]),right=list(groups[j]),distance=value))
        merged=tuple(sorted(groups[i]+groups[j]));groups=[g for k,g in enumerate(groups) if k not in (i,j)]+[merged];groups.sort()
    labels=np.zeros(len(x),int)
    for k,g in enumerate(groups):labels[list(g)]=k
    return dict(labels=labels.tolist(),merges=trace,distance=distance.tolist(),linkage='average pairwise cosine distance')


def demo():
    reference=[(0,3,'A'),(2,5,'B')]
    hypothesis=[(.2,3,'x'),(3,5.2,'y')]
    vectors=[[1,.1],[1,-.1],[.1,1],[-.1,1],[-1,0]]
    renamed=[(a,b,{'x':'q','y':'p'}[c]) for a,b,c in hypothesis]
    return dict(reference=reference,hypothesis=hypothesis,
                strict=score(reference,hypothesis,(0,6)),renamed=score(reference,renamed,(0,6)),
                collar=score(reference,hypothesis,(0,6),collar=.4),
                without_overlap=score(reference,hypothesis,(0,6),skip_overlap=True),
                empty=score([],[(1,2,'x')],(0,3)),
                clustering=agglomerate(vectors),embeddings=vectors,
                scope='Supplied segments and embeddings; no segmentation network, speaker identity or source separation.')


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))
