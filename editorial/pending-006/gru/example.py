import numpy as np


def bounded(value):
    a=np.array(value,dtype=np.float64,copy=True)
    if not np.isfinite(a).all() or np.any(np.abs(a)>8):raise ValueError('finite entries with magnitude at most 8 required')
    return a


def sigmoid(a):
    a=np.asarray(a,dtype=float);out=np.empty_like(a);positive=a>=0
    out[positive]=1/(1+np.exp(-a[positive]));e=np.exp(a[~positive]);out[~positive]=e/(1+e)
    return out


def gru(x,h,wi,wh,bi,bh,mode='after'):
    x,h,wi,wh,bi,bh=[bounded(v) for v in (x,h,wi,wh,bi,bh)]
    if x.ndim!=1 or h.ndim!=1 or not 1<=len(x)<=4 or not 1<=len(h)<=4:raise ValueError('bounded feature/state vectors required')
    size=len(h)
    if wi.shape!=(3*size,len(x)) or wh.shape!=(3*size,size) or bi.shape!=(3*size,) or bh.shape!=(3*size,):raise ValueError('r,z,n parameter shapes required')
    if mode not in ('before','after'):raise ValueError('reset mode must be before or after')
    affine=wi@x+bi+wh@h+bh;r=sigmoid(affine[:size]);z=sigmoid(affine[size:2*size])
    dr=np.diag(r*(1-r))@wh[:size];dz=np.diag(z*(1-z))@wh[size:2*size]
    un=wh[2*size:];recurrent_bias=bh[2*size:];incoming=wi[2*size:]@x+bi[2*size:]
    if mode=='before':
        pre=incoming+un@(r*h)+recurrent_bias
        dpre=un@(np.diag(r)+np.diag(h)@dr)
    else:
        rec=un@h+recurrent_bias;pre=incoming+r*rec
        dpre=np.diag(r)@un+np.diag(rec)@dr
    candidate=np.tanh(pre);dn=np.diag(1-candidate*candidate)@dpre
    new_h=z*h+(1-z)*candidate
    jac=np.diag(z)+np.diag(h-candidate)@dz+np.diag(1-z)@dn
    return dict(h=new_h,r=r,z=z,candidate=candidate,pre=pre,jacobian=jac)


if __name__=='__main__':
    wi=np.zeros((6,1));wh=np.zeros((6,2));wh[4:]=[[0,1],[1,0]]
    bi=np.array([-np.log(3),np.log(3),0,0,0,0]);bh=np.zeros(6)
    for mode in ('before','after'):
        result=gru([0],[1,2],wi,wh,bi,bh,mode)
        print(mode,'reset:',np.round(result['r'],6).tolist(),'update:',result['z'].tolist())
        print('candidate preactivation:',result['pre'].tolist(),'new state:',np.round(result['h'],9).tolist())
        print('state Jacobian:',np.round(result['jacobian'],9).tolist())
