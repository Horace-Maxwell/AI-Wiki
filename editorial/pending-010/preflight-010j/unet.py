"""Original reduced valid-convolution U-Net, boundary weights and full backward pass."""
import numpy as np


def image_array(value):
    x=np.asarray(value,float)
    if x.ndim!=3 or min(x.shape)<1 or not np.isfinite(x).all():
        raise ValueError('finite nonempty HWC array required')
    return x


def conv_valid(image,kernel,bias=None,stride=1):
    x=image_array(image);k=np.asarray(kernel,float)
    if k.ndim!=4 or min(k.shape)<1 or k.shape[2]!=x.shape[2] or not np.isfinite(k).all():
        raise ValueError('finite kh,kw,input,output kernel required')
    if type(stride) is not int or stride<1 or x.shape[0]<k.shape[0] or x.shape[1]<k.shape[1]:
        raise ValueError('positive stride and sufficient input required')
    b=np.zeros(k.shape[3]) if bias is None else np.asarray(bias,float)
    if b.shape!=(k.shape[3],) or not np.isfinite(b).all():raise ValueError('output-channel bias required')
    h=(x.shape[0]-k.shape[0])//stride+1;w=(x.shape[1]-k.shape[1])//stride+1
    result=np.broadcast_to(b,(h,w,len(b))).copy()
    for dy in range(k.shape[0]):
        for dx in range(k.shape[1]):result+=x[dy:dy+h*stride:stride,dx:dx+w*stride:stride] @ k[dy,dx]
    return result


def pool2(image):
    return pool_forward(image)[0]


