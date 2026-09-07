"""Original two-stage Swin teaching forward; strict grid sizes, no training.
Uses exact exclusion masks rather than the pinned implementation's finite -100.
"""
import math
import numpy as np


def positive(n):
    if isinstance(n,(bool,np.bool_)) or not isinstance(n,(int,np.integer)) or n<1:
        raise ValueError('expected a positive integer')
    return int(n)


def finite(x,ndim):
    x=np.asarray(x,dtype=float)
    if x.ndim!=ndim or min(x.shape)<1 or not np.isfinite(x).all():
        raise ValueError('expected finite nonempty tensor of the specified rank')
    return x


def patchify(x,patch):
    x=finite(x,3);p=positive(patch);h,w,c=x.shape
    if h%p or w%p:raise ValueError('image sides must be divisible by patch size')
    return x.reshape(h//p,p,w//p,p,c).transpose(0,2,1,3,4).reshape(-1,p*p*c)


def norm_params(width):
    width=positive(width)
    return (np.ones(width),np.zeros(width))


def layer_norm(x,params,eps=1e-5):
    x=np.asarray(x,dtype=float);gamma,beta=map(np.asarray,params)
    if x.ndim<2 or x.shape[-1]<1 or not np.isfinite(x).all():raise ValueError('invalid normalization input')
    if gamma.shape!=(x.shape[-1],) or beta.shape!=gamma.shape or eps<=0 or not np.isfinite(eps):
        raise ValueError('normalization shape or epsilon mismatch')
    if not np.isfinite(gamma).all() or not np.isfinite(beta).all():raise ValueError('invalid normalization parameters')
    centered=x-x.mean(axis=-1,keepdims=True)
    return centered/np.sqrt((centered*centered).mean(axis=-1,keepdims=True)+eps)*gamma+beta


def softmax(x):
    x=np.asarray(x,dtype=float)
    if x.ndim<1 or x.shape[-1]<1 or not np.isfinite(x).all():raise ValueError('invalid logits')
    z=np.exp(x-x.max(axis=-1,keepdims=True))
    return z/z.sum(axis=-1,keepdims=True)


def gelu(x):
    x=np.asarray(x,dtype=float)
    return .5*x*(1+np.vectorize(math.erf,otypes=[float])(x/np.sqrt(2)))


def make_block(width,heads,hidden,rng):
    width,heads,hidden=map(positive,(width,heads,hidden))
    if width%heads:raise ValueError('width must divide into equal heads')
    matrix=lambda a,b:rng.normal(0,.1,(a,b))
    return dict(qkv=matrix(width,3*width),qkv_bias=np.zeros(3*width),
                projection=matrix(width,width),projection_bias=np.zeros(width),
                first=matrix(width,hidden),first_bias=np.zeros(hidden),
                second=matrix(hidden,width),second_bias=np.zeros(width),
                norm1=norm_params(width),norm2=norm_params(width),heads=heads)



def settings(h,w,window,shift):
    h,w,window=map(positive,(h,w,window))
    if isinstance(shift,(bool,np.bool_)) or not isinstance(shift,(int,np.integer)) or not 0<=shift<window:
        raise ValueError('shift must be an integer in [0, window)')
    if min(h,w)<window or h%window or w%window:
        raise ValueError('grid must be divisible by the fixed window; no implicit padding')
    return window,0 if min(h,w)==window else int(shift)


def partition(x,window):
    x=finite(x,3);h,w,c=x.shape;window,_=settings(h,w,window,0)
    return x.reshape(h//window,window,w//window,window,c).transpose(0,2,1,3,4).reshape(-1,window*window,c)


def reverse(windows,h,w,window):
    windows=finite(windows,3);window,_=settings(h,w,window,0)
    if windows.shape[:2]!=(h//window*(w//window),window*window):raise ValueError('window shape mismatch')
    c=windows.shape[-1]
    return windows.reshape(h//window,w//window,window,window,c).transpose(0,2,1,3,4).reshape(h,w,c)


def shifted_mask(h,w,window,shift):
    window,shift=settings(h,w,window,shift)
    rows,cols=np.indices((h,w))
    # Labels are non-periodic window coordinates in the ORIGINAL image grid.
    groups=np.stack(((rows-shift)//window,(cols-shift)//window),axis=-1)
    packed=partition(np.roll(groups,(-shift,-shift),axis=(0,1)),window)
    return (packed[:,:,None,:]==packed[:,None,:,:]).all(axis=-1)


def relative_index(window):
    window=positive(window);coords=np.indices((window,window)).reshape(2,-1).T
    offsets=coords[:,None,:]-coords[None,:,:]+window-1
    return offsets[:,:,0]*(2*window-1)+offsets[:,:,1]


def masked_softmax(scores,allowed):
    scores=np.asarray(scores,dtype=float);allowed=np.asarray(allowed,dtype=bool)
    if not np.isfinite(scores).all():raise ValueError('nonfinite attention scores')
    allowed=np.broadcast_to(allowed,scores.shape)
    if not allowed.any(axis=-1).all():raise ValueError('every query needs at least one allowed key')
    z=np.where(allowed,scores,-np.inf);z=np.exp(z-z.max(axis=-1,keepdims=True))
    return z/z.sum(axis=-1,keepdims=True)


def make_window_block(width,heads,hidden,window,rng):
    block=make_block(width,heads,hidden,rng);window=positive(window)
    block.update(window=window,relative_bias=rng.normal(0,.02,((2*window-1)**2,heads)))
    return block


def window_attention(x,block,shift=0):
    x=finite(x,3);h,w,c=x.shape;heads=positive(block['heads']);window,shift=settings(h,w,block['window'],shift)
    if c%heads:raise ValueError('width must divide into equal heads')
    tokens=partition(np.roll(x,(-shift,-shift),axis=(0,1)),window);nw,n,_=tokens.shape
    qkv=(tokens@block['qkv']+block['qkv_bias']).reshape(nw,n,3,heads,c//heads)
    q,k,v=qkv.transpose(2,0,3,1,4)
    bias=block['relative_bias'][relative_index(window)].transpose(2,0,1)
    scores=q@k.transpose(0,1,3,2)/np.sqrt(c//heads)+bias[None]
    weights=masked_softmax(scores,shifted_mask(h,w,window,shift)[:,None])
    out=(weights@v).transpose(0,2,1,3).reshape(nw,n,c)
    out=out@block['projection']+block['projection_bias']
    return np.roll(reverse(out,h,w,window),(shift,shift),axis=(0,1)),weights


def swin_block(x,block,shift=0):
    x=finite(x,3)
    delta,weights=window_attention(layer_norm(x,block['norm1']),block,shift)
    x=x+delta;y=layer_norm(x,block['norm2'])
    return x+gelu(y@block['first']+block['first_bias'])@block['second']+block['second_bias'],weights


def merge(x,projection,norm):
    x=finite(x,3);h,w,c=x.shape
    if h%2 or w%2:raise ValueError('patch merging requires even grid sides')
    if np.asarray(projection).shape!=(4*c,2*c):raise ValueError('merge projection must map 4C to 2C')
    grouped=np.concatenate((x[0::2,0::2],x[1::2,0::2],x[0::2,1::2],x[1::2,1::2]),axis=-1)
    return layer_norm(grouped,norm)@projection


def tiny_swin(x,seed=13):
    x=finite(x,3)
    if x.shape!=(16,16,3):raise ValueError('this complete teaching model expects a 16 by 16 RGB image')
    rng=np.random.default_rng(seed)
    z=(patchify(x,2)@rng.normal(0,.1,(12,4))).reshape(8,8,4)
    z=layer_norm(z,norm_params(4));shapes=[z.shape]
    for shift in (0,2):
        z,_=swin_block(z,make_window_block(4,2,8,4,rng),shift)
    z=merge(z,rng.normal(0,.1,(16,8)),norm_params(16));shapes.append(z.shape)
    for shift in (0,2):
        z,_=swin_block(z,make_window_block(8,2,16,4,rng),shift)
    pooled=layer_norm(z,norm_params(8)).mean(axis=(0,1))
    probabilities=softmax(pooled@rng.normal(0,.1,(8,3)))
    return shapes,probabilities


if __name__=='__main__':
    x=np.arange(768.,dtype=float).reshape(16,16,3)/768
    shapes,probs=tiny_swin(x)
    print('stage grids:',shapes)
    print('probabilities:',np.round(probs,6).tolist())
    allowed=shifted_mask(8,8,4,2)
    print('allowed entries after shift:',int(allowed.sum()),'of',allowed.size)
    print('global/window attention MACs, grid8 width8 window4:',4*64*8**2+2*64**2*8,4*64*8**2+2*16*64*8)
