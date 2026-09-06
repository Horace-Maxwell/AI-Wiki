from fractions import Fraction as F


def interpolate_square(x, intervals):
    if type(intervals) is not int or not 1<=intervals<=256:
        raise ValueError('one to 256 intervals required')
    if type(x) not in (int,F) or not 0<=x<=1:
        raise ValueError('rational x in [0,1] required')
    x=F(x);m=intervals
    return x/m+sum((F(2,m)*max(F(0),x-F(k,m)) for k in range(1,m)),F(0))


def audit(intervals):
    interpolate_square(0,intervals)
    m=intervals
    grid=[F(i,2*m) for i in range(2*m+1)]
    error=max(abs(interpolate_square(x,m)-x*x) for x in grid)
    return error,F(1,4*m*m)


if __name__=='__main__':
    for m in (1,2,4,8):
        measured,bound=audit(m)
        print('intervals:',m,'grid maximum:',measured,'proved uniform maximum:',bound)
    x=F(3,8)
    print('m=4 at x=3/8: prediction',interpolate_square(x,4),'truth',x*x,
          'error',interpolate_square(x,4)-x*x)
