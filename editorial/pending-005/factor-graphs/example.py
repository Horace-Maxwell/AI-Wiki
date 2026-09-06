from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import prod


def tree_marginals(n, factors):
    if type(n) is not int or not 1<=n<=8:
        raise ValueError('one to eight binary variables required')
    factors=list(factors)
    if len(factors)>12:raise ValueError('at most twelve factors')
    parsed=[];adj=[[] for _ in range(n+len(factors))]
    for j,(scope,weights) in enumerate(factors):
        scope=tuple(scope);weights=tuple(weights)
        if not 1<=len(scope)<=3 or len(set(scope))!=len(scope):
            raise ValueError('one to three distinct variables per factor')
        if any(type(v) is not int or not 0<=v<n for v in scope):
            raise ValueError('variable index outside graph')
        if len(weights)!=2**len(scope) or any(type(w) not in (int,F) or not 0<=w<=1000 for w in weights):
            raise ValueError('nonnegative rational binary table at most1000 required')
        parsed.append((scope,dict(zip(product((0,1),repeat=len(scope)),map(F,weights)))))
        for v in scope:adj[v].append(n+j);adj[n+j].append(v)
    seen=set();stack=[(0,-1)]
    while stack:
        node,parent=stack.pop()
        if node in seen:raise ValueError('factor graph contains a cycle')
        seen.add(node)
        stack.extend((other,node) for other in adj[node] if other!=parent)
    if len(seen)!=len(adj):raise ValueError('connected tree required')
    @lru_cache(None)
    def message(node,destination):
        if node<n:
            return tuple(prod((message(other,node)[x] for other in adj[node] if other!=destination),start=F(1)) for x in (0,1))
        scope,table=parsed[node-n];position=scope.index(destination);out=[F(0),F(0)]
        for state,weight in table.items():
            incoming=prod((message(v,node)[state[k]] for k,v in enumerate(scope) if v!=destination),start=F(1))
            out[state[position]]+=weight*incoming
        return tuple(out)
    marginals=[];partition=None
    for v in range(n):
        raw=[prod((message(f,v)[x] for f in adj[v]),start=F(1)) for x in (0,1)]
        z=sum(raw,F(0))
        if z==0:raise ValueError('all configurations have zero weight')
        if partition is not None and z!=partition:raise ArithmeticError('inconsistent tree normalization')
        partition=z;marginals.append(tuple(x/z for x in raw))
    return marginals,partition


if __name__ == '__main__':
    factors=[((0,),[1,2]),((0,1),[3,1,1,3]),((1,2),[2,1,1,2])]
    marginals,z=tree_marginals(3,factors)
    print('partition:',z)
    for i,m in enumerate(marginals):print('variable',i,':',*[str(v) for v in m])
    observed,z=tree_marginals(3,factors+[((1,),[0,1])])
    print('B=1 weight:',z)
    for i,m in enumerate(observed):print('conditioned',i,':',*[str(v) for v in m])
    parity=[((0,1,2),[1,0,0,1,0,1,1,0])]
    print('even-parity normalizer:',tree_marginals(3,parity)[1])
