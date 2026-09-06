from fractions import Fraction as F


def scalar(x):
    if type(x) not in (int,F) or abs(x)>32:raise ValueError('bounded rational required')
    return F(x)


def chain_loss(u,v,x=1,target=1):
    u,v,x,target=[scalar(a) for a in (u,v,x,target)]
    prediction=v*(u*x);error=prediction-target
    return dict(prediction=prediction,loss=error**2/2,du=error*v*x,dv=error*u*x)


def tied_step(w,rate):
    w,rate=scalar(w),scalar(rate)
    if not 0<=rate<=1:raise ValueError('rate must be in [0,1]')
    before=chain_loss(w,w);gradient=before['du']+before['dv']
    updated=w-rate*gradient
    return updated,gradient,before


def conflict_loss(u,v):
    u,v=scalar(u),scalar(v)
    return ((u-1)**2+(v+1)**2)/2


if __name__=='__main__':
    w,gradient,before=tied_step(2,F(1,20))
    print('initial prediction/loss:',before['prediction'],before['loss'])
    print('use gradients:',before['du'],before['dv'],'shared gradient:',gradient)
    print('tied parameter:',w,'new loss:',chain_loss(w,w)['loss'])
    u=F(2)-F(1,20)*before['du'];v=F(2)-F(1,20)*before['dv']
    print('independent equal copies:',u,v,'new loss:',chain_loss(u,v)['loss'])
    print('conflicting targets: tied optimum loss:',conflict_loss(0,0),'untied optimum loss:',conflict_loss(1,-1))
