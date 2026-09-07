"""Original cost planner and one small EfficientNet-style MBConv-SE block.
No full B0 training/inference. Unit-statistic inference BN; symmetric padding.
"""
import math
import numpy as np


def positive(n):
    if isinstance(n, (bool, np.bool_)) or not isinstance(n, (int, np.integer)) or n < 1:
        raise ValueError('expected a positive integer')
    return int(n)


def image(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 3 or min(x.shape) < 1 or not np.isfinite(x).all():
        raise ValueError('expected finite nonempty HWC input')
    return x


def depthwise(x, w, stride=1):
    x, w, stride = image(x), np.asarray(w, dtype=float), positive(stride)
    if (w.ndim != 3 or w.shape[0] != w.shape[1] or w.shape[0] % 2 != 1
            or w.shape[2] != x.shape[2] or not np.isfinite(w).all()):
        raise ValueError('expected odd square KH-KW-C weights')
    k = w.shape[0]
    z = np.pad(x, ((k//2,k//2),(k//2,k//2),(0,0)))
    y = np.empty(((x.shape[0]+stride-1)//stride, (x.shape[1]+stride-1)//stride, x.shape[2]))
    for i in range(y.shape[0]):
        for j in range(y.shape[1]):
            y[i,j] = (z[i*stride:i*stride+k,j*stride:j*stride+k]*w).sum(axis=(0,1))
    return y


def pointwise(x, w):
    x, w = image(x), np.asarray(w, dtype=float)
    if w.ndim != 2 or min(w.shape) < 1 or w.shape[0] != x.shape[2] or not np.isfinite(w).all():
        raise ValueError('pointwise weights must have shape Cin-Cout')
    return x @ w



def sigmoid(x):
    return np.exp(-np.logaddexp(0,-np.asarray(x,dtype=float)))


def swish(x):
    return x*sigmoid(x)


def round_channels(channels,width=1.,divisor=8):
    channels,divisor=positive(channels),positive(divisor)
    if not np.isfinite(width) or width<=0:
        raise ValueError('width must be positive and finite')
    raw=channels*width
    result=max(divisor,int(raw+divisor/2)//divisor*divisor)
    return result+divisor if result<.9*raw else result


def repeats(count,depth=1.):
    count=positive(count)
    if not np.isfinite(depth) or depth<=0:
        raise ValueError('depth must be positive and finite')
    return math.ceil(count*depth)


# (kernel, expansion, output channels, repeat count, first-block stride)
STAGES=((3,1,16,1,1),(3,6,24,2,2),(5,6,40,2,2),(3,6,80,3,2),
        (5,6,112,3,1),(5,6,192,4,2),(3,6,320,1,1))


def plan(width=1.,depth=1.,resolution=224,classes=1000):
    resolution,classes=positive(resolution),positive(classes)
    c=round_channels(32,width);side=(resolution+1)//2
    params=3*3*3*c+2*c;macs=side*side*3*3*3*c
    stages=[]
    for k,t,out,n,stride in STAGES:
        out=round_channels(out,width);n=repeats(n,depth)
        for j in range(n):
            e=t*c;next_side=(side+(stride if j==0 else 1)-1)//(stride if j==0 else 1)
            if t!=1:
                params+=c*e+2*e;macs+=side*side*c*e
            params+=k*k*e+2*e;macs+=next_side*next_side*k*k*e
            reduced=max(1,int(c*.25))  # Relative to block INPUT, not expanded width.
            params+=2*e*reduced+reduced+e;macs+=2*e*reduced
            params+=e*out+2*out;macs+=next_side*next_side*e*out
            c,side=out,next_side
        stages.append((c,n,side))
    head=round_channels(1280,width)
    params+=c*head+2*head+head*classes+classes
    macs+=side*side*c*head+head*classes
    return dict(stages=stages,blocks=sum(s[1] for s in stages),parameters=params,macs=macs)


def make_block(cin,cout,expansion=6,kernel=3,seed=5):
    cin,cout,expansion,kernel=map(positive,(cin,cout,expansion,kernel))
    if kernel%2!=1:raise ValueError('odd kernel required')
    rng=np.random.default_rng(seed);e=cin*expansion;r=max(1,int(cin*.25))
    return dict(expand=None if expansion==1 else rng.normal(0,.1,(cin,e)),
                dw=rng.normal(0,.1,(kernel,kernel,e)),project=rng.normal(0,.1,(e,cout)),
                reduce=rng.normal(0,.1,(e,r)),reduce_bias=np.zeros(r),
                excite=rng.normal(0,.1,(r,e)),excite_bias=np.zeros(e))


def se(x,reduce,reduce_bias,excite,excite_bias):
    x=image(x);pooled=x.mean(axis=(0,1))
    hidden=swish(pooled@reduce+reduce_bias)
    return x*sigmoid(hidden@excite+excite_bias)


def mbconv(x,weights,stride=1):
    x=image(x);z=x
    if weights['expand'] is not None:
        z=swish(pointwise(z,weights['expand'])/np.sqrt(1+1e-3))
    z=swish(depthwise(z,weights['dw'],stride)/np.sqrt(1+1e-3))
    z=se(z,weights['reduce'],weights['reduce_bias'],weights['excite'],weights['excite_bias'])
    y=pointwise(z,weights['project'])/np.sqrt(1+1e-3)
    return x+y if stride==1 and x.shape[2]==y.shape[2] else y


if __name__=='__main__':
    for name,args in [('B0',(1.,1.,224)),('B1',(1.,1.1,240)),('B2',(1.1,1.2,260))]:
        p=plan(*args);print(name,{k:p[k] for k in ('blocks','parameters','macs')})
    print('continuous phi=1 cost factor:',round(1.2*1.1**2*1.15**2,6))
    x=np.arange(5*5*4,dtype=float).reshape(5,5,4)/100
    w=make_block(4,4,2);print('small block shape:',mbconv(x,w).shape)
    print('SE width:',w['reduce'].shape[1])
