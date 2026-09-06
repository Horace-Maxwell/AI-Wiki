from math import exp, log1p, tanh, isfinite


def responses(z):
    if type(z) not in (int,float) or not isfinite(z) or abs(z)>1000:
        raise ValueError('finite real score in [-1000,1000] required')
    e=exp(-abs(z));p=1/(1+e) if z>=0 else e/(1+e)
    e2=exp(-2*abs(z))
    return p,e/(1+e)**2,tanh(z),4*e2/(1+e2)**2


def binary_losses(z, target):
    p,dp,_,_=responses(z)
    if type(target) is not int or target not in (0,1):
        raise ValueError('binary integer target required')
    residual=p if target==0 else -responses(-z)[0]
    bce=max(z,0)-target*z+log1p(exp(-abs(z)))
    return (residual*residual/2,residual*dp),(bce,residual)


if __name__=='__main__':
    for z in (0,20,40,-40,1000,-1000):
        p,dp,t,dt=responses(z)
        print('z:',z,'sigmoid/slope/tanh/slope:',*[f'{v:.9g}' for v in (p,dp,t,dt)])
    for z in (-40,40):
        squared,bce=binary_losses(z,1)
        print('target1, z:',z,'half-MSE loss/gradient:',*[f'{v:.9g}' for v in squared],
              'BCE loss/gradient:',*[f'{v:.9g}' for v in bce])
