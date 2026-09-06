from math import exp, erfc, sqrt, pi, tanh, isfinite


def smooth_unit(x, kind):
    if type(x) not in (int,float) or not isfinite(x) or abs(x)>100:
        raise ValueError('finite input in [-100,100] required')
    if kind=='gelu':
        cdf=erfc(-x/sqrt(2))/2;density=exp(-x*x/2)/sqrt(2*pi)
        return x*cdf,cdf+x*density
    if kind=='silu':
        e=exp(-abs(x));p=1/(1+e) if x>=0 else e/(1+e)
        return x*p,p+x*e/(1+e)**2
    if kind=='gelu_tanh':
        c=sqrt(2/pi);u=c*(x+0.044715*x**3);t=tanh(u)
        e=exp(-2*abs(u));dt=4*e/(1+e)**2
        return x*(1+t)/2,(1+t)/2+x*dt*c*(1+3*0.044715*x*x)/2
    raise ValueError('unknown activation')


def stationary(kind):
    if kind not in ('gelu','silu'):raise ValueError('exact-definition activation required')
    lo,hi=(-1.0,0.0) if kind=='gelu' else (-2.0,-1.0)
    for _ in range(60):
        mid=(lo+hi)/2
        if smooth_unit(mid,kind)[1]<0:lo=mid
        else:hi=mid
    x=(lo+hi)/2
    return x,smooth_unit(x,kind)[0]


if __name__=='__main__':
    for kind in ('gelu','silu'):
        x,value=stationary(kind)
        print(kind,'bracketed stationary x/value:',f'{x:.9f}',f'{value:.9f}')
    grid=[i/100 for i in range(-500,501)]
    error=max(abs(smooth_unit(x,'gelu')[0]-smooth_unit(x,'gelu_tanh')[0]) for x in grid)
    print('tanh approximation maximum value error on 1001-point [-5,5] grid:',f'{error:.9f}')
    x=-1;p=erfc(-x/sqrt(2))/2
    print('random gate: E[(xM)^2], (E[xM])^2, variance:',*[f'{v:.9f}' for v in (x*x*p,(x*p)**2,x*x*p*(1-p))])
