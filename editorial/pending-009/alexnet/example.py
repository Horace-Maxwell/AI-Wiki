import numpy as np

def plan(side=224,channels=(96,256,384,384,256),hidden=4096,classes=1000):
    if type(side) is not int or side<1 or len(channels)!=5 or any(type(n) is not int or n<1 for n in (*channels,hidden,classes)):
        raise ValueError('positive integer dimensions required')
    # Explicit teaching convention: first convolution uses symmetric padding 2.
    specs=zip(channels,(11,5,3,3,3),(4,1,1,1,1),(2,2,1,1,1),(1,2,1,2,2))
    n,cin=side,3;layers=[]
    for i,(cout,k,stride,padding,groups) in enumerate(specs,1):
        if cin%groups or cout%groups:raise ValueError('channel counts must divide into groups')
        n=(n+2*padding-k)//stride+1
        if n<1:raise ValueError('spatial extent collapsed')
        layers.append(dict(kind='conv',name=f'conv{i}',cin=cin,cout=cout,k=k,stride=stride,padding=padding,groups=groups,
                           shape=(n,n,cout),parameters=cout*(cin//groups*k*k+1)))
        cin=cout
        if i in (1,2):layers.append(dict(kind='lrn',name=f'lrn{i}',parameters=0))
        if i in (1,2,5):
            n=(n-3)//2+1
            if n<1:raise ValueError('pooling extent collapsed')
            layers.append(dict(kind='pool',name=f'pool{i}',shape=(n,n,cout),parameters=0))
    cin=n*n*cin
    for i,cout in enumerate((hidden,hidden,classes),1):
        layers.append(dict(kind='fc',name=f'fc{i}',cin=cin,cout=cout,parameters=cin*cout+cout));cin=cout
    return layers

def grouped_conv(image,weights,bias,stride=1,padding=0,groups=1):
    a,w,b=np.asarray(image,dtype=float),np.asarray(weights,dtype=float),np.asarray(bias,dtype=float)
    if any(type(n) is not int or n<1 for n in (stride,groups)) or type(padding) is not int or padding<0:
        raise ValueError('invalid stride, padding or group count')
    if a.ndim!=3 or w.ndim!=4 or w.shape[2]!=w.shape[3] or a.shape[2]%groups or w.shape[0]%groups or w.shape[1]!=a.shape[2]//groups or b.shape!=(w.shape[0],):
        raise ValueError('incompatible grouped-convolution shapes')
    if min(a.shape)<1 or min(w.shape)<1 or not all(np.isfinite(v).all() for v in (a,w,b)):
        raise ValueError('finite nonempty arrays required')
    padded=np.pad(a,((padding,padding),(padding,padding),(0,0)));k=w.shape[2]
    if min(padded.shape[:2])<k:raise ValueError('kernel larger than padded input')
    windows=np.lib.stride_tricks.sliding_window_view(padded,(k,k),axis=(0,1))[::stride,::stride]
    ci,co=a.shape[2]//groups,w.shape[0]//groups
    return np.concatenate([np.einsum('hwcij,ocij->hwo',windows[:,:,g*ci:(g+1)*ci],w[g*co:(g+1)*co])+b[g*co:(g+1)*co] for g in range(groups)],axis=2)

def lrn(image):
    a=np.asarray(image,dtype=float)
    if a.ndim!=3 or min(a.shape)<1 or not np.isfinite(a).all():raise ValueError('finite HWC array required')
    # The paper uses alpha times a sum; no division by the window size.
    return np.stack([a[:,:,c]/(2+1e-4*(a[:,:,max(0,c-2):c+3]**2).sum(axis=2))**.75 for c in range(a.shape[2])],axis=2)

def max_pool(image):
    a=np.asarray(image,dtype=float)
    if a.ndim!=3 or min(a.shape[:2])<3 or a.shape[2]<1 or not np.isfinite(a).all():raise ValueError('finite HWC input at least 3x3 required')
    return np.lib.stride_tricks.sliding_window_view(a,(3,3),axis=(0,1))[::2,::2].max(axis=(-1,-2))

def tiny_forward(image,seed=13):
    a=np.asarray(image,dtype=float)
    if a.shape!=(64,64,3) or not np.isfinite(a).all():raise ValueError('tiny model expects finite 64x64 RGB input')
    rng=np.random.default_rng(seed);trace=[]
    for l in plan(64,(4,8,12,12,8),16,10):
        if l['kind']=='conv':
            w=rng.normal(scale=.01,size=(l['cout'],l['cin']//l['groups'],l['k'],l['k']))
            b=np.full(l['cout'],1. if l['name'] in ('conv2','conv4','conv5') else 0.)
            a=np.maximum(grouped_conv(a,w,b,l['stride'],l['padding'],l['groups']),0)
        elif l['kind']=='lrn':a=lrn(a)
        elif l['kind']=='pool':a=max_pool(a)
        else:
            w=rng.normal(scale=.01,size=(l['cin'],l['cout']));a=a.ravel()@w
            # Original non-inverted dropout convention: deterministic test-time factor.
            if l['name']!='fc3':a=.5*np.maximum(a+1,0)
        trace.append((l['name'],a.shape))
    probabilities=np.exp(a-a.max());probabilities/=probabilities.sum()
    return probabilities,trace

if __name__=='__main__':
    full=plan()
    print('weight layers:',sum(l['kind'] in ('conv','fc') for l in full))
    print('parameters with stated padding/groups:',sum(l['parameters'] for l in full))
    print('full convolution shapes:',[l['shape'] for l in full if l['kind']=='conv'])
    print('224, k11, stride4, padding0 versus2:',(224-11)//4+1,(224+4-11)//4+1)
    p,trace=tiny_forward(np.random.default_rng(9).normal(size=(64,64,3)))
    print('untrained tiny probabilities:',p.round(5).tolist());print('sum:',round(float(p.sum()),12))
