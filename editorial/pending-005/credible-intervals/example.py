from fractions import Fraction as F


def cdf42(x):
    if type(x) not in (int,F) or not 0 <= x <= 1:
        raise ValueError('rational x in [0,1] required')
    x=F(x)
    return 5*x**4-4*x**5


def quantile_bracket(probability,steps=60):
    if type(probability) not in (int,F) or not 0 <= probability <= 1:
        raise ValueError('rational probability in [0,1] required')
    if type(steps) is not int or not 1 <= steps <= 80:
        raise ValueError('integer bisection count in [1,80] required')
    p=F(probability)
    if p in (0,1):return p,p
    lo,hi=F(0),F(1)
    for _ in range(steps):
        middle=(lo+hi)/2
        if cdf42(middle)<p:lo=middle
        else:hi=middle
    return lo,hi


if __name__ == '__main__':
    lower=quantile_bracket(F(1,20));upper=quantile_bracket(F(19,20))
    left,right=lower[0],upper[1]
    mass=cdf42(right)-cdf42(left)
    assert mass>=F(9,10)
    print('posterior: Beta(4,2)')
    print('90% equal-tail endpoints, approximately:',round(float(left),6),round(float(right),6))
    print('unrounded bracket mass at least 0.9:',mass>=F(9,10))
    print('P(theta > 1/2 | data):',1-cdf42(F(1,2)))
    print('posterior mean:',F(2,3))
