from fractions import Fraction as F
import math


def decay(rate,h,steps,method='explicit',initial=1):
    if any(type(v) not in (int,F) for v in (rate,h,initial)):
        raise ValueError('rational rate, step and initial value required')
    if rate < 0 or h <= 0 or type(steps) is not int or not 0 <= steps <= 128:
        raise ValueError('nonnegative rate, positive step, 0 to 128 steps required')
    if method not in ('explicit','implicit'):
        raise ValueError('unknown method')
    rate,h,y=F(rate),F(h),F(initial)
    factor=1-rate*h if method=='explicit' else 1/(1+rate*h)
    values=[y]
    for _ in range(steps):
        y*=factor;values.append(y)
    return values


if __name__ == '__main__':
    for h in [F(1,4),F(3,4),F(1),F(5,4)]:
        explicit=decay(2,h,4)
        print('h='+str(h),'explicit='+str([str(v) for v in explicit]))
    for n in [4,8,16]:
        a=decay(2,F(1,n),n)[-1]
        b=decay(2,F(1,n),n,'implicit')[-1]
        print('T=1, n='+str(n),'explicit='+format(float(a),'.6f'),
              'implicit='+format(float(b),'.6f'))
    print('exact at T=1:',format(math.exp(-2),'.6f'))
