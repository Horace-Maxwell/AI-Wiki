import numpy as np


def example():
    return np.array([[0.,0],[1,0],[1,2]]),np.array([1.,2.,-1.]),np.array([.3,-.2,.1,.4,.5,-.6,.05])


def pass_messages(position,features,theta,batch=None):
    x,h,t = [np.asarray(a,dtype=float) for a in (position,features,theta)]
    if x.ndim != 2 or not 1 <= len(x) <= 12 or h.shape != (len(x),) or t.shape != (7,) or not all(np.isfinite(a).all() for a in (x,h,t)):
        raise ValueError('Use small finite coordinates, scalar node features and seven filter parameters.')
    group = np.zeros(len(x),dtype=int) if batch is None else np.asarray(batch)
    if group.shape != (len(x),):raise ValueError('One graph ID per node is required.')
    out = h.copy(); jac = np.zeros((len(x),7)); edges=0
    for i in range(len(x)):
        for j in range(len(x)):
            if i==j or group[i]!=group[j]:continue
            d2 = float(np.sum((x[i]-x[j])**2)); hidden = np.tanh(t[:2]*d2+t[2:4]); weight = hidden@t[4:6]+t[6]
            out[i] += h[j]*weight
            local = np.r_[t[4:6]*(1-hidden**2)*d2,t[4:6]*(1-hidden**2),hidden,1.]
            jac[i] += h[j]*local; edges+=1
    return out,jac,edges


def loss_grad(theta,target=1.5):
    x,h,_ = example();out,jac,_ = pass_messages(x,h,theta);error=out.sum()-target
    return .5*error**2,error*jac.sum(axis=0)


if __name__ == '__main__':
    x,h,t=example();out,jac,edges=pass_messages(x,h,t);print('node outputs',out.round(9).tolist(),'graph sum',round(float(out.sum()),9),'directed messages',edges)
    grouped,_,count=pass_messages(np.concatenate([x,x+10]),np.r_[h,h],t,[0,0,0,1,1,1]);print('batched graph sums',[round(float(grouped[:3].sum()),9),round(float(grouped[3:].sum()),9)],'messages',count)
    start=loss_grad(t)[0]
    for _ in range(60):loss,grad=loss_grad(t);t-=.01*grad
    print('filter training loss',round(start,9),round(loss_grad(t)[0],9))
