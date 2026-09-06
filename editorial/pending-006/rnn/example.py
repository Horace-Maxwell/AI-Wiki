import numpy as np


def bounded(value):
    a=np.array(value,dtype=np.float64,copy=True)
    if not np.isfinite(a).all() or np.any(np.abs(a)>8):raise ValueError('finite entries with magnitude at most 8 required')
    return a


def rnn(sequence,wx,wh,b,h0=None):
    wx,wh,b=[bounded(v) for v in (wx,wh,b)]
    if wx.ndim!=2 or not 1<=wx.shape[0]<=4 or not 1<=wx.shape[1]<=4:raise ValueError('bounded H by D input matrix required')
    hsize,d=wx.shape
    if wh.shape!=(hsize,hsize) or b.shape!=(hsize,):raise ValueError('recurrent matrix or bias shape mismatch')
    x=bounded(sequence)
    if x.ndim==1 and x.size==0:x=x.reshape(0,d)
    if x.ndim!=2 or x.shape[1]!=d or len(x)>32:raise ValueError('bounded T by D sequence required')
    h=np.zeros(hsize) if h0 is None else bounded(h0)
    if h.shape!=(hsize,):raise ValueError('initial state must have H entries')
    history=[]
    for item in x:
        h=np.tanh(wx@item+wh@h+b)
        history.append(h.copy())
    return np.array(history).reshape(len(x),hsize),h.copy()


if __name__=='__main__':
    x=[[1],[0],[-1],[2]];wx=[[.5],[-.5]];wh=[[.5,.25],[-.25,.5]];b=[0,.1]
    states,last=rnn(x,wx,wh,b)
    first,carry=rnn(x[:2],wx,wh,b);second,_=rnn(x[2:],wx,wh,b,carry)
    reset_states=np.array([rnn([item],wx,wh,b)[1] for item in x])
    print('states:',np.round(states,9).tolist())
    print('readout h[0]-h[1]:',np.round(states[:,0]-states[:,1],9).tolist())
    print('chunked state carry matches:',np.array_equal(states,np.concatenate((first,second))))
    print('reset-each-step states:',np.round(reset_states,9).tolist())
