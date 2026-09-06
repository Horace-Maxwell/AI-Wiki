from fractions import Fraction as F
from math import exp, fsum, log


def distribution(lam):
    logits = [0.0,lam,2*lam]
    shift = max(logits)
    weights = [exp(v-shift) for v in logits]
    total = fsum(weights)
    return [w/total for w in weights]


def maxent_three(mu):
    if type(mu) not in (int,F) or not 0 <= mu <= 2:
        raise ValueError('rational mean in [0,2] required')
    if mu == 0: return [1.0,0.0,0.0],None
    if mu == 2: return [0.0,0.0,1.0],None
    if not F(1,1024) <= mu <= 2-F(1,1024):
        raise ValueError('interior numerical domain is [1/1024,2047/1024]')
    target = float(mu); lo,hi = -16.0,16.0
    for _ in range(80):
        mid = (lo+hi)/2
        if mid == lo or mid == hi: break
        p = distribution(mid)
        if p[1]+2*p[2] < target: lo=mid
        else: hi=mid
    lam=(lo+hi)/2; p=distribution(lam)
    if abs(p[1]+2*p[2]-target)>1e-12:
        raise ArithmeticError('mean residual exceeds tolerance')
    return p,lam


def entropy(p):
    return -fsum(float(x)*log(float(x)) for x in p if x)


if __name__ == '__main__':
    q=[F(1,7),F(2,7),F(4,7)]
    fitted,lam=maxent_three(F(10,7))
    print('fitted probabilities:',*[f'{x:.9f}' for x in fitted])
    print('lambda:',f'{lam:.9f}','reference log(2):',f'{log(2):.9f}')
    for name,p in [('optimum',q),('left endpoint',[F(0),F(4,7),F(3,7)]),
                   ('right endpoint',[F(2,7),F(0),F(5,7)])]:
        divergence=fsum(float(x)*log(float(x/y)) for x,y in zip(p,q) if x)
        print(name,'entropy:',f'{entropy(p):.9f}',
              'entropy gap:',f'{entropy(q)-entropy(p):.9f}',
              'KL:',f'{divergence:.9f}')
