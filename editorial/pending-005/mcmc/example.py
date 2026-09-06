from fractions import Fraction as F
from math import lcm
from random import Random


def metropolis_matrix(weights, proposal):
    w=list(weights);q=[list(row) for row in proposal];n=len(w)
    if not 1<=n<=8 or len(q)!=n or any(len(row)!=n for row in q):
        raise ValueError('one to eight states and a square proposal required')
    if any(type(x) not in (int,F) or not 0<x<=1000000 for x in w):
        raise ValueError('positive rational target weights at most1000000 required')
    for row in q:
        if any(type(x) not in (int,F) or not 0<=x<=1 for x in row) or sum(row,F(0))!=1:
            raise ValueError('rational proposal rows summing to one required')
    w=list(map(F,w));q=[list(map(F,row)) for row in q]
    p=[[F(0) for _ in w] for _ in w]
    for i in range(n):
        for j in range(n):
            if i!=j and q[i][j]:p[i][j]=q[i][j]*min(F(1),w[j]*q[j][i]/(w[i]*q[i][j]))
        p[i][i]=1-sum(p[i],F(0))
    return p


def sample_mh(weights, proposal, steps=12000, burn=1000, seed=2026, start=0):
    metropolis_matrix(weights,proposal)
    w=list(map(F,weights));q=[list(map(F,row)) for row in proposal];n=len(w)
    if type(steps) is not int or not 1<=steps<=100000 or type(burn) is not int or not 0<=burn<=100000:
        raise ValueError('bounded integer sample count and burn-in required')
    if type(seed) is not int or not 0<=seed<2**32 or type(start) is not int or not 0<=start<n:
        raise ValueError('32-bit integer seed and valid starting state required')
    rng=Random(seed);tables=[]
    for row in q:
        denominator=lcm(*(x.denominator for x in row))
        tables.append((denominator,[int(x*denominator) for x in row]))
    counts=[0]*n;state=start;changes=0
    for t in range(burn+steps):
        denominator,masses=tables[state];draw=rng.randrange(denominator);candidate=0
        for j,mass in enumerate(masses):
            if draw<mass:candidate=j;break
            draw-=mass
        alpha=min(F(1),w[candidate]*q[candidate][state]/(w[state]*q[state][candidate]))
        old=state
        if rng.randrange(alpha.denominator)<alpha.numerator:state=candidate
        if t>=burn:
            counts[state]+=1;changes+=state!=old
    return counts,changes


if __name__ == '__main__':
    w=[1,2,4];q=[[F(1,2),F(1,3),F(1,6)] for _ in w]
    p=metropolis_matrix(w,q);pi=[F(x,sum(w)) for x in w]
    print('transition matrix:')
    for row in p:print(*[str(x) for x in row])
    print('target:',*[str(x) for x in pi])
    print('target times transition:',*[str(sum(pi[i]*p[i][j] for i in range(3))) for j in range(3)])
    counts,changes=sample_mh(w,q)
    print('retained counts:',counts)
    print('observed frequencies:',*[f'{x/sum(counts):.6f}' for x in counts])
    print('state changes among retained transitions:',changes)
