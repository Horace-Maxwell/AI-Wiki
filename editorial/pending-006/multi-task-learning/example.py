from fractions import Fraction as F
from itertools import product


def coupled_fit(tasks, coupling=1):
    tasks=[list(values) for values in tasks]
    if len(tasks)!=2 or any(not 1<=len(values)<=32 for values in tasks):
        raise ValueError('exactly two tasks, each with one to32 observations required')
    if any(type(v) not in (int,F) or abs(v)>1000000 for values in tasks for v in values):
        raise ValueError('bounded rational observations required')
    if type(coupling) not in (int,F) or not 0<=coupling<=1000:
        raise ValueError('nonnegative rational coupling at most1000 required')
    means=[sum(map(F,values),F(0))/len(values) for values in tasks]
    center=sum(means)/2;difference=(means[0]-means[1])/(1+2*F(coupling))
    return center+difference/2,center-difference/2


def exact_risk(truth, coupling):
    truth=list(truth)
    if len(truth)!=2 or any(type(v) not in (int,F) or abs(v)>100 for v in truth):
        raise ValueError('two bounded rational true means required')
    risk=F(0)
    for noise in product((-1,1),repeat=2):
        estimates=coupled_fit([[truth[i]+noise[i]] for i in range(2)],coupling)
        risk+=sum((estimate-F(theta))**2 for estimate,theta in zip(estimates,truth))/8
    return risk


if __name__=='__main__':
    print('separate fits for means1 and3:',*[str(v) for v in coupled_fit([[0,2],[2,4]],0)])
    print('coupled fits at lambda1:',*[str(v) for v in coupled_fit([[0,2],[2,4]],1)])
    for truth in [(2,2),(0,4)]:
        print('true task means:',truth)
        for coupling in (0,1):print('lambda:',coupling,'exact average estimation MSE:',exact_risk(truth,coupling))
