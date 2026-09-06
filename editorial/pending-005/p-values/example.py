from fractions import Fraction as F
from math import comb


def fair_masses(n):
    if type(n) is not int or not 1 <= n <= 100:
        raise ValueError('integer trial count in [1,100] required')
    return [F(comb(n,k),2**n) for k in range(n+1)]


def pvalues(n,k):
    masses=fair_masses(n)
    if type(k) is not int or not 0 <= k <= n:
        raise ValueError('integer success count in [0,n] required')
    right=sum(masses[k:],F(0))
    two=sum((p for j,p in enumerate(masses) if abs(2*j-n)>=abs(2*k-n)),F(0))
    return right,two,masses[k]


def null_size(n,alpha):
    masses=fair_masses(n)
    if type(alpha) not in (int,F) or not 0 <= alpha <= 1:
        raise ValueError('rational alpha in [0,1] required')
    return sum((mass for k,mass in enumerate(masses)
                if pvalues(n,k)[0]<=alpha),F(0))


if __name__ == '__main__':
    right,two,point=pvalues(10,9)
    print('right-tail p:',right)
    print('distance-based two-sided p:',two)
    print('probability of exactly nine:',point)
    print('actual right-tail size at alpha=0.05:',null_size(10,F(1,20)))
    print('right-tail p for eight successes:',pvalues(10,8)[0])
