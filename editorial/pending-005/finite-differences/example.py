from fractions import Fraction as F
import math


def difference(f,x,h,method='central'):
    if type(x) not in (int,F) or type(h) not in (int,F) or h <= 0:
        raise ValueError('rational x and positive rational h required')
    if method not in ('forward','central'):
        raise ValueError('unknown difference method')
    x,h=F(x),F(h)
    points=(x+h,x) if method=='forward' else (x+h,x-h)
    values=[f(v) for v in points]
    if any(type(v) not in (int,F) for v in values):
        raise ValueError('function must return rational values')
    return (F(values[0])-F(values[1]))/(h if method=='forward' else 2*h)


if __name__ == '__main__':
    for h in [F(1,2),F(1,4),F(1,8)]:
        forward=difference(lambda x:x**3,2,h,'forward')
        central=difference(lambda x:x**3,2,h)
        assert forward==12+6*h+h*h and central==12+h*h
        print('h='+str(h),'forward error='+str(forward-12),
              'central error='+str(central-12))
    h=1e-16
    estimate=(math.exp(1.0+h)-math.exp(1.0))/h
    print('floating-point input collapsed:',1.0+h==1.0)
    print('floating-point forward estimate:',estimate)
    print('true derivative is exp(1), approximately:',round(math.exp(1),6))
