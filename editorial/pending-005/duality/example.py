from fractions import Fraction as F


def rational(value):
    if type(value) not in (int,F):
        raise ValueError('integer or Fraction required')
    return F(value)


def certificate(a,b,x,multiplier):
    a,b,x,multiplier=map(rational,(a,b,x,multiplier))
    if x < b:
        raise ValueError('x must be primal feasible')
    if multiplier < 0:
        raise ValueError('inequality multiplier must be nonnegative')
    upper=(x-a)**2/2
    lower=multiplier*(b-a)-multiplier**2/2
    gap=upper-lower
    identity=(x-a-multiplier)**2/2+multiplier*(x-b)
    assert gap==identity and gap >= 0
    return lower,upper,gap


def optimum(a,b):
    a,b=map(rational,(a,b))
    return max(a,b),max(b-a,F(0))


if __name__ == '__main__':
    for x,multiplier in [(3,1),(3,2),(4,2)]:
        lower,upper,gap=certificate(1,3,x,multiplier)
        print('x='+str(x),'lambda='+str(multiplier),'lower='+str(lower),
              'upper='+str(upper),'gap='+str(gap))
    x,multiplier=optimum(3,1)
    assert certificate(3,1,x,multiplier)==(F(0),F(0),F(0))
    print('inactive constraint: x='+str(x),'lambda='+str(multiplier),'gap=0')
