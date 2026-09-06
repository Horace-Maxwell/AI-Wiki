from fractions import Fraction as F
from itertools import product
from math import isfinite,prod


def belief_propagation(unary, edges, rate=1.0, tolerance=1e-12, max_steps=500):
    unary=[list(row) for row in unary];n=len(unary)
    if not 1<=n<=8 or any(len(row)!=2 for row in unary):
        raise ValueError('one to eight binary unary tables required')
    if any(type(v) not in (int,float) or not isfinite(v) or not 1e-6<=v<=10 for row in unary for v in row):
        raise ValueError('finite positive potentials in [1e-6,10] required')
    adj=[[] for _ in range(n)];tables={}
    for key,table in edges.items():
        if len(key)!=2 or any(type(v) is not int for v in key) or not 0<=key[0]<key[1]<n:
            raise ValueError('edge keys must be increasing valid index pairs')
        table=[list(row) for row in table]
        if len(table)!=2 or any(len(row)!=2 for row in table) or any(type(v) not in (int,float) or not isfinite(v) or not 1e-6<=v<=10 for row in table for v in row):
            raise ValueError('positive binary pair table required')
        tables[key]=table;i,j=key;adj[i].append(j);adj[j].append(i)
    if type(rate) not in (int,float) or not isfinite(rate) or not 0<rate<=1:
        raise ValueError('update rate in (0,1] required')
    if type(tolerance) not in (int,float) or not isfinite(tolerance) or not 1e-15<=tolerance<=1e-3:
        raise ValueError('tolerance in [1e-15,1e-3] required')
    if type(max_steps) is not int or not 1<=max_steps<=1000:
        raise ValueError('integer maximum steps in [1,1000] required')
    def pair(i,j,xi,xj):
        return tables[i,j][xi][xj] if i<j else tables[j,i][xj][xi]
    messages={(i,j):[.5,.5] for i in range(n) for j in adj[i]}
    for iteration in range(1,max_steps+1):
        updated={}
        for i,j in messages:
            raw=[sum(unary[i][xi]*pair(i,j,xi,xj)*prod(messages[k,i][xi] for k in adj[i] if k!=j) for xi in (0,1)) for xj in (0,1)]
            normalizer=sum(raw);candidate=[x/normalizer for x in raw]
            updated[i,j]=[(1-rate)*messages[i,j][x]+rate*candidate[x] for x in (0,1)]
        residual=max((abs(updated[key][x]-messages[key][x]) for key in messages for x in (0,1)),default=0.0)
        messages=updated
        if residual<=tolerance:break
    beliefs=[]
    for i in range(n):
        raw=[unary[i][x]*prod(messages[k,i][x] for k in adj[i]) for x in (0,1)]
        beliefs.append([x/sum(raw) for x in raw])
    return beliefs,iteration,residual,residual<=tolerance


def exact_reference(unary,edges):
    n=len(unary);weights={}
    for state in product((0,1),repeat=n):
        weight=prod((F(unary[i][state[i]]) for i in range(n)),start=F(1))
        for (i,j),table in edges.items():weight*=F(table[state[i]][state[j]])
        weights[state]=weight
    z=sum(weights.values(),F(0))
    return [[sum((w for s,w in weights.items() if s[i]==x),F(0))/z for x in (0,1)] for i in range(n)]


if __name__ == '__main__':
    unary=[[1,2],[1,1],[1,1]]
    chain={(0,1):[[3,1],[1,3]],(1,2):[[2,1],[1,2]]}
    triangle={**chain,(0,2):[[3,1],[1,3]]}
    for name,edges in [('chain',chain),('triangle',triangle)]:
        b,it,res,converged=belief_propagation(unary,edges)
        exact=exact_reference(unary,edges)
        print(name,'steps:',it,'message residual:',f'{res:.3e}','stopped:',converged)
        print('belief P(1):',*[f'{row[1]:.9f}' for row in b])
        print('exact P(1):',*[str(row[1]) for row in exact])
        print('maximum marginal error:',f'{max(abs(row[1]-float(ref[1])) for row,ref in zip(b,exact)):.9f}')
    print('one-step triangle stopped:',belief_propagation(unary,triangle,max_steps=1)[3])
