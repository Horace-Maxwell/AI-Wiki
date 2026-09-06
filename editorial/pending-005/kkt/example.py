from fractions import Fraction as F


def rational(value):
    if type(value) not in (int,F):
        raise ValueError('integer or Fraction required')
    return F(value)


def conditions(a,x,lower,upper):
    a,x,lower,upper=map(rational,(a,x,lower,upper))
    return {'primal':0 <= x <= 1,
            'dual':lower >= 0 and upper >= 0,
            'stationarity':x-a-lower+upper == 0,
            'complementary':lower*x == 0 and upper*(x-1) == 0}


def solve_box(a):
    a=rational(a)
    x=min(F(1),max(F(0),a))
    lower,upper=max(-a,F(0)),max(a-1,F(0))
    assert all(conditions(a,x,lower,upper).values())
    return x,lower,upper,(x-a)**2/2


if __name__ == '__main__':
    for a in [F(-2),F(1,3),F(1),F(3)]:
        x,lower,upper,loss=solve_box(a)
        print('a='+str(a),'x='+str(x),'lower='+str(lower),
              'upper='+str(upper),'loss='+str(loss))
