from fractions import Fraction as F
from itertools import product


def collider_joint(pa, pb, pc):
    keys=set(product((0,1),repeat=2))
    if set(pc)!=keys or any(type(v) is not int for key in pc for v in key):
        raise ValueError('C table requires exactly the four binary parent tuples')
    values=[pa,pb,*pc.values()]
    if any(type(v) not in (int,F) or not 0<=v<=1 for v in values):
        raise ValueError('rational probabilities in [0,1] required')
    pa,pb=F(pa),F(pb)
    result={}
    for a,b,c in product((0,1),repeat=3):
        p=F(pc[a,b])
        result[a,b,c]=(pa if a else 1-pa)*(pb if b else 1-pb)*(p if c else 1-p)
    return result


def probability(joint, query, evidence=None):
    evidence={} if evidence is None else evidence
    names={'A':0,'B':1,'C':2}
    for assignments in (query,evidence):
        if any(k not in names or type(v) is not int or v not in (0,1)
               for k,v in assignments.items()):
            raise ValueError('binary assignments to A, B or C required')
    denominator=numerator=F(0)
    for state,mass in joint.items():
        if all(state[names[k]]==v for k,v in evidence.items()):
            denominator+=mass
            if all(state[names[k]]==v for k,v in query.items()):numerator+=mass
    if denominator==0: raise ValueError('evidence has zero probability')
    return numerator/denominator


if __name__ == '__main__':
    c={(0,0):F(1,100),(1,0):F(4,5),(0,1):F(7,10),(1,1):F(19,20)}
    joint=collider_joint(F(1,5),F(1,10),c)
    print('joint mass:',sum(joint.values()))
    for query,evidence in [({'A':1},{}),({'A':1},{'B':1}),({'C':1},{}),
                           ({'A':1},{'C':1}),({'A':1},{'C':1,'B':1}),
                           ({'A':1},{'C':1,'B':0})]:
        print(query,'given',evidence,':',probability(joint,query,evidence))
