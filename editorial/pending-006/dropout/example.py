from fractions import Fraction as F
from itertools import product


def scalar(x, bound=32):
    if type(x) not in (int,F) or abs(x)>bound:raise ValueError('bounded rational required')
    return F(x)


def audit(h, w, target, keep):
    if not 1<=len(h)<=8 or len(h)!=len(w):raise ValueError('matching vectors of length 1 through 8 required')
    h,w=[tuple(scalar(x) for x in v) for v in (h,w)]
    y,q=scalar(target),scalar(keep,1)
    if q<=0:raise ValueError('keep probability must be in (0,1]')
    rows=[];mean=second=loss=relu=F(0);gradient=[F(0)]*len(h)
    for mask in product((0,1),repeat=len(h)):
        ones=sum(mask);prob=q**ones*(1-q)**(len(h)-ones)
        masked=tuple(F(m)*x/q for m,x in zip(mask,h))
        prediction=sum((v*x for v,x in zip(w,masked)),F(0))
        residual=prediction-y
        mean+=prob*prediction;second+=prob*prediction**2
        loss+=prob*residual**2/2;relu+=prob*max(F(0),prediction)
        for j,x in enumerate(masked):gradient[j]+=prob*residual*x
        rows.append((mask,prob,prediction))
    return dict(rows=rows,mean=mean,variance=second-mean**2,
                loss=loss,gradient=tuple(gradient),expected_relu=relu)


if __name__=='__main__':
    h,w,y,q=(1,2),(2,-1),1,F(1,2)
    result=audit(h,w,y,q)
    for mask,prob,pred in result['rows']:print('mask:',mask,'probability:',prob,'prediction:',pred)
    for key in ('mean','variance','loss','gradient','expected_relu'):print(key+':',result[key])
    updated=tuple(F(v)-F(1,10)*g for v,g in zip(w,result['gradient']))
    print('updated weights:',tuple(str(v) for v in updated),'expected loss:',audit(h,updated,y,q)['loss'])
