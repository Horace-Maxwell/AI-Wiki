import numpy as np

C3 = tuple(tuple((start+j)%6 for j in range(3)) for start in range(6)) + \
     tuple(tuple((start+j)%6 for j in range(4)) for start in range(6)) + \
     ((0,1,3,4),(1,2,4,5),(0,2,3,5),tuple(range(6)))

def squash(x):
    return 1.7159*np.tanh((2/3)*x)

def conv_valid(image, weights, bias):
    a,w,b=np.asarray(image,dtype=float),np.asarray(weights,dtype=float),np.asarray(bias,dtype=float)
    if a.ndim!=3 or w.ndim!=4 or w.shape[2:]!=(5,5) or a.shape[2]!=w.shape[1] or b.shape!=(w.shape[0],):
        raise ValueError('need HWC image, OI55 weights and O bias')
    if min(a.shape[:2])<5 or min(w.shape)<1 or not all(np.isfinite(v).all() for v in (a,w,b)):
        raise ValueError('invalid convolution input')
    windows=np.lib.stride_tricks.sliding_window_view(a,(5,5),axis=(0,1))
    return np.einsum('hwcij,ocij->hwo',windows,w)+b

def subsample(image, scale, bias):
    a=np.asarray(image,dtype=float);scale=np.asarray(scale,dtype=float);bias=np.asarray(bias,dtype=float)
    if a.ndim!=3 or min(a.shape)<1 or a.shape[0]%2 or a.shape[1]%2 or scale.shape!=(a.shape[2],) or bias.shape!=scale.shape:
        raise ValueError('need even HWC dimensions and one scale/bias per channel')
    if not all(np.isfinite(v).all() for v in (a,scale,bias)):
        raise ValueError('subsampling values must be finite')
    summed=a.reshape(a.shape[0]//2,2,a.shape[1]//2,2,a.shape[2]).sum(axis=(1,3))
    return squash(summed*scale+bias)

def competitive_loss(distances, target, reject_cost=10.):
    d=np.asarray(distances,dtype=float)
    if d.ndim!=1 or not len(d) or not np.isfinite(d).all() or np.any(d<0):
        raise ValueError('finite nonnegative class distances required')
    if type(target) is not int or not 0<=target<len(d) or not np.isfinite(reject_cost) or reject_cost<=0:
        raise ValueError('valid target and positive reject cost required')
    logz=np.logaddexp.reduce(np.r_[-reject_cost,-d])
    gradient=-np.exp(-d-logz);gradient[target]+=1
    return float(d[target]+logz),gradient

def init_lenet(seed=11):
    rng=np.random.default_rng(seed)
    def weights(outgoing,incoming):
        return rng.normal(size=(outgoing,incoming,5,5))/np.sqrt(25*incoming)
    return dict(c1w=weights(6,1),c1b=np.zeros(6),s2a=np.full(6,.25),s2b=np.zeros(6),
                c3w=[weights(1,len(c)) for c in C3],c3b=np.zeros(16),
                s4a=np.full(16,.25),s4b=np.zeros(16),c5w=weights(120,16),c5b=np.zeros(120),
                f6w=rng.normal(size=(120,84))/np.sqrt(120),f6b=np.zeros(84),
                prototypes=rng.choice([-1.,1.],size=(10,84)))

def parameter_count(model):
    return sum(sum(a.size for a in v) if isinstance(v,list) else v.size
               for k,v in model.items() if k!='prototypes')

def forward(image, model):
    a=np.asarray(image,dtype=float)
    if a.shape!=(32,32,1) or not np.isfinite(a).all():
        raise ValueError('expected finite 32x32x1 input')
    trace=[]
    def record(name,x):
        trace.append((name,x.shape));return x
    a=record('C1',squash(conv_valid(a,model['c1w'],model['c1b'])))
    a=record('S2',subsample(a,model['s2a'],model['s2b']))
    a=record('C3',squash(np.concatenate([
        conv_valid(a[:,:,list(channels)],model['c3w'][i],model['c3b'][i:i+1])
        for i,channels in enumerate(C3)],axis=2)))
    a=record('S4',subsample(a,model['s4a'],model['s4b']))
    a=record('C5',squash(conv_valid(a,model['c5w'],model['c5b'])))
    a=record('F6',squash(a.ravel()@model['f6w']+model['f6b']))
    distances=record('RBF',((model['prototypes']-a)**2).sum(axis=1))
    return distances,trace

if __name__=='__main__':
    model=init_lenet();image=np.zeros((32,32,1));image[8:24,14:18,0]=1
    distances,trace=forward(image,model)
    print('trainable parameters excluding fixed codebook:',parameter_count(model))
    print('C3 connections:',sum(map(len,C3)),'C3 parameters:',sum(w.size for w in model['c3w'])+16)
    for name,shape in trace:print(name,shape)
    print('untrained RBF distances:',distances.round(4).tolist())
    print('zero input distances:',forward(np.zeros_like(image),model)[0].tolist())
    print('toy distance loss:',round(competitive_loss([1,2,3],1,4)[0],6))
