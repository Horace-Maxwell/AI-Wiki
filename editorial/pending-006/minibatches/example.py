from fractions import Fraction as F
from itertools import product, combinations

TARGETS=(-3,-1,1,3)


def batch_step(theta, indices, rate=F(1,4)):
    indices=list(indices)
    if type(theta) not in (int,F) or abs(theta)>16 or type(rate) not in (int,F) or not 0<=rate<=1:
        raise ValueError('bounded rational parameter and rate required')
    if not 1<=len(indices)<=4 or any(type(i) is not int or not 0<=i<4 for i in indices):
        raise ValueError('one to four valid sample indices required')
    gradient=sum((F(theta)-TARGETS[i] for i in indices),F(0))/len(indices)
    return F(theta)-rate*gradient,gradient


def full_loss(theta):
    return sum(((theta-a)**2 for a in TARGETS),F(0))/8


def audit(theta=1, batch_size=2, replacement=True):
    if type(batch_size) is not int or not 1<=batch_size<=4 or type(replacement) is not bool:
        raise ValueError('batch size from 1 to 4 and a Boolean replacement policy required')
    draws=product(range(4),repeat=batch_size) if replacement else combinations(range(4),batch_size)
    outcomes=[batch_step(theta,indices) for indices in draws]
    mean=sum(g for _,g in outcomes)/len(outcomes)
    variance=sum((g-mean)**2 for _,g in outcomes)/len(outcomes)
    expected_loss=sum(full_loss(updated) for updated,_ in outcomes)/len(outcomes)
    return len(outcomes),mean,variance,expected_loss


if __name__=='__main__':
    for replacement in (True,False):
        print('replacement:',replacement,'draws, mean gradient, gradient variance, expected next loss:',
              *[str(v) for v in audit(replacement=replacement)])
    updated,gradient=batch_step(1,range(4))
    print('full-gradient step: parameter',updated,'loss',full_loss(updated))
    theta=-F(1,2)
    print('two-label reshuffle after first label -1: remaining gradient',theta-1,'full gradient',theta)
