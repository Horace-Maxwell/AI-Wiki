from fractions import Fraction as F


def probability(values, positive=False):
    values=list(values)
    if not 1<=len(values)<=8 or any(type(v) not in (int,F) or not 0<=v<=1 or (positive and v==0) for v in values) or sum(values,F(0))!=1:
        raise ValueError('one to eight normalized rational probabilities required')
    return list(map(F,values))


def audit(source_x, target_x, eta_source, candidates, eta_target=None):
    ps=probability(source_x,True);pt=probability(target_x);n=len(ps)
    es=list(eta_source);et=list(es if eta_target is None else eta_target);candidates=[list(h) for h in candidates]
    if len(pt)!=n or len(es)!=n or len(et)!=n or any(type(v) not in (int,F) or not 0<=v<=1 for v in es+et):
        raise ValueError('matching rational conditional positive-label probabilities required')
    if not 1<=len(candidates)<=8 or any(len(h)!=n or any(type(v) is not int or v not in (0,1) for v in h) for h in candidates):
        raise ValueError('bounded binary candidate predictions required')
    ratios=[t/s for s,t in zip(ps,pt)];rows=[]
    for h in candidates:
        source_errors=[F(v) if pred==0 else 1-F(v) for v,pred in zip(es,h)]
        target_errors=[F(v) if pred==0 else 1-F(v) for v,pred in zip(et,h)]
        source=sum(p*e for p,e in zip(ps,source_errors))
        weighted=sum(p*w*e for p,w,e in zip(ps,ratios,source_errors))
        target=sum(p*e for p,e in zip(pt,target_errors));rows.append((source,weighted,target))
    return ratios,rows


def fit_constant(counts, target_x):
    counts=[list(row) for row in counts]
    if not 1<=len(counts)<=8 or any(len(row)!=2 or any(type(v) is not int or not 0<=v<=100000 for v in row) or sum(row)==0 for row in counts):
        raise ValueError('nonempty negative/positive count pairs required for each source category')
    total=sum(map(sum,counts));ps=[F(sum(row),total) for row in counts];eta=[F(row[1],sum(row)) for row in counts]
    ratios,rows=audit(ps,target_x,eta,[[0]*len(ps),[1]*len(ps)])
    source_best=min(range(2),key=lambda i:(rows[i][0],i))
    weighted_best=min(range(2),key=lambda i:(rows[i][1],i))
    return source_best,weighted_best,ps,eta,ratios


if __name__=='__main__':
    target_x=[F(1,10),F(9,10)];counts=[[81,9],[1,9]]
    separate,adapted,ps,eta,ratios=fit_constant(counts,target_x)
    print('unweighted/weighted constant labels:',separate,adapted)
    print('input importance ratios:',*[str(v) for v in ratios])
    candidates=[[0,0],[1,1],[0,1]]
    for name,target_eta in [('unchanged label mechanism',eta),('flipped label mechanism',[1-v for v in eta])]:
        _,rows=audit(ps,target_x,eta,candidates,target_eta)
        print(name,'(source, weighted source, actual target risk)')
        for h,row in zip(candidates,rows):print(h,*map(str,row))