def pool_forward(image):
    x=image_array(image);h,w,c=x.shape
    if h%2 or w%2:raise ValueError('even spatial sizes required before pooling')
    patches=x.reshape(h//2,2,w//2,2,c).transpose(0,2,4,1,3).reshape(h//2,w//2,c,4)
    chosen=patches.argmax(axis=-1)
    return np.take_along_axis(patches,chosen[...,None],axis=-1)[...,0],(x.shape,chosen)


def pool_backward(gradient,cache):
    shape,chosen=cache;g=image_array(gradient)
    if g.shape!=chosen.shape:raise ValueError('pooled gradient shape mismatch')
    result=np.zeros(shape)
    for dy in range(2):
        for dx in range(2):result[dy::2,dx::2]=g*(chosen==2*dy+dx)
    return result


def upconv2(image,kernel,bias=None):
    """2x2 kernel, stride2, zero padding: scatter input channels to output channels."""
    x=image_array(image);k=np.asarray(kernel,float)
    if k.ndim!=4 or k.shape[:3]!=(2,2,x.shape[2]) or k.shape[3]<1 or not np.isfinite(k).all():
        raise ValueError('finite2x2,input,output kernel required')
    b=np.zeros(k.shape[3]) if bias is None else np.asarray(bias,float)
    if b.shape!=(k.shape[3],) or not np.isfinite(b).all():raise ValueError('output-channel bias required')
    out=np.broadcast_to(b,(2*x.shape[0],2*x.shape[1],len(b))).copy()
    for dy in range(2):
        for dx in range(2):out[dy::2,dx::2]+=x @ k[dy,dx]
    return out


def crop_to(image,shape):
    x=image_array(image)
    if len(shape)!=2 or any(type(n) is not int or n<1 for n in shape):raise ValueError('positive target height/width required')
    difference=[x.shape[i]-shape[i] for i in range(2)]
    if any(d<0 or d%2 for d in difference):raise ValueError('symmetric integer center crop required')
    y,z=(d//2 for d in difference)
    return x[y:y+shape[0],z:z+shape[1]]


def conv_backward(image,kernel,gradient):
    """Valid stride1 convolution gradients; the model uses this stride in its blocks."""
    x=image_array(image);g=image_array(gradient);k=np.asarray(kernel,float)
    if g.shape!=(x.shape[0]-k.shape[0]+1,x.shape[1]-k.shape[1]+1,k.shape[3]):
        raise ValueError('valid convolution gradient shape mismatch')
    h,w=g.shape[:2];dx=np.zeros_like(x);dk=np.zeros_like(k)
    for iy in range(k.shape[0]):
        for ix in range(k.shape[1]):
            patch=x[iy:iy+h,ix:ix+w]
            dk[iy,ix]=np.einsum('hwc,hwf->cf',patch,g)
            dx[iy:iy+h,ix:ix+w]+=g @ k[iy,ix].T
    return dx,(dk,g.sum(axis=(0,1)))


def upconv_backward(image,kernel,gradient):
    x=image_array(image);g=image_array(gradient);k=np.asarray(kernel,float)
    if k.shape[:3]!=(2,2,x.shape[2]) or g.shape!=(2*x.shape[0],2*x.shape[1],k.shape[3]):
        raise ValueError('up-convolution gradient shape mismatch')
    dx=np.zeros_like(x);dk=np.zeros_like(k)
    for iy in range(2):
        for ix in range(2):
            part=g[iy::2,ix::2]
            dx+=part @ k[iy,ix].T
            dk[iy,ix]=np.einsum('hwc,hwf->cf',x,part)
    return dx,(dk,g.sum(axis=(0,1)))


def pair_forward(value,layers):
    cache=[]
    for kernel,bias in layers:
        activation=conv_valid(value,kernel,bias)
        cache.append((value,activation));value=np.maximum(activation,0)
    return value,cache


def pair_backward(gradient,layers,cache):
    grads=[None]*len(layers)
    for i in reversed(range(len(layers))):
        x,activation=cache[i]
        gradient,grads[i]=conv_backward(x,layers[i][0],gradient*(activation>0))
    return gradient,grads


def make_parameters(channels=1,base=2,levels=2,classes=2,seed=7):
    if any(type(n) is not int or n<1 for n in [channels,base,levels,classes]) or classes<2:
        raise ValueError('positive widths/levels and at least two classes required')
    rng=np.random.default_rng(seed)
    def layer(a,b,size=3):return rng.normal(0,np.sqrt(2/(size*size*a)),(size,size,a,b)),np.zeros(b)
    def pair(a,b):return [layer(a,b),layer(b,b)]
    down=[];width=channels
    for level in range(levels):
        next_width=base*2**level;down.append(pair(width,next_width));width=next_width
    bottleneck=pair(width,2*width);width*=2
    up=[]
    for level in reversed(range(levels)):
        next_width=base*2**level
        up.append({'up':(rng.normal(0,1/np.sqrt(width),(2,2,width,next_width)),np.zeros(next_width)),
                   'pair':pair(2*next_width,next_width)})
        width=next_width
    return {'down':down,'bottleneck':bottleneck,'up':up,'head':layer(width,classes,1)}


def forward(image,parameters):
    x=image_array(image);skips=[];trace=[];cache={'down':[],'up':[]}
    for layers in parameters['down']:
        x,block_cache=pair_forward(x,layers);skips.append(x);trace.append(('skip',list(x.shape)))
        x,pool_cache=pool_forward(x);cache['down'].append((block_cache,pool_cache))
    x,cache['bottleneck']=pair_forward(x,parameters['bottleneck']);trace.append(('bottleneck',list(x.shape)))
    if len(parameters['up'])!=len(skips):raise ValueError('one expansive stage per skip required')
    for stage,skip in zip(parameters['up'],reversed(skips)):
        up_input=x;x=upconv2(x,*stage['up']);cropped=crop_to(skip,list(x.shape[:2]))
        trace.append(('upsampled',list(x.shape)));trace.append(('cropped',list(cropped.shape)))
        x,block_cache=pair_forward(np.concatenate([cropped,x],axis=-1),stage['pair'])
        cache['up'].append((up_input,skip.shape,cropped.shape,block_cache));trace.append(('decoded',list(x.shape)))
    cache['head_input']=x
    logits=conv_valid(x,*parameters['head']);trace.append(('logits',list(logits.shape)))
    return logits,trace,cache


def backward(parameters,cache,logit_gradient):
    gradient,head=conv_backward(cache['head_input'],parameters['head'][0],logit_gradient)
    stages=len(parameters['up']);up_grads=[None]*stages;skip_grads=[None]*stages
    for i in reversed(range(stages)):
        stage=parameters['up'][i];up_input,skip_shape,crop_shape,block_cache=cache['up'][i]
        gradient,pair_grad=pair_backward(gradient,stage['pair'],block_cache)
        cut=crop_shape[2];crop_gradient=gradient[...,:cut]
        skip_gradient=np.zeros(skip_shape)
        y=(skip_shape[0]-crop_shape[0])//2;x=(skip_shape[1]-crop_shape[1])//2
        skip_gradient[y:y+crop_shape[0],x:x+crop_shape[1]]=crop_gradient
        skip_grads[stages-1-i]=skip_gradient
        gradient,up_grad=upconv_backward(up_input,stage['up'][0],gradient[...,cut:])
        up_grads[i]={'up':up_grad,'pair':pair_grad}
    gradient,bottleneck=pair_backward(gradient,parameters['bottleneck'],cache['bottleneck'])
    down_grads=[None]*stages
    for i in reversed(range(stages)):
        block_cache,pool_cache=cache['down'][i]
        gradient=pool_backward(gradient,pool_cache)+skip_grads[i]
        gradient,down_grads[i]=pair_backward(gradient,parameters['down'][i],block_cache)
    return {'down':down_grads,'bottleneck':bottleneck,'up':up_grads,'head':head},gradient


def parameter_items(tree,prefix=''):
    if isinstance(tree,np.ndarray):return {prefix:tree}
    pairs=tree.items() if isinstance(tree,dict) else enumerate(tree)
    result={}
    for key,value in pairs:result.update(parameter_items(value,prefix+'/'+str(key)))
    return result


def boundary_weights(instances,base=None,w0=10.,sigma=5.):
    """Distances to different instances' inner four-neighbor boundary pixel centers."""
    ids=np.asarray(instances)
    if ids.ndim!=2 or min(ids.shape)<1 or ids.dtype.kind not in 'iu' or (ids<0).any():
        raise ValueError('nonempty HW nonnegative integer instance IDs required')
    wc=np.ones(ids.shape) if base is None else np.asarray(base,float)
    if wc.shape!=ids.shape or not np.isfinite(wc).all() or (wc<=0).any():
        raise ValueError('positive finite HW base weights required')
    if not np.isfinite(w0) or w0<0 or not np.isfinite(sigma) or sigma<=0:
        raise ValueError('nonnegative w0 and positive sigma required')
    yy,xx=np.indices(ids.shape);first=np.full(ids.shape,np.inf);second=first.copy()
    for label in np.unique(ids[ids>0]):
        mask=ids==label;padded=np.pad(mask,1,constant_values=False)
        interior=mask&padded[:-2,1:-1]&padded[2:,1:-1]&padded[1:-1,:-2]&padded[1:-1,2:]
        distance2=np.full(ids.shape,np.inf)
        for y,x in np.argwhere(mask&~interior):distance2=np.minimum(distance2,(yy-y)**2+(xx-x)**2)
        distance=np.sqrt(distance2)
        second=np.where(distance<first,first,np.minimum(second,distance));first=np.minimum(first,distance)
    # Fewer than two instances: second remains infinity, so the extra term is zero.
    return wc+w0*np.exp(-.5*((first+second)/sigma)**2),first,second


def weighted_ce(logits,labels,weights,reduction='sum'):
    """Minimize negative weighted log likelihood; optional weight-sum mean is local."""
    z=image_array(logits);y=np.asarray(labels);w=np.asarray(weights,float)
    if z.shape[2]<2 or y.shape!=z.shape[:2] or y.dtype.kind not in 'iu' or (y<0).any() or (y>=z.shape[2]).any():
        raise ValueError('valid HW integer class labels required')
    if w.shape!=y.shape or not np.isfinite(w).all() or (w<=0).any():raise ValueError('positive finite pixel weights required')
    if reduction not in ['sum','mean']:raise ValueError('choose sum or mean reduction')
    shifted=z-z.max(axis=-1,keepdims=True);logp=shifted-np.log(np.exp(shifted).sum(axis=-1,keepdims=True))
    probability=np.exp(logp);flat_y=y.ravel().astype(int)
    loss=-np.sum(w.ravel()*logp.reshape(-1,z.shape[2])[np.arange(y.size),flat_y])
    gradient=probability.copy().reshape(-1,z.shape[2]);gradient[np.arange(y.size),flat_y]-=1
    gradient=gradient.reshape(z.shape)*w[...,None]
    denominator=w.sum() if reduction=='mean' else 1.
    return float(loss/denominator),gradient/denominator


if __name__=='__main__':
    instances=np.zeros((64,64),dtype=int);instances[24:38,21:30]=1;instances[24:38,32:41]=2
    image=(.1+.8*(instances>0)+np.random.default_rng(3).normal(0,.05,instances.shape))[...,None]
    parameters=make_parameters();logits,trace,cache=forward(image,parameters)
    weights,_,_=boundary_weights(instances)
    target=crop_to((instances>0)[...,None],list(logits.shape[:2]))[...,0].astype(int)
    local_weights=crop_to(weights[...,None],list(logits.shape[:2]))[...,0]
    summed,_=weighted_ce(logits,target,local_weights)
    before,dz=weighted_ce(logits,target,local_weights,'mean')
    gradients,_=backward(parameters,cache,dz);gradient_items=parameter_items(gradients)
    for name,value in parameter_items(parameters).items():value-=.02*gradient_items[name]
    after=weighted_ce(forward(image,parameters)[0],target,local_weights,'mean')[0]
    for name,shape in trace:print(name,shape)
    print('parameters:',sum(v.size for v in parameter_items(parameters).values()))
    print('target crop:',target.shape,'foreground pixels:',int(target.sum()))
    print('gap weight:',round(float(weights[30,30]),6))
    print('weighted sum loss:',round(summed,6))
    print('weighted mean step:',round(before,6),'->',round(after,6))
