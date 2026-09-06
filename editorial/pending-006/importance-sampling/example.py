from fractions import Fraction as F
from itertools import product
from math import prod


def inputs(p, q, h):
    p,q,h=map(list,(p,q,h));n=len(p)
    if not 1<=n<=6 or len(q)!=n or len(h)!=n:
        raise ValueError('one to six states and matching vectors required')
    for v in (p,q):
        if any(type(x) not in (int,F) or not 0<x<=1 for x in v) or sum(v,F(0))!=1:
            raise ValueError('strictly positive rational probabilities summing to one required')
    if any(type(x) not in (int,F) or abs(x)>1000000 for x in h):
        raise ValueError('bounded rational function values required')
    return list(map(F,p)),list(map(F,q)),list(map(F,h))


def path_estimates(p, q, h, path):
    p,q,h=inputs(p,q,h);path=list(path)
    if not 1<=len(path)<=6 or any(type(i) is not int or not 0<=i<len(p) for i in path):
        raise ValueError('one to six valid integer state indices required')
    w=[p[i]/q[i] for i in path];weighted=sum((v*h[i] for v,i in zip(w,path)),F(0))
    return weighted/len(path),weighted/sum(w),sum(w)**2/sum(v*v for v in w)


def sampling_distribution(p, q, h, draws=2):
    p,q,h=inputs(p,q,h);n=len(p)
    if type(draws) is not int or not 1<=draws<=6 or n**draws>10000:
        raise ValueError('one to six draws and at most10000 paths required')
    mu=sum((a*b for a,b in zip(p,h)),F(0));rows=[]
    for path in product(range(n),repeat=draws):
        ordinary,normalized,ess=path_estimates(p,q,h,path)
        rows.append((path,prod(q[i] for i in path),ordinary,normalized,ess))
    moments={}
    for label,col in [('ordinary',2),('normalized',3)]:
        mean=sum((r[1]*r[col] for r in rows),F(0))
        var=sum((r[1]*(r[col]-mean)**2 for r in rows),F(0))
        moments[label]=(mean,mean-mu,var,var+(mean-mu)**2)
    return mu,rows,moments


if __name__=='__main__':
    p=[F(1,4),F(3,4)];q=[F(1,2),F(1,2)];h=[0,1]
    mu,rows,moments=sampling_distribution(p,q,h)
    print('target mean:',mu)
    print('path; probability; ordinary; normalized; weight ESS')
    for row in rows:print(row[0],*[str(x) for x in row[1:]],sep='; ')
    print('mean; bias; variance; MSE')
    for label,values in moments.items():print(label,*map(str,values),sep='; ')
    bad=[F(99,100),F(1,100)]
    print('rare-event proposal ordinary variance:',sampling_distribution(p,bad,h)[2]['ordinary'][2])
    print('all-zero path normalized estimate and ESS:',*[str(x) for x in path_estimates(p,bad,h,[0,0])[1:]])
