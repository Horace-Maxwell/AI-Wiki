import numpy as np


def squash(s):
    s=np.asarray(s,dtype=float);norm=np.linalg.norm(s,axis=-1,keepdims=True)
    scale=np.divide(norm,1+norm**2,out=np.zeros_like(norm),where=norm>0)
    return scale*s


def route(votes,rounds=3):
    u=np.asarray(votes,dtype=float)
    if u.ndim != 3 or not all(1 <= n <= 8 for n in u.shape) or not np.isfinite(u).all() or np.max(np.abs(u))>10 or type(rounds) is not int or not 1 <= rounds <= 8:
        raise ValueError('Use bounded lower-by-upper-by-dimension votes and 1..8 rounds.')
    logits=np.zeros(u.shape[:2]);trace=[]
    for step in range(rounds):
        probability=np.exp(logits-logits.max(axis=1,keepdims=True));probability/=probability.sum(axis=1,keepdims=True)
        output=squash(np.sum(probability[:,:,None]*u,axis=0));trace.append(probability.copy())
        if step+1<rounds:logits+=np.sum(u*output[None,:,:],axis=2)
    return output,probability,trace


def margin_loss(output,label):
    length=np.linalg.norm(output,axis=1);positive=np.arange(len(length))==label
    return float(np.sum(positive*np.maximum(.9-length,0)**2+.5*(~positive)*np.maximum(length-.1,0)**2))


def example():return np.array([[[1.,0],[0,.2]],[[.8,.1],[0,-.2]],[[.9,-.1],[.1,0]]])


if __name__ == '__main__':
    for rounds in (1,3):
        v,c,_=route(example(),rounds);print('rounds',rounds,'couplings',c.round(9).tolist(),'lengths',np.linalg.norm(v,axis=1).round(9).tolist(),'label-0 margin loss',round(margin_loss(v,0),9))
    print('squash zero / (3,4)',squash(np.array([[0.,0],[3,4]])).round(9).tolist())
