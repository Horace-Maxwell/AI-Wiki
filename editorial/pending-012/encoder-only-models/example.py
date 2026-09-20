"""Fixed positional attention plus a trained two-parameter MLM readout, not BERT."""
import itertools
import json
import numpy as np


def context(tokens, bidirectional=True):
    t=np.asarray(tokens)
    if t.ndim!=2 or t.shape[1]!=3 or not 1<=len(t)<=128 or t.dtype.kind not in 'iu' or not np.isin(t,[0,1,2]).all():
        raise ValueError('1..128 three-token rows; token2 is MASK')
    scores=np.array([-4.,0.,4.])
    if not bidirectional:scores[2]=-np.inf
    a=np.exp(scores-np.max(scores));a/=a.sum()
    values=np.array([-1.,1.,0.])[t]
    return values @ a,a


def loss_gradient(theta,h,target):
    theta=np.asarray(theta,dtype=float);h=np.asarray(h,dtype=float);y=np.asarray(target,dtype=float)
    if theta.shape!=(2,) or h.ndim!=1 or not h.size or y.shape!=h.shape or not all(np.isfinite(a).all() for a in (theta,h,y)) or np.any((y<0)|(y>1)):
        raise ValueError('finite two-parameter head and matching bounded targets required')
    z=theta[0]*h+theta[1];p=np.exp(-np.logaddexp(0.,-z));d=(p-y)/len(y)
    return float(np.mean(np.logaddexp(0.,z)-y*z)),np.array([d @ h,d.sum()]),p


def train(h,y,steps=400):
    if not isinstance(steps,int) or not 1<=steps<=2000:raise ValueError('bounded positive integer steps required')
    theta=np.zeros(2);curve=[]
    for step in range(steps+1):
        loss,grad,p=loss_gradient(theta,h,y)
        if step%50==0 or step==steps:curve.append([step,loss])
        if step<steps:theta-=.5*grad
    return theta,curve


def demo():
    bits=np.array(list(itertools.product([0,1],repeat=2)));tokens=np.column_stack([bits[:,0],np.full(4,2),bits[:,1]])
    target=.1+.8*bits[:,1];records={}
    for name,bidir in [('bidirectional',True),('left_only',False)]:
        h,a=context(tokens,bidir);w,curve=train(h,target);loss,_,p=loss_gradient(w,h,target)
        records[name]=dict(weights=a.tolist(),readout=w.tolist(),loss=loss,probabilities=p.tolist(),curve=curve)
    # Compatible binary conditionals do not become a normalized joint by multiplication.
    joint=np.array([[.45,.05],[.05,.45]])
    cond_x_given_y=joint/joint.sum(axis=0,keepdims=True)
    cond_y_given_x=joint/joint.sum(axis=1,keepdims=True)
    pseudo=cond_x_given_y*cond_y_given_x
    original=context(tokens)[0];changed=tokens.copy();changed[:,2]=1-changed[:,2]
    return dict(models=records,masked_inputs=tokens.tolist(),soft_targets=target.tolist(),
                conditional_entropy=float(-.9*np.log(.9)-.1*np.log(.1)),
                right_context_change=float(np.max(np.abs(original-context(changed)[0]))),
                joint_mass=float(joint.sum()),product_of_conditionals_mass=float(pseudo.sum()),
                scope='Four artificial contexts; target probabilities specified, no held-out language data. Only readout slope and intercept are trained.')


if __name__=='__main__':print(json.dumps(demo(),indent=2))
