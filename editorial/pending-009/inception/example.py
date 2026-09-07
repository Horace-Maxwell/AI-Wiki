import numpy as np

def conv_same(image,weights,bias):
    a,w,b=np.asarray(image,dtype=float),np.asarray(weights,dtype=float),np.asarray(bias,dtype=float)
    if a.ndim!=3 or w.ndim!=4 or w.shape[2]!=w.shape[3] or w.shape[2]%2!=1 or a.shape[2]!=w.shape[1] or b.shape!=(w.shape[0],):
        raise ValueError('need HWC image, square odd OIKK kernel and O bias')
    if min(a.shape)<1 or min(w.shape)<1 or not all(np.isfinite(v).all() for v in (a,w,b)):
        raise ValueError('finite nonempty arrays required')
    radius=w.shape[2]//2
    padded=np.pad(a,((radius,radius),(radius,radius),(0,0)))
    windows=np.lib.stride_tricks.sliding_window_view(padded,w.shape[2:],axis=(0,1))
    return np.einsum('hwcij,ocij->hwo',windows,w)+b

def pool_same(image):
    a=np.asarray(image,dtype=float)
    if a.ndim!=3 or min(a.shape)<1 or not np.isfinite(a).all():
        raise ValueError('finite nonempty HWC input required')
    padded=np.pad(a,((1,1),(1,1),(0,0)),constant_values=-np.inf)
    return np.lib.stride_tricks.sliding_window_view(padded,(3,3),axis=(0,1)).max(axis=(-1,-2))

def init_module(incoming=8,widths=(2,3,4,2,3,2),seed=7):
    if type(incoming) is not int or incoming<1 or len(widths)!=6 or any(type(n) is not int or n<1 for n in widths):
        raise ValueError('need positive input width and six positive output/reduction widths')
    c1,r3,c3,r5,c5,cp=widths;rng=np.random.default_rng(seed)
    def layer(cin,cout,k):
        return (rng.normal(size=(cout,cin,k,k))*np.sqrt(2/(cin*k*k)),np.zeros(cout))
    return dict(one=layer(incoming,c1,1),reduce3=layer(incoming,r3,1),three=layer(r3,c3,3),
                reduce5=layer(incoming,r5,1),five=layer(r5,c5,5),poolproj=layer(incoming,cp,1))

def forward(image,module):
    def apply(a,name):return np.maximum(conv_same(a,*module[name]),0)
    branches=[apply(image,'one'),apply(apply(image,'reduce3'),'three'),
              apply(apply(image,'reduce5'),'five'),apply(pool_same(image),'poolproj')]
    return np.concatenate(branches,axis=2),branches

def counts(module,height,width):
    if any(type(n) is not int or n<1 for n in (height,width)):
        raise ValueError('positive spatial dimensions required')
    weights=sum(w.size for w,b in module.values())
    parameters=weights+sum(b.size for w,b in module.values())
    return parameters,height*width*weights

if __name__=='__main__':
    model=init_module();a=np.random.default_rng(4).normal(size=(9,9,8))
    out,branches=forward(a,model)
    print('branch shapes:',[b.shape for b in branches]);print('concatenated:',out.shape)
    print('parameters and convolution MACs:',counts(model,9,9))
    print('5x5 weights, direct versus reduction:',8*4*25,8*2+2*4*25)
    full=init_module(192,(64,96,128,16,32,32))
    print('3a-shaped module parameters and MACs:',counts(full,28,28))
