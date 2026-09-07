import numpy as np


def evaluate(parameters,x,y,broken=False):
    p=np.asarray(parameters,dtype=np.float64);x=np.asarray(x,dtype=np.float64);y=np.asarray(y,dtype=np.float64)
    if p.shape!=(4,) or x.ndim!=1 or y.shape!=x.shape or not 1<=x.size<=16:raise ValueError('four parameters and matched nonempty 1D data required')
    if not all(np.isfinite(v).all() and np.all(np.abs(v)<=100) for v in (p,x,y)):raise ValueError('finite bounded values required')
    a,b,c,d=p;h=np.tanh(a*x+b);r=c*h+d-y
    loss=float(np.mean(r*r)/2)
    chain=np.ones_like(h) if broken else 1-h*h
    grad=np.array([np.mean(r*c*chain*x),np.mean(r*c*chain),np.mean(r*h),np.mean(r)])
    return loss,grad


def numerical(parameters,x,y,step=1e-5):
    if not np.isfinite(step) or not 0<step<.1:raise ValueError('positive finite small step required')
    p=np.array(parameters,dtype=np.float64,copy=True);g=np.zeros(4)
    for j in range(4):
        delta=np.zeros(4);delta[j]=step
        g[j]=(evaluate(p+delta,x,y)[0]-evaluate(p-delta,x,y)[0])/(2*step)
    return g


def fit(parameters,x,y,steps=1000,rate=.1,frozen=False):
    if type(steps) is not int or not 0<=steps<=2000:raise ValueError('bounded integer steps required')
    if not np.isfinite(rate) or not 0<=rate<=1:raise ValueError('rate must be in [0,1]')
    p=np.array(parameters,dtype=np.float64,copy=True);history=[evaluate(p,x,y)[0]]
    for _ in range(steps):
        loss,g=evaluate(p,x,y)
        if not frozen:p=p-rate*g
        history.append(evaluate(p,x,y)[0])
    return p,np.array(history)


if __name__=='__main__':
    x=np.array([-1.,0.,1.]);y=.8*np.tanh(1.2*x-.2)+.1;p=np.array([.5,.1,.5,0.])
    good=evaluate(p,x,y)[1];bad=evaluate(p,x,y,broken=True)[1];reference=numerical(p,x,y)
    trained,losses=fit(p,x,y);_,stuck=fit(p,x,y,frozen=True)
    after=p-.1*good
    print('analytic gradient:',np.round(good,9).tolist())
    print('correct max absolute discrepancy:',format(float(np.max(np.abs(good-reference))),'.3g'))
    print('missing-tanh-derivative discrepancy:',round(float(np.max(np.abs(bad-reference))),9))
    print('update residual:',round(float(np.max(np.abs((after-p)+.1*good))),12))
    print('loss initial / fitted / frozen:',[round(float(v),9) for v in (losses[0],losses[-1],stuck[-1])])
    print('fitted predictions:',np.round(trained[2]*np.tanh(trained[0]*x+trained[1])+trained[3],9).tolist())
