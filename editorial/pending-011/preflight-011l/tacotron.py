"""Original attention/grouped-frame training example, not Tacotron replication.

Fixed two-dimensional encoder states and query recurrence replace CBHG/GRUs.
Trainable content attention, grouped acoustic projection and linear-frequency
projection use equal mean L1 losses, including padded frames. No stop gate,
dropout, real mel filterbank, speech data, waveform synthesis or listening score.
"""
import json
import numpy as np


def matrix(value,columns,max_rows=64):
    a=np.asarray(value)
    if a.dtype.kind not in 'fiu' or a.ndim!=2 or not 1<=len(a)<=max_rows or a.shape[1]!=columns or not np.isfinite(a).all() or np.any((a < -8)|(a > 8)):raise ValueError('Invalid bounded matrix')
    return a.astype(float)


def pack(frames,r=2):
    y=matrix(frames,2)
    if type(r) is not int or not 1<=r<=4:raise ValueError('Invalid reduction factor')
    padding=(-len(y))%r;padded=np.pad(y,((0,padding),(0,0)))
    blocks=padded.reshape(-1,r,2);feedback=np.vstack([np.zeros((1,2)),blocks[:-1,-1]])
    return dict(padded=padded,blocks=blocks,feedback=feedback,padding=padding)


def initialize(r=2,seed=5):
    if type(r) is not int or not 1<=r<=4 or type(seed) is not int or not 0<=seed<2**32:raise ValueError('Invalid model settings')
    rng=np.random.default_rng(seed)
    return dict(v=np.array([.6,-.4]),w=rng.normal(0,.12,(5,2*r)),p=rng.normal(0,.12,(2,3)))


def parameters(value,r):
    if not isinstance(value,dict) or set(value)!={'v','w','p'}:raise ValueError('Invalid parameter names')
    p={k:np.asarray(v) for k,v in value.items()};shapes=dict(v=(2,),w=(5,2*r),p=(2,3))
    if any(a.shape!=shapes[k] or a.dtype.kind not in 'fiu' or not np.isfinite(a).all() or np.any((a < -8)|(a > 8)) for k,a in p.items()):raise ValueError('Invalid parameter values')
    return {k:a.astype(float) for k,a in p.items()}


def attention(memory,query,v):
    features=np.tanh(memory+query);scores=features@v;weights=np.exp(scores-scores.max());weights/=weights.sum()
    return weights,weights@memory,features


def smoother(n):
    # A fixed whole-sequence context operator, not a learned CBHG postnet.
    return .8*np.eye(n)+.1*np.eye(n,k=1)+.1*np.eye(n,k=-1)


def objective(memory,mel_target,linear_target,value,r=2):
    m=matrix(memory,2,max_rows=16);packed=pack(mel_target,r);p=parameters(value,r)
    linear=matrix(linear_target,3)
    if len(linear)!=len(mel_target):raise ValueError('Acoustic target lengths disagree')
    linear=np.pad(linear,((0,packed['padding']),(0,0)));query=np.zeros(2);features=[];weights=[];energy_features=[]
    for feedback in packed['feedback']:
        query=np.tanh(.3*query+feedback)
        a,context,e=attention(m,query,p['v']);features.append(np.r_[context,feedback,1.]);weights.append(a);energy_features.append(e)
    x=np.array(features);prediction=(x@p['w']).reshape(-1,2);k=smoother(len(prediction));smooth=k@prediction;linear_prediction=smooth@p['p']
    mel_residual=prediction-packed['padded'];linear_residual=linear_prediction-linear
    loss=float(np.mean(abs(mel_residual))+np.mean(abs(linear_residual)))
    dl=np.sign(linear_residual)/linear_residual.size;dp=smooth.T@dl
    dy=np.sign(mel_residual)/mel_residual.size+k.T@dl@p['p'].T;db=dy.reshape(len(x),2*r)
    dw=x.T@db;dx=db@p['w'].T;dv=np.zeros(2)
    for i,a in enumerate(weights):
        da=m@dx[i,:2];de=a*(da-a@da);dv+=energy_features[i].T@de
    return dict(loss=loss,mel_loss=float(np.mean(abs(mel_residual))),linear_loss=float(np.mean(abs(linear_residual))),gradient=dict(v=dv,w=dw,p=dp),
        mel=prediction,linear=linear_prediction,attention=np.array(weights),feedback=packed['feedback'],padding=packed['padding'])


def fit(memory,mel,linear,steps=200,rate=.03,r=2):
    if type(steps) is not int or not 0<=steps<=500 or type(rate) not in (int,float) or not 0<rate<=.1:raise ValueError('Invalid training settings')
    p=initialize(r);history=[]
    for _ in range(steps):
        result=objective(memory,mel,linear,p,r);history.append(result['loss'])
        p={k:v-rate*result['gradient'][k] for k,v in p.items()}
    history.append(objective(memory,mel,linear,p,r)['loss'])
    return dict(parameters=p,history=history)


def generate(memory,value,steps=4,r=2):
    m=matrix(memory,2,16)
    if type(r) is not int or not 1<=r<=4 or type(steps) is not int or not 1<=steps<=16:raise ValueError('Use a bounded external decoding limit')
    p=parameters(value,r);query=np.zeros(2);feedback=np.zeros(2);frames=[];weights=[];inputs=[]
    for _ in range(steps):
        inputs.append(feedback.copy());query=np.tanh(.3*query+feedback)
        a,context,_=attention(m,query,p['v']);block=(np.r_[context,feedback,1.]@p['w']).reshape(r,2)
        frames.extend(block);weights.append(a);feedback=block[-1]
    mel=np.array(frames)
    return dict(mel=mel,linear=smoother(len(mel))@mel@p['p'],attention=np.array(weights),feedback=np.array(inputs),stopping='external fixed step limit')


def demo():
    memory=np.array([[1.,0.],[0.,1.],[-1.,.5]])
    mel=np.array([[.2,.1],[.3,.2],[.5,.4],[.6,.5],[.7,.4],[.4,.2],[.1,.1]])
    linear=mel@np.array([[1.,.5,.2],[.3,.8,1.1]])
    learned=fit(memory,mel,linear);teacher=objective(memory,mel,linear,learned['parameters']);inference=generate(memory,learned['parameters'])
    return dict(reduction_factor=2,steps=200,original_frames=7,padded_frames=8,padding=teacher['padding'],training_first=learned['history'][0],training_last=learned['history'][-1],training_history=learned['history'][::10],
        mel_target=mel.tolist(),linear_target=linear.tolist(),teacher={k:teacher[k].tolist() for k in ('mel','linear','attention','feedback')},
        inference={k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in inference.items()},
        parameters={k:v.tolist() for k,v in learned['parameters'].items()})


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
