from fractions import Fraction as F
from itertools import product


def chain_joint(unary_a, pair_ab, pair_bc):
    unary_a=list(unary_a);pair_ab=[list(row) for row in pair_ab];pair_bc=[list(row) for row in pair_bc]
    if len(unary_a)!=2 or any(len(table)!=2 or any(len(row)!=2 for row in table)
                             for table in (pair_ab,pair_bc)):
        raise ValueError('binary unary vector and two 2-by-2 pair tables required')
    values=unary_a+[x for table in (pair_ab,pair_bc) for row in table for x in row]
    if any(type(x) not in (int,F) or not 0<x<=1000 for x in values):
        raise ValueError('strictly positive rational potentials at most1000 required')
    weights={(a,b,c):F(unary_a[a])*F(pair_ab[a][b])*F(pair_bc[b][c])
             for a,b,c in product((0,1),repeat=3)}
    partition=sum(weights.values(),F(0))
    return {state:w/partition for state,w in weights.items()},partition


def conditional(joint, query, evidence=None):
    evidence={} if evidence is None else evidence
    for assignments in (query,evidence):
        if any(type(k) is not int or k not in (0,1,2) or type(v) is not int or v not in (0,1)
               for k,v in assignments.items()):
            raise ValueError('binary values indexed by0=A,1=B,2=C required')
    mass=sum((w for s,w in joint.items() if all(s[k]==v for k,v in evidence.items())),F(0))
    if not mass:raise ValueError('zero-probability evidence')
    selected=sum((w for s,w in joint.items() if all(s[k]==v for k,v in evidence.items())
                  and all(s[k]==v for k,v in query.items())),F(0))
    return selected/mass


if __name__ == '__main__':
    joint,z=chain_joint([1,2],[[3,1],[1,3]],[[2,1],[1,2]])
    print('partition:',z)
    print('joint masses in binary state order:',*[str(joint[s]) for s in sorted(joint)])
    print('P(A=1,C=1):',conditional(joint,{0:1,2:1}))
    print('P(A=1)P(C=1):',conditional(joint,{0:1})*conditional(joint,{2:1}))
    for b in (0,1):
        print('B='+str(b),'joint:',conditional(joint,{0:1,2:1},{1:b}),
              'product:',conditional(joint,{0:1},{1:b})*conditional(joint,{2:1},{1:b}))
    print('P(B=1|A=0,C=0):',conditional(joint,{1:1},{0:0,2:0}))
