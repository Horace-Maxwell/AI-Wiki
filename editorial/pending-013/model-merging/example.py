"""Parameter alignment and signed task-vector merging in original finite models."""
import json,math
import numpy as np


def relu_model(x,hidden,output):
    x=np.asarray(x,dtype=float);hidden=np.asarray(hidden,dtype=float);output=np.asarray(output,dtype=float)
    if x.ndim!=1 or hidden.shape!=(2,) or output.shape!=(2,) or not all(np.isfinite(v).all() for v in [x,hidden,output]):raise ValueError('finite scalar inputs and two hidden units required')
    return np.maximum(x[:,None]*hidden[None,:],0)@output


def trim(vectors,keep):
    d=np.asarray(vectors,dtype=float)
    if d.ndim!=2 or not d.size or d.shape[0]>20 or d.shape[1]>100 or not np.isfinite(d).all():raise ValueError('bounded nonempty task-vector matrix required')
    if isinstance(keep,bool) or not math.isfinite(keep) or not 0<=keep<=1:raise ValueError('keep fraction in[0,1] required')
    out=np.zeros_like(d);count=math.ceil(keep*d.shape[1])
    if count:
        for i,row in enumerate(d):
            chosen=np.argsort(-np.abs(row),kind='stable')[:count];out[i,chosen]=row[chosen]
    return out


def ties(vectors,keep=.5,scale=1.0):
    if isinstance(scale,bool) or not math.isfinite(scale) or not 0<=scale<=2:raise ValueError('scale in[0,2] required')
    d=trim(vectors,keep);sign=np.sign(d.sum(axis=0));aligned=(np.sign(d)==sign[None,:])&(d!=0)
    counts=aligned.sum(axis=0);summed=np.where(aligned,d,0).sum(axis=0)
    mean=np.divide(summed,counts,out=np.zeros_like(summed),where=counts>0)
    return dict(trimmed=d.tolist(),elected_sign=sign.tolist(),matching_counts=counts.tolist(),delta=(scale*mean).tolist())


def average_task_loss(weight,targets):
    w=np.asarray(weight,dtype=float);t=np.asarray(targets,dtype=float)
    if t.ndim!=2 or not t.size or w.shape!=(t.shape[1],) or not np.isfinite(w).all() or not np.isfinite(t).all():raise ValueError('finite vector and aligned target matrix required')
    return float(np.mean((t-w)**2))


def demo():
    x=np.linspace(-2,2,9);ha=np.array([1.,-1.]);hb=ha[::-1];out=np.ones(2)
    ya=relu_model(x,ha,out);yb=relu_model(x,hb,out)
    naive=relu_model(x,(ha+hb)/2,out);aligned=relu_model(x,(ha+hb[::-1])/2,out)
    vectors=np.array([[.8,.1,-.5,0,.7,-.2],[.7,-.6,-.4,.2,-.6,.1],[-.1,-.5,-.2,.1,.5,-.9]])
    mean=vectors.mean(axis=0);merged=ties(vectors);delta=np.array(merged['delta'])
    return dict(x=x.tolist(),model_a=ya.tolist(),model_b=yb.tolist(),output_ensemble=((ya+yb)/2).tolist(),naive_parameter_mean=naive.tolist(),aligned_parameter_mean=aligned.tolist(),naive_mse=float(np.mean((naive-ya)**2)),aligned_mse=float(np.mean((aligned-ya)**2)),task_vectors=vectors.tolist(),uniform_delta=mean.tolist(),ties=merged,quadratic_losses=dict(uniform=average_task_loss(mean,vectors),ties=average_task_loss(delta,vectors)),scale_curve=[dict(scale=float(s),loss=average_task_loss(ties(vectors,scale=s)['delta'],vectors)) for s in np.linspace(0,2,9)],scope='Two-unit ReLU identity and three authored vector targets; not pretrained LLM checkpoints or benchmark results.')

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
