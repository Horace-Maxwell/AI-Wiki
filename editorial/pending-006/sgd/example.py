from fractions import Fraction as F
from itertools import product
from random import Random


def objective(theta,targets):
    if not targets:raise ValueError('targets required')
    return sum((theta-F(y))**2 for y in targets)/(2*len(targets))


def replay(targets,indices,theta=F(0),rate=F(1,2),schedule='constant'):
    y=tuple(F(v) for v in targets);theta=F(theta);rate=F(rate)
    if not 1<=len(y)<=16 or any(abs(v)>100 for v in y):raise ValueError('one to 16 bounded targets required')
    if schedule not in ('constant','mean') or not 0<rate<=1:raise ValueError('supported schedule and rate in (0,1] required')
    ids=tuple(indices)
    if len(ids)>64 or any(type(i) is not int or not 0<=i<len(y) for i in ids):raise ValueError('up to 64 valid integer sample indices required')
    history=[theta]
    for t,i in enumerate(ids,1):
        eta=rate if schedule=='constant' else F(1,t)
        theta-=eta*(theta-y[i]);history.append(theta)
    return history


def sampled(targets,steps,seed=7,schedule='constant'):
    if type(steps) is not int or not 0<=steps<=64 or not targets:raise ValueError('bounded step count and nonempty targets required')
    rng=Random(seed);ids=[rng.randrange(len(targets)) for _ in range(steps)]
    return ids,replay(targets,ids,schedule=schedule)


if __name__=='__main__':
    y=(-1,1,3);ids,history=sampled(y,8)
    print('sample indices:',ids)
    print('constant-rate parameters:',[str(v) for v in history])
    print('full objective after each update:',[str(objective(v,y)) for v in history])
    for schedule in ('constant','mean'):
        endings=[replay(y,ids,schedule=schedule)[-1] for ids in product(range(3),repeat=5)]
        mu=sum(endings)/len(endings);variance=sum((v-mu)**2 for v in endings)/len(endings)
        print(schedule,'five-step exact mean / variance:',str(mu),str(variance))
