"""Authored bit tasks; lexical features are explicit, not a pretrained LM."""
import itertools,json
import numpy as np

BITS=list(itertools.product([0.,1.],repeat=2))
def features(text,bits,conditioned=True):
    x=np.asarray(bits,float)
    if x.shape!=(2,) or not np.isfinite(x).all():raise ValueError('Two finite input features required')
    words=text.lower().split()
    task=np.array([1.,float('first' in words),float('second' in words)]) if conditioned else np.ones(1)
    return np.kron(task,np.r_[1.,x])
def dataset(templates=('report first bit','report second bit'),conditioned=True):
    if len(templates)!=2:raise ValueError('Two ordered task templates required')
    rows=[(features(t,x,conditioned),x[k]) for k,t in enumerate(templates) for x in BITS]
    return np.array([x for x,y in rows]),np.array([y for x,y in rows])
def objective(w,x,y):
    z=x@w;p=np.exp(-np.logaddexp(0,-z))
    return float(np.mean(np.logaddexp(0,z)-y*z)),x.T@(p-y)/len(y)
def fit(conditioned=True,steps=1200):
    if not isinstance(steps,int) or isinstance(steps,bool) or not 0<=steps<=10000:raise ValueError('Bounded integer steps required')
    x,y=dataset(conditioned=conditioned);w=np.zeros(x.shape[1]);history=[]
    for i in range(steps+1):
        loss,g=objective(w,x,y)
        if i%200==0 or i==steps:history.append(dict(step=i,loss=loss))
        if i<steps:w-=.5*g
    return w,history
def accuracy(w,x,y):return float(np.mean((x@w>=0)==y))
def demo():
    w,history=fit();plain,_=fit(False)
    x,y=dataset();new_x,new_y=dataset(('please return first bit','please return second bit'))
    unknown=np.array([features('report xor',x) for x in BITS]);xor=np.array([int(a!=b) for a,b in BITS])
    synonym,sy=dataset(('report left bit','report right bit'))
    a,b=dataset(conditioned=False)
    return dict(train_accuracy=accuracy(w,x,y),new_template_accuracy=accuracy(w,new_x,new_y),unseen_task_accuracy=accuracy(w,unknown,xor),unknown_word_accuracy=accuracy(w,synonym,sy),no_instruction_accuracy=accuracy(plain,a,b),weights=w.tolist(),trace=history,training_rows=len(y),scope='All bit inputs enumerated; new templates retain known keywords, not unseen-task or natural-language mastery')
if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))
