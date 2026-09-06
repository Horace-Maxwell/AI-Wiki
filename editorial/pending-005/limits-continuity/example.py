from fractions import Fraction as F


def rational(x):
    if type(x) not in (int,F):
        raise ValueError('integer or Fraction required')
    return F(x)


def punctured_quotient(x):
    x=rational(x)
    if x == 1:
        raise ValueError('original quotient is undefined at 1')
    return (x*x-1)/(x-1)


def continuous_extension(x):
    x=rational(x)
    return F(2) if x == 1 else punctured_quotient(x)


def square_delta(epsilon):
    epsilon=rational(epsilon)
    if epsilon <= 0:
        raise ValueError('epsilon must be positive')
    return min(F(1),epsilon/3)


if __name__ == '__main__':
    for h in (F(1,10),F(1,100),F(1,1000)):
        left,right=punctured_quotient(1-h),punctured_quotient(1+h)
        assert (left,right) == (2-h,2+h)
        print('h='+str(h), 'left='+str(left), 'right='+str(right))
    print('extension at 1:',continuous_extension(1))
    eps=F(1,100);delta=square_delta(eps)
    distances=[-delta/2,delta/2]
    errors=[abs((1+d)**2-1) for d in distances]
    assert all(error < eps for error in errors)
    print('epsilon='+str(eps),'delta='+str(delta),'sample errors='+str([str(v) for v in errors]))
