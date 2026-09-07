import math
import numpy as np


def loss_gradient(scores,temperature=1.,positive=0):
    scores=np.asarray(scores,dtype=float)
    if scores.ndim!=1 or not 1<=len(scores)<=64 or not np.isfinite(scores).all() or not np.isfinite(temperature) or temperature<=0 or type(positive) is not int or not 0<=positive<len(scores):raise ValueError('Use finite candidate scores, positive temperature and one valid positive index.')
    logits=scores/temperature;shift=logits.max();logz=shift+np.log(np.exp(logits-shift).sum());p=np.exp(logits-logz);gradient=p.copy();gradient[positive]-=1
    return float(logz-logits[positive]),gradient/temperature,p


def exact_binary_bound(candidates):
    if type(candidates) is not int or not 1<=candidates<=64:raise ValueError('Use 1..64 candidates.')
    loss=sum(math.comb(candidates-1,k)*math.log(k+1) for k in range(candidates))/(2**(candidates-1))
    return loss,math.log(candidates)-loss


if __name__=='__main__':
    loss,g,p=loss_gradient([2.,0.,-1.],.5);print('loss',round(loss,9),'probabilities',p.round(9).tolist(),'score gradient',g.round(9).tolist())
    print('equal four scores loss',round(loss_gradient(np.zeros(4))[0],9),'singleton loss',loss_gradient([3.])[0])
    for k in (1,2,4,16,64):
        loss,bound=exact_binary_bound(k);print('candidates',k,'Bayes expected loss',round(loss,9),'MI lower bound',round(bound,9),'true MI',round(math.log(2),9))
