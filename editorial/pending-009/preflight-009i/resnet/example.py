import numpy as np

EPS=1e-5

def conv(image,weights,stride=1):
    a,w=np.asarray(image,dtype=float),np.asarray(weights,dtype=float)
    if a.ndim!=3 or w.ndim!=4 or w.shape[1]!=a.shape[2] or w.shape[2]!=w.shape[3] or w.shape[2]%2!=1:
        raise ValueError('need compatible HWC input and odd square OIKK weights')
    if type(stride) is not int or stride<1 or min(a.shape)<1 or min(w.shape)<1 or not np.isfinite(a).all() or not np.isfinite(w).all():
        raise ValueError('invalid convolution values')
    radius=w.shape[2]//2;a=np.pad(a,((radius,radius),(radius,radius),(0,0)))
    windows=np.lib.stride_tricks.sliding_window_view(a,w.shape[2:],axis=(0,1))[::stride,::stride]
    return np.einsum('hwcij,ocij->hwo',windows,w)

def bn_inference(x,stats):
    # Supplied running statistics; this is not training-mode batch normalization.
    a=np.asarray(x,dtype=float);mean,var,gamma,beta=[np.asarray(v,dtype=float) for v in stats]
    if a.ndim!=3 or min(a.shape)<1 or any(v.shape!=(a.shape[2],) for v in (mean,var,gamma,beta)):
        raise ValueError('one BN value per output channel required')
    if not all(np.isfinite(v).all() for v in (a,mean,var,gamma,beta)) or np.any(var<0):
        raise ValueError('finite statistics and nonnegative variance required')
    return (a-mean)/np.sqrt(var+EPS)*gamma+beta

def init_block(cin,cout,stride=1,bottleneck=False,seed=23):
    if any(type(n) is not int or n<1 for n in (cin,cout,stride)) or type(bottleneck) is not bool or (bottleneck and cout%4):
        raise ValueError('positive widths/stride; bottleneck output must divide by four')
    rng=np.random.default_rng(seed)
    def layer(incoming,outgoing,k,s):
        weights=rng.normal(size=(outgoing,incoming,k,k))*np.sqrt(2/(incoming*k*k))
        stats=(np.zeros(outgoing),np.ones(outgoing),np.ones(outgoing),np.zeros(outgoing))
        return weights,stats,s
    kernels=(1,3,1) if bottleneck else (3,3)
    widths=(cout//4,cout//4,cout) if bottleneck else (cout,cout)
    layers=[];incoming=cin
    for i,(k,outgoing) in enumerate(zip(kernels,widths)):
        layers.append(layer(incoming,outgoing,k,stride if i==0 else 1));incoming=outgoing
    shortcut=layer(cin,cout,1,stride) if cin!=cout or stride!=1 else None
    return dict(layers=layers,shortcut=shortcut)

def forward(image,block):
    x=np.asarray(image,dtype=float);a=x
    for i,(w,stats,stride) in enumerate(block['layers']):
        a=bn_inference(conv(a,w,stride),stats)
        if i<len(block['layers'])-1:a=np.maximum(a,0)
    if block['shortcut'] is None:skip=x
    else:
        w,stats,stride=block['shortcut'];skip=bn_inference(conv(x,w,stride),stats)
    if a.shape!=skip.shape:raise ValueError('shortcut and residual shapes must match exactly')
    return np.maximum(a+skip,0)

def parameter_count(block):
    layers=block['layers']+([block['shortcut']] if block['shortcut'] is not None else [])
    return sum(w.size+stats[2].size+stats[3].size for w,stats,stride in layers)

if __name__=='__main__':
    x=np.random.default_rng(6).normal(size=(7,7,4))
    basic=init_block(4,8,stride=2);y=forward(x,basic)
    bottle=init_block(8,8,bottleneck=True);z=forward(y,bottle)
    print('basic projection block:',x.shape,'->',y.shape,'parameters:',parameter_count(basic))
    print('bottleneck block:',y.shape,'->',z.shape,'parameters:',parameter_count(bottle))
    identity=init_block(4,4)
    for w,stats,stride in identity['layers']:w.fill(0)
    print('zero residual yields ReLU(x):',np.allclose(forward(x,identity),np.maximum(x,0)))
    print('zero residual equals signed x:',np.allclose(forward(x,identity),x))
