import numpy as np


def views():return [np.array(x,dtype=float) for x in ([[1,.1],[.1,1],[-.9,-.7]],[[.9,-.1],[-.1,.9],[-.8,-.8]],[[.8,0],[0,.8],[-.7,-.5]])]


def softmax(x):
    z=x-x.max(axis=-1,keepdims=True);e=np.exp(z);return e/e.sum(axis=-1,keepdims=True)


def targets(teacher,center):return [softmax((x@teacher-center)/.2) for x in views()[:2]]


def objective(student,frozen_targets):
    crops=views();loss=0.;gradient=np.zeros_like(student);pairs=0
    for ti,target in enumerate(frozen_targets):
        for si,x in enumerate(crops):
            if ti==si:continue
            logits=x@student/.5;maximum=logits.max(axis=1,keepdims=True);logp=logits-maximum-np.log(np.exp(logits-maximum).sum(axis=1,keepdims=True));p=np.exp(logp);loss-=np.mean(np.sum(target*logp,axis=1));gradient+=x.T@(p-target)/(.5*len(x));pairs+=1
    return loss/pairs,gradient/pairs,pairs


def step(student,teacher,center,rate=.03):
    frozen=targets(teacher,center);loss,g,pairs=objective(student,frozen);raw_mean=np.concatenate([x@teacher for x in views()[:2]]).mean(axis=0)
    new_student=student-rate*g;new_teacher=.9*teacher+.1*new_student;new_center=.8*center+.2*raw_mean
    return new_student,new_teacher,new_center,loss


def initial():return np.array([[.4,-.2,.1],[-.1,.5,-.3]])


if __name__=='__main__':
    s=initial();t=s.copy();c=np.zeros(3);start=objective(s,targets(t,c))[0]
    for _ in range(150):s,t,c,loss=step(s,t,c)
    p=np.concatenate(targets(t,c));print('DINO-style loss before/after',round(start,9),round(objective(s,targets(t,c))[0],9),'center',c.round(9).tolist());print('teacher mean probabilities',p.mean(axis=0).round(9).tolist(),'mean entropy',round(float(-np.mean(np.sum(p*np.log(p),axis=1))),9))
    s=np.zeros((2,3));z=objective(s,targets(s,np.zeros(3)));print('uniform stationary loss',round(z[0],9),'gradient norm',float(np.linalg.norm(z[1])),'cross-view pairs',z[2])
