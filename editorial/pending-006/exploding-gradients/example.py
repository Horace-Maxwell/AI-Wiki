from fractions import Fraction as F


def recurrent_objective(weight, depth):
    if type(weight) not in (int,F) or abs(weight)>64:
        raise ValueError('rational weight bounded by 64 required')
    if type(depth) is not int or not 1<=depth<=32:
        raise ValueError('depth from 1 to 32 required')
    w=F(weight);state=F(1);sensitivity=F(0)
    for _ in range(depth):
        state,sensitivity=w*state,state+w*sensitivity
    return state,state*state/2,state*sensitivity


def transient_gradient(depth, coupling=16):
    if type(depth) is not int or not 0<=depth<=32 or type(coupling) not in (int,F) or not 0<=coupling<=32:
        raise ValueError('bounded depth and rational coupling required')
    p,q=F(1),F(0)
    for _ in range(depth):p,q=p/2,F(coupling)*p+q/2
    return p,q


if __name__=='__main__':
    for depth in (2,4,8):
        state,loss,gradient=recurrent_objective(F(3,2),depth)
        print('depth:',depth,'state/loss/weight gradient:',*[f'{float(v):.9f}' for v in (state,loss,gradient)])
    w=F(3,2);_,loss,g=recurrent_objective(w,8)
    for name,gradient in [('raw',g),('capped at1',min(F(1),max(F(-1),g)))]:
        updated=w-F(1,100)*gradient
        new_loss=recurrent_objective(updated,8)[1]
        print(name,'updated weight:',f'{float(updated):.9f}','new loss:',f'{float(new_loss):.9g}')
    for depth in (1,2,8,32):
        print('stable-eigenvalue matrix depth:',depth,'transported gradient:',[str(v) for v in transient_gradient(depth)])
