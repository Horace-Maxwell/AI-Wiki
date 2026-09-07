import numpy as np

REPEATS = {'D': (2,2,3,3,3), 'E': (2,2,4,4,4)}

def plan(configuration='D', side=224, channels=(64,128,256,512,512), hidden=4096, classes=1000):
    if configuration not in REPEATS or type(side) is not int or side < 32:
        raise ValueError('need configuration D/E and integer side >= 32')
    if len(channels) != 5 or any(type(c) is not int or c < 1 for c in (*channels,hidden,classes)):
        raise ValueError('need five positive integer widths, hidden size and class count')
    n, incoming, layers = side, 3, []
    for block,(repeats,outgoing) in enumerate(zip(REPEATS[configuration],channels),1):
        for index in range(repeats):
            weights = 9*incoming*outgoing
            layers.append(dict(kind='conv', name=f'conv{block}_{index+1}', side=n,
                               incoming=incoming,outgoing=outgoing,
                               parameters=weights+outgoing, macs=n*n*weights))
            incoming=outgoing
        n//=2
        layers.append(dict(kind='pool',name=f'pool{block}',side=n,channels=incoming,
                           parameters=0,macs=0))
    incoming=n*n*incoming
    for index,outgoing in enumerate((hidden,hidden,classes),1):
        layers.append(dict(kind='fc',name=f'fc{index}',incoming=incoming,outgoing=outgoing,
                           parameters=incoming*outgoing+outgoing,macs=incoming*outgoing))
        incoming=outgoing
    return layers

def conv_same(image, weights, bias):
    # HWC image; output-channel, input-channel, height, width weights.
    a,w,b=np.asarray(image,dtype=float),np.asarray(weights,dtype=float),np.asarray(bias,dtype=float)
    if a.ndim!=3 or w.ndim!=4 or w.shape[2:]!=(3,3) or w.shape[1]!=a.shape[2] or b.shape!=(w.shape[0],):
        raise ValueError('need HWC image, OI33 weights and O bias')
    if min(a.shape)<1 or w.shape[0]<1 or not all(np.isfinite(v).all() for v in (a,w,b)):
        raise ValueError('arrays must be finite and nonempty')
    padded=np.pad(a,((1,1),(1,1),(0,0)))
    windows=np.lib.stride_tricks.sliding_window_view(padded,(3,3),axis=(0,1))
    return np.einsum('hwcij,ocij->hwo',windows,w)+b

def max_pool(image):
    a=np.asarray(image,dtype=float)
    if a.ndim!=3 or min(a.shape[:2])<2 or a.shape[2]<1 or not np.isfinite(a).all():
        raise ValueError('need finite HWC image with spatial dimensions >= 2')
    h,w=a.shape[0]//2,a.shape[1]//2
    return a[:2*h,:2*w].reshape(h,2,w,2,a.shape[2]).max(axis=(1,3))

def tiny_vgg(image, configuration='D', seed=17):
    a=np.asarray(image,dtype=float)
    if a.shape!=(32,32,3) or not np.isfinite(a).all():
        raise ValueError('tiny demonstration expects finite 32x32 RGB values')
    layers=plan(configuration,side=32,channels=(2,4,8,8,8),hidden=16,classes=10)
    rng=np.random.default_rng(seed)
    for layer in layers:
        if layer['kind']=='conv':
            incoming,outgoing=layer['incoming'],layer['outgoing']
            weights=rng.normal(size=(outgoing,incoming,3,3))*np.sqrt(2/(9*incoming))
            a=np.maximum(conv_same(a,weights,np.zeros(outgoing)),0)
        elif layer['kind']=='pool':
            a=max_pool(a)
        else:
            a=a.ravel()
            weights=rng.normal(size=(layer['incoming'],layer['outgoing']))*np.sqrt(2/layer['incoming'])
            a=a@weights
            if layer['name']!='fc3':
                a=np.maximum(a,0)
    exponent=np.exp(a-a.max())
    return exponent/exponent.sum()

if __name__=='__main__':
    for configuration in ('D','E'):
        layers=plan(configuration)
        print(configuration,'weight layers:',sum(l['kind']!='pool' for l in layers),
              'parameters:',sum(l['parameters'] for l in layers),
              'multiply-accumulates:',sum(l['macs'] for l in layers))
    image=np.random.default_rng(5).normal(size=(32,32,3))
    p=tiny_vgg(image)
    print('untrained tiny D probabilities:',p.round(5).tolist())
    print('sum:',round(float(p.sum()),12))
