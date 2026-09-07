"""Original reduced valid-convolution U-Net forward; no training or pretrained weights."""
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
    x=image_array(image);h,w,c=x.shape
    if h%2 or w%2:raise ValueError('even spatial sizes required before pooling')
    return x.reshape(h//2,2,w//2,2,c).max(axis=(1,3))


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
    x=image_array(image);skips=[];trace=[]
    def pair(value,layers):
        for kernel,bias in layers:value=np.maximum(conv_valid(value,kernel,bias),0)
        return value
    for layers in parameters['down']:
        x=pair(x,layers);skips.append(x);trace.append(('skip',list(x.shape)));x=pool2(x)
    x=pair(x,parameters['bottleneck']);trace.append(('bottleneck',list(x.shape)))
    if len(parameters['up'])!=len(skips):raise ValueError('one expansive stage per skip required')
    for stage,skip in zip(parameters['up'],reversed(skips)):
        x=upconv2(x,*stage['up']);cropped=crop_to(skip,list(x.shape[:2]))
        trace.append(('upsampled',list(x.shape)));trace.append(('cropped',list(cropped.shape)))
        x=pair(np.concatenate([cropped,x],axis=-1),stage['pair']);trace.append(('decoded',list(x.shape)))
    logits=conv_valid(x,*parameters['head']);trace.append(('logits',list(logits.shape)))
    return logits,trace


if __name__=='__main__':
    image=np.random.default_rng(3).normal(size=(64,64,1));parameters=make_parameters()
    logits,trace=forward(image,parameters)
    shifted=logits-logits.max(axis=-1,keepdims=True);p=np.exp(shifted);p/=p.sum(axis=-1,keepdims=True)
    for name,shape in trace:print(name,shape)
    print('first-pixel probabilities:',np.round(p[0,0],6).tolist())
