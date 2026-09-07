import numpy as np

LABELED=np.array([[-1.,0,1],[1,0,1]]);LABELS=np.array([0.,1.])
WEAK=np.c_[np.array([[-2.,.1],[-1.2,.2],[1.3,-.1],[2.,.2],[-.3,2],[.3,-2]]),np.ones(6)]
STRONG=WEAK.copy();STRONG[:,1]*=-1


def sigmoid(x):return np.exp(-np.logaddexp(0,-x))


def pseudo_targets(w,threshold):
    if not .5<=threshold<=1:raise ValueError('Use a confidence threshold from 0.5 to 1.')
    probability=sigmoid(WEAK@w);labels=(probability>=.5).astype(float);mask=np.maximum(probability,1-probability)>=threshold;return labels,mask,probability


def objective(w,targets,mask,weight=1.):
    logits=LABELED@w;p=sigmoid(logits);loss=np.mean(np.logaddexp(0,logits)-LABELS*logits);g=LABELED.T@(p-LABELS)/len(LABELED);u=STRONG@w;pu=sigmoid(u);loss+=weight*np.sum(mask*(np.logaddexp(0,u)-targets*u))/len(STRONG);g+=weight*STRONG.T@(mask*(pu-targets))/len(STRONG);return float(loss),g


def initial():return np.array([1.5,1.,.1])


if __name__=='__main__':
    w=initial();truth=(WEAK[:,0]>0).astype(float)
    for threshold in (.5,.8,.9,.95,.99):
        q,mask,p=pseudo_targets(w,threshold);precision=None if not mask.any() else float(np.mean(q[mask]==truth[mask]));loss,g=objective(w,q,mask);print('threshold',threshold,'accepted',int(mask.sum()),'coverage',float(mask.mean()),'diagnostic precision',precision,'objective',round(loss,9))
    q,mask,p=pseudo_targets(w,.8);loss,g=objective(w,q,mask);next_w=w-.05*g;print('fixed-target one-step loss',round(loss,9),round(objective(next_w,q,mask)[0],9))
    x=WEAK[4];p=float(sigmoid(x@w));reinforced=w-.1*(p-1)*x;print('isolated wrong-pseudo-label confidence',round(p,9),round(float(sigmoid(x@reinforced)),9),'true class used only for audit',0)
