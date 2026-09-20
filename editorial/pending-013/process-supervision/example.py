"""Original process/outcome supervision example with explicit arithmetic-error features; not learned reasoning."""
import json
import numpy as np


def sigmoid(x):return np.exp(-np.logaddexp(0,-np.asarray(x,dtype=float)))


def loss_grad(w,x,y,regularization=.02):
    if (x.ndim!=2 or w.shape!=(x.shape[1],) or y.shape!=(len(x),) or not len(x)
        or not np.isfinite(x).all() or not np.isfinite(w).all() or not np.isfinite(y).all()
        or np.any((y<0)|(y>1)) or not np.isfinite(regularization) or regularization<0):raise ValueError("Invalid logistic inputs")
    z=x@w;loss=np.mean(np.logaddexp(0,z)-y*z)+regularization*float(w@w)/2
    return float(loss),x.T@(sigmoid(z)-y)/len(x)+regularization*w


def fit(x,y):
    w=np.zeros(x.shape[1])
    for _ in range(2000):w-=.3*loss_grad(w,x,y)[1]
    return w


def inspect(a,b,c,intermediate,answer):
    residuals=[abs(intermediate-(a+b)),abs(answer-intermediate*c)]
    labels=[int(e==0) for e in residuals]
    # Label first error itself, then censor later steps.
    mask=[1,labels[0]]
    outcome_error=abs(answer-(a+b)*c)
    return dict(residuals=residuals,labels=labels,mask=mask,
        outcome_error=outcome_error,outcome_label=int(outcome_error==0))


def dataset():
    process_x=[];process_y=[];outcome_x=[];outcome_y=[];records=[]
    for a in range(1,4):
        for b in range(1,4):
            for c in [2,3]:
                s=a+b;t=s*c
                for mid,end in [(s,t),(s+1,(s+1)*c),(s+1,t),(s,t+1)]:
                    r=inspect(a,b,c,mid,end);records.append(r)
                    for error,label,keep in zip(r['residuals'],r['labels'],r['mask']):
                        if keep:process_x.append([1,error]);process_y.append(label)
                    outcome_x.append([1,r['outcome_error']]);outcome_y.append(r['outcome_label'])
    return tuple(np.asarray(x,dtype=float) for x in [process_x,process_y,outcome_x,outcome_y])+(records,)


def demo():
    px,py,ox,oy,records=dataset();pw=fit(px,py);ow=fit(ox,oy)
    cases=[]
    for name,mid,end in [('valid',5,10),('wrong_then_lucky',6,10),('valid_then_wrong',5,11)]:
        r=inspect(2,3,2,mid,end);step=sigmoid(np.column_stack([np.ones(2),r['residuals']])@pw)
        cases.append(dict(name=name,**r,step_probabilities=step.tolist(),process_product=float(np.prod(step)),outcome_probability=float(sigmoid(np.array([1,r['outcome_error']])@ow))))
    return dict(process_weights=pw.tolist(),outcome_weights=ow.tolist(),solution_count=len(records),
        retained_steps=len(py),total_steps=2*len(records),process_loss=loss_grad(pw,px,py)[0],
        outcome_loss=loss_grad(ow,ox,oy)[0],cases=cases,
        length_product=[.9**k for k in [1,2,5,10]],
        note='Arithmetic residual is an oracle input feature; training calibrates that feature and does not learn arithmetic or natural-language validity.')


if __name__=='__main__':print(json.dumps(demo(),indent=2))
