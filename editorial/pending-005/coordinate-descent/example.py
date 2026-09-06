from fractions import Fraction as F


def rational(value):
    if type(value) not in (int,F):
        raise ValueError('integer or Fraction required')
    return F(value)


def objective(x,y):
    x,y=map(rational,(x,y))
    return x*x+x*y+y*y-x


def cyclic(sweeps,start=(0,0)):
    if type(sweeps) is not int or not 0 <= sweeps <= 50:
        raise ValueError('integer sweep count in [0,50] required')
    if type(start) not in (list,tuple) or len(start) != 2:
        raise ValueError('two starting coordinates required')
    x,y=map(rational,start)
    rows=[(x,y,objective(x,y))]
    for _ in range(sweeps):
        x=(1-y)/2
        y=-x/2
        rows.append((x,y,objective(x,y)))
    return rows


if __name__ == '__main__':
    for k,(x,y,value) in enumerate(cyclic(3)):
        assert value+F(1,3) == F(1,3*16**k)
        print('sweep='+str(k),'x='+str(x),'y='+str(y),
              'objective='+str(value),'gap='+str(value+F(1,3)))
    t=F(1,4)
    nonsmooth=lambda x,y:max(x,y)+(x*x+y*y)/2
    assert nonsmooth(-t,0)>0 and nonsmooth(0,-t)>0 and nonsmooth(-t,-t)<0
    print('nonsmooth diagonal improvement:',nonsmooth(-t,-t))
