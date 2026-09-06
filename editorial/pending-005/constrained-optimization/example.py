from fractions import Fraction as F


def vector(values):
    if type(values) not in (list,tuple) or not 1 <= len(values) <= 64:
        raise ValueError('1 to 64 coordinates required')
    if any(type(v) not in (int,F) for v in values):
        raise ValueError('integer or Fraction coordinates required')
    return [F(v) for v in values]


def project_simplex(values):
    v=vector(values);ordered=sorted(v,reverse=True)
    prefix=F(0);threshold=None
    for j,u in enumerate(ordered,1):
        prefix+=u
        candidate=(prefix-1)/j
        if u > candidate:
            threshold=candidate
    assert threshold is not None
    x=[max(u-threshold,F(0)) for u in v]
    assert sum(x)==1
    return x,threshold


def loss(x,a):
    return sum((u-v)**2 for u,v in zip(x,a))/2


def projected_step(x,a,step=F(1,2)):
    x,a=vector(x),vector(a)
    if len(x)!=len(a) or min(x)<0 or sum(x)!=1:
        raise ValueError('matching dimensions and feasible starting weights required')
    if type(step) not in (int,F) or not 0 < step <= 1:
        raise ValueError('this quadratic uses a rational step in (0,1]')
    return project_simplex([u-step*(u-v) for u,v in zip(x,a)])[0]


if __name__ == '__main__':
    a=[F(4,5),F(3,10),F(-1,5)]
    optimum,threshold=project_simplex(a)
    print('projection:',[str(v) for v in optimum],'threshold='+str(threshold))
    clipped=[max(v,F(0)) for v in a]
    normalized=[v/sum(clipped) for v in clipped]
    print('normalization excess loss:',loss(normalized,a)-loss(optimum,a))
    x=[F(1,3)]*3
    for k in range(5):
        print('iteration='+str(k),'weights='+str([str(v) for v in x]),'sum='+str(sum(x)))
        if k < 4:
            new=projected_step(x,a)
            assert loss(new,a)<=loss(x,a)
            x=new
    assert projected_step(optimum,a)==optimum
    print('optimal objective:',loss(optimum,a))
