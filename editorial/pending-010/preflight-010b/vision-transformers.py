"""Original small ViT forward pass: HWC images, pre-LN, no dropout/training."""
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


def attention(x,block):
    x=finite(x,2);n,width=x.shape;heads=positive(block['heads'])
    if width%heads:raise ValueError('width must divide into equal heads')
    qkv=(x@block['qkv']+block['qkv_bias']).reshape(n,3,heads,width//heads)
    q,k,v=qkv.transpose(1,2,0,3)
    weights=softmax((q@k.transpose(0,2,1))/np.sqrt(width//heads))
    y=(weights@v).transpose(1,0,2).reshape(n,width)
    return y@block['projection']+block['projection_bias'],weights


def encoder(x,blocks,final_norm):
    weights=[]
    for block in blocks:
        delta,a=attention(layer_norm(x,block['norm1']),block);x=x+delta;weights.append(a)
        y=layer_norm(x,block['norm2'])
        x=x+gelu(y@block['first']+block['first_bias'])@block['second']+block['second_bias']
    return layer_norm(x,final_norm),weights


def make_model(shape=(8,8,3),patch=2,width=8,heads=2,depth=2,hidden=16,classes=3,seed=11):
    shape=tuple(positive(x) for x in shape);patch,width,heads,depth,hidden,classes=map(positive,(patch,width,heads,depth,hidden,classes))
    if len(shape)!=3 or shape[0]%patch or shape[1]%patch:raise ValueError('invalid image/patch shape')
    if width%heads:raise ValueError('width must divide into equal heads')
    rng=np.random.default_rng(seed);n=shape[0]*shape[1]//patch**2
    return dict(shape=shape,patch=patch,embedding=rng.normal(0,.1,(patch*patch*shape[2],width)),
                embedding_bias=np.zeros(width),cls=np.zeros((1,width)),
                positions=rng.normal(0,.02,(n+1,width)),
                blocks=[make_block(width,heads,hidden,rng) for _ in range(depth)],
                final_norm=norm_params(width),head=rng.normal(0,.1,(width,classes)),head_bias=np.zeros(classes))


def encode_patches(patches,model,positions=None):
    patches=finite(patches,2);x=patches@model['embedding']+model['embedding_bias']
    x=np.concatenate((model['cls'],x),axis=0)
    pos=model['positions'] if positions is None else finite(positions,2)
    if pos.shape!=x.shape:raise ValueError('position table does not match the token sequence')
    x,weights=encoder(x+pos,model['blocks'],model['final_norm'])
    logits=x[0]@model['head']+model['head_bias']
    return dict(logits=logits,probabilities=softmax(logits),tokens=x,attention=weights)


def forward(x,model):
    x=finite(x,3)
    if x.shape!=model['shape']:raise ValueError('image shape differs from the configured model')
    return encode_patches(patchify(x,model['patch']),model)


if __name__=='__main__':
    x=np.arange(192.,dtype=float).reshape(8,8,3)/192
    model=make_model();result=forward(x,model)
    print('patches / tokens:',patchify(x,2).shape,result['tokens'].shape)
    print('probabilities:',np.round(result['probabilities'],6).tolist())
    patches=patchify(x,2);order=np.arange(len(patches))[::-1];zero=np.zeros_like(model['positions'])
    a=encode_patches(patches,model,zero)['logits'];b=encode_patches(patches[order],model,zero)['logits']
    print('no-position permutation gap:',round(float(np.max(np.abs(a-b))),12))
    print('attention score entries per head, 224/16 and 448/16:',197**2,785**2)
