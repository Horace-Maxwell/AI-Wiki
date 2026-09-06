from fractions import Fraction as F


def rational(x, bound=32):
    if type(x) not in (int, F) or abs(x)>bound:
        raise ValueError('bounded integer or Fraction required')
    return F(x)


def step(theta, gradient, lr, decay, scales, mode):
    if not 1<=len(theta)<=8 or len(theta)!=len(gradient) or len(theta)!=len(scales):
        raise ValueError('matching vectors of length 1 through 8 required')
    t,g,p=[tuple(rational(x) for x in v) for v in (theta,gradient,scales)]
    eta,lam=rational(lr,1),rational(decay,1)
    if eta<0 or lam<0 or any(x<=0 for x in p):raise ValueError('invalid rate, decay or scales')
    if mode=='coupled':return tuple(x-eta*s*(v+lam*x) for x,v,s in zip(t,g,p))
    if mode=='decoupled':return tuple((1-eta*lam)*x-eta*s*v for x,v,s in zip(t,g,p))
    raise ValueError('mode must be coupled or decoupled')


if __name__=='__main__':
    for scales in [(1,1),(1,4)]:
        for mode in ('coupled','decoupled'):
            result=step((2,-1),(0,0),F(1,10),F(1,5),scales,mode)
            print('scales:',scales,mode,tuple(str(x) for x in result))
    for count in (10,20):
        theta=(F(1),)
        for _ in range(count):theta=step(theta,(0,),F(1,10),F(1,5),(1,),'decoupled')
        print('zero-gradient steps:',count,'retained:',f'{float(theta[0]):.9f}')
