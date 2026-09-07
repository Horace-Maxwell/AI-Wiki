import numpy as np


def data(seed=1,count=4):
    centers=np.array([[1.5,0],[-.75,1.3],[-.75,-1.3]]);rng=np.random.default_rng(seed);x=np.repeat(centers,count,axis=0)+rng.normal(0,.3,(3*count,2));return np.c_[x,np.ones(len(x))],np.repeat(np.arange(3),count)


def log_softmax(logits):
    z=logits-logits.max(axis=1,keepdims=True);return z-np.log(np.exp(z).sum(axis=1,keepdims=True))


def objective(w,x,y,teacher_probabilities=None,mix=.7,temperature=2.):
    logp=log_softmax(x@w);p=np.exp(logp);target=np.eye(3)[y];hard=-np.mean(logp[np.arange(len(y)),y]);g=x.T@(p-target)/len(y)
    if teacher_probabilities is None:return float(hard),g
    softlog=log_softmax(x@w/temperature);soft=np.exp(softlog);q=teacher_probabilities;kl=np.mean(np.sum(q*(np.log(q)-softlog),axis=1));gradient=(1-mix)*g+mix*temperature*x.T@(soft-q)/len(y);return float((1-mix)*hard+mix*temperature**2*kl),gradient


def train(seed,teacher=None,steps=400):
    x,y=data();w=np.random.default_rng(seed).normal(0,.1,(3,3));q=None if teacher is None else np.exp(log_softmax(x@teacher/2.))
    for _ in range(steps):w-=.1*objective(w,x,y,q)[1]
    return w


def evaluate(w):
    x,y=data(seed=23,count=30);logp=log_softmax(x@w);return float(np.mean(logp.argmax(axis=1)==y)),float(-np.mean(logp[np.arange(len(y)),y]))


if __name__=='__main__':
    teacher=train(1);student=train(2,teacher);baseline=train(2)
    for name,w in [('teacher',teacher),('same-size distilled student',student),('same-init supervised baseline',baseline)]:print(name,'parameters',w.size,'synthetic held-out accuracy/NLL',tuple(round(v,9) for v in evaluate(w)))
    x,y=data();q=np.exp(log_softmax(x@teacher/2.));loss,g=objective(teacher,x,y,q,mix=1.);print('matching its own fixed distribution: KL and gradient norm',loss,float(np.linalg.norm(g)))
