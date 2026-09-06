from fractions import Fraction as F


def rational(value):
    if type(value) not in (int,F):
        raise ValueError('integer or Fraction required')
    return F(value)


def soft(value,threshold):
    value,threshold=map(rational,(value,threshold))
    if threshold < 0:
        raise ValueError('threshold must be nonnegative')
    return max(value-threshold,F(0))-max(-value-threshold,F(0))


def objective(x):
    a,b=x
    return a*a+a*b+b*b-2*a-b+(abs(a)+abs(b))/2


def update(x,step=F(1,3)):
    if type(x) not in (list,tuple) or len(x) != 2:
        raise ValueError('two coordinates required')
    a,b=map(rational,x);step=rational(step)
    if not 0 < step <= F(1,3):
        raise ValueError('demonstration uses step in (0,1/3]')
    return (soft(a-step*(2*a+b-2),step/2),
            soft(b-step*(a+2*b-1),step/2))


if __name__ == '__main__':
    x=(F(0),F(0))
    for k in range(7):
        print('step='+str(k),'x='+str([str(v) for v in x]),
              'objective='+str(objective(x)))
        if k < 6:
            new=update(x)
            assert objective(new) <= objective(x)
            x=new
    optimum=(F(3,4),F(0))
    assert update(optimum)==optimum
    assert objective(optimum)==F(-9,16)
    print('exact optimum:',[str(v) for v in optimum], 'objective=-9/16')
