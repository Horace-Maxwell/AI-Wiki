from fractions import Fraction as F
from math import comb


def tails(n,p):
    if type(n) is not int or not 1 <= n <= 200:
        raise ValueError('integer trial count in [1,200] required')
    if type(p) not in (int,F) or not 0 <= p <= 1:
        raise ValueError('rational probability in [0,1] required')
    p=F(p)
    mass=[F(comb(n,k))*p**k*(1-p)**(n-k) for k in range(n+1)]
    assert sum(mass)==1
    tail=[F(0)]*(n+2)
    for k in range(n,-1,-1):tail[k]=tail[k+1]+mass[k]
    return tail


def design(n,p0,p1,alpha=F(1,20)):
    null=tails(n,p0);alternative=tails(n,p1)
    if type(alpha) not in (int,F) or not 0 < alpha < 1:
        raise ValueError('rational alpha in (0,1) required')
    critical=next(k for k in range(n+2) if null[k]<=alpha)
    return critical,null[critical],alternative[critical],1-alternative[critical]


if __name__ == '__main__':
    for n in [10,16,18,20,40]:
        critical,size,power,beta=design(n,F(1,2),F(4,5))
        print('n='+str(n),'reject at K>='+str(critical),
              'actual size='+format(float(size),'.6f'),'power='+format(float(power),'.6f'))
    first=next(n for n in range(1,81) if design(n,F(1,2),F(4,5))[2]>=F(4,5))
    print('first n in 1..80 reaching power 0.8:',first)
