"""Original NumPy point-set teaching models; not a PointNet benchmark replica.

Known conventions: nonempty finite sets, channelwise max (ties share gradient),
FPS starts at input index zero, capped open-ball queries keep input order,
kNN excludes self and breaks distance ties by input index. Dense neighborhoods.
"""
import json
import numpy as np


def cloud(value, dim=None):
    x=np.asarray(value,dtype=float)
    if x.ndim!=2 or not len(x) or not x.shape[1] or not np.isfinite(x).all():
        raise ValueError('A nonempty finite N by D cloud is required')
    if dim is not None and x.shape[1]!=dim:raise ValueError('Wrong feature dimension')
    return x


def count(value,maximum):
    if isinstance(value,(bool,np.bool_)) or not isinstance(value,(int,np.integer)) or not 1<=value<=maximum:
        raise ValueError('Count must be an integer in the available range')
    return int(value)


def normalize(x):
    x=cloud(x,3);center=x.mean(axis=0);y=x-center;scale=np.linalg.norm(y,axis=1).max()
    if scale<1e-12:raise ValueError('A coincident cloud has no geometric scale')
    return y/scale,center,scale


def voxel_centroids(x,size):
    x=cloud(x,3)
    if not np.isfinite(size) or size<=0:raise ValueError('Positive finite voxel size required')
    cells=np.floor(x/size)
    if np.max(np.abs(cells))>=2**52:raise ValueError('Voxel indices exceed reliable float precision')
    keys,inverse=np.unique(cells.astype(np.int64),axis=0,return_inverse=True)
    return keys,np.array([x[inverse==i].mean(axis=0) for i in range(len(keys))])


def normal_pca(x):
    x=cloud(x,3)
    if len(x)<3:raise ValueError('At least three neighbors required')
    y=x-x.mean(axis=0);values,vectors=np.linalg.eigh(y.T@y/len(x))
    if values[1]<=1e-12*max(values[2],1e-30):raise ValueError('Collinear or coincident neighborhood')
    # Sign is intrinsically ambiguous; eigenvalue gap reports stability.
    return vectors[:,0],values,float((values[1]-values[0])/max(values[2],1e-30))


def fps(x,m):
    x=cloud(x);m=count(m,len(x));selected=[];distance=np.full(len(x),np.inf)
    current=0
    for _ in range(m):
        selected.append(current)
        distance=np.minimum(distance,np.sum((x-x[current])**2,axis=1))
        # Unlike the upstream GPU kernel, ensure distinct indices on duplicates.
        distance[selected]=-np.inf
        current=int(np.argmax(distance))
    return np.array(selected)


def ball_query(x,centers,radius,cap):
    x=cloud(x);centers=cloud(centers,x.shape[1]);cap=count(cap,len(x))
    if not np.isfinite(radius) or radius<=0:raise ValueError('Positive finite radius required')
    groups=[]
    for c in centers:
        hits=np.flatnonzero(np.linalg.norm(x-c,axis=1)<radius)[:cap]
        groups.append(hits)  # Empty groups stay empty; no uninitialized padded indices.
    return groups


def knn(x,k):
    x=cloud(x);k=count(k,len(x)-1)
    distance=np.sum((x[:,None]-x[None,:])**2,axis=2)
    np.fill_diagonal(distance,np.inf)
    return np.argsort(distance,axis=1,kind='stable')[:,:k]


def max_pool(h):
    h=cloud(h);g=h.max(axis=0);mask=h==g
    return g,mask/mask.sum(axis=0)


def orthogonal_penalty(a,weight=.01):
    a=cloud(a)
    if a.shape[0]!=a.shape[1] or not np.isfinite(weight) or weight<0:
        raise ValueError('Square transform and nonnegative finite weight required')
    error=a@a.T-np.eye(len(a))
    return float(weight*np.sum(error**2)),4*weight*error@a


def edgeconv(x,weight,bias,k,adjacency=None):
    """One tanh EdgeConv; optional fixed graph for piecewise derivative checks."""
    x=cloud(x);w=cloud(weight);b=np.asarray(bias,dtype=float)
    if w.shape[0]!=2*x.shape[1] or b.shape!=(w.shape[1],) or not np.isfinite(b).all():
        raise ValueError('Edge MLP dimensions must agree')
    k=count(k,len(x)-1)
    neighbors=knn(x,k) if adjacency is None else np.asarray(adjacency)
    if neighbors.shape!=(len(x),k) or not np.issubdtype(neighbors.dtype,np.integer) or np.any(neighbors<0) or np.any(neighbors>=len(x)):
        raise ValueError('Valid neighbor indices required')
    center=np.broadcast_to(x[:,None],(len(x),k,x.shape[1]))
    features=np.concatenate([center,x[neighbors]-center],axis=2)
    hidden=np.tanh(features@w+b);out=hidden.max(axis=1)
    mask=hidden==out[:,None];pool=mask/mask.sum(axis=1,keepdims=True)
    return out,(x,w,neighbors,features,hidden,pool)


def edge_backward(upstream,cache):
    x,w,neighbors,features,hidden,pool=cache
    upstream=cloud(upstream,hidden.shape[-1])
    if len(upstream)!=len(x):raise ValueError('One upstream row per center required')
    dz=upstream[:,None]*pool*(1-hidden**2)
    dw=np.einsum('nkd,nkh->dh',features,dz);db=dz.sum(axis=(0,1));df=dz@w.T
    d=x.shape[1];dx=(df[:,:,:d]-df[:,:,d:]).sum(axis=1)
    np.add.at(dx,neighbors.reshape(-1),df[:,:,d:].reshape(-1,d))
    return dx,dw,db


def init_model(hidden=12,seed=13):
    hidden=count(hidden,1024);rng=np.random.default_rng(seed)
    return {'w':rng.normal(0,.5,(3,hidden)),'b':np.zeros(hidden),
            'c':rng.normal(0,.2,(hidden,2)),'d':np.zeros(2),
            's':rng.normal(0,.2,(2*hidden,2)),'t':np.zeros(2)}


def predict(x,p):
    x=cloud(x,3)
    if set(p)!={'w','b','c','d','s','t'} or np.ndim(p['b'])!=1:
        raise ValueError('All six model parameter arrays are required')
    shapes={'w':(3,len(p['b'])),'b':(len(p['b']),),'c':(len(p['b']),2),'d':(2,),
            's':(2*len(p['b']),2),'t':(2,)}
    if not len(p['b']) or set(p)!=set(shapes) or any(np.shape(p[key])!=shape or not np.isfinite(p[key]).all() for key,shape in shapes.items()):
        raise ValueError('Finite model parameters with matching shapes required')
    h=np.tanh(x@p['w']+p['b']);g,pool=max_pool(h)
    combined=np.c_[h,np.broadcast_to(g,h.shape)]
    return g@p['c']+p['d'],combined@p['s']+p['t'],(x,h,g,pool,combined)


def cross_entropy(logits,labels):
    logits=cloud(logits);labels=np.asarray(labels)
    if labels.shape!=(len(logits),) or not np.issubdtype(labels.dtype,np.integer) or np.any(labels<0) or np.any(labels>=logits.shape[1]):
        raise ValueError('One valid integer class per row required')
    shifted=logits-logits.max(axis=1,keepdims=True);logz=np.log(np.exp(shifted).sum(axis=1))
    loss=np.mean(logz-shifted[np.arange(len(labels)),labels])
    derivative=np.exp(shifted-logz[:,None]);derivative[np.arange(len(labels)),labels]-=1
    return float(loss),derivative/len(labels)


def loss_grad(x,label,parts,p,seg_weight=.25):
    if not np.isfinite(seg_weight) or seg_weight<0:raise ValueError('Nonnegative finite segmentation weight required')
    cls,seg,(x,h,g,pool,combined)=predict(x,p)
    lc,dc=cross_entropy(cls[None],np.asarray([label]));ls,ds=cross_entropy(seg,parts)
    dc=dc[0];ds*=seg_weight
    grad={'c':np.outer(g,dc),'d':dc,'s':combined.T@ds,'t':ds.sum(axis=0)}
    dz=ds@p['s'].T;hidden=h.shape[1]
    dg=dc@p['c'].T+dz[:,hidden:].sum(axis=0)
    dh=dz[:,:hidden]+pool*dg;da=dh*(1-h*h)
    grad.update(w=x.T@da,b=da.sum(axis=0))
    return lc+seg_weight*ls,grad,da@p['w'].T


def dataset(objects,seed):
    objects=count(objects,10000);rng=np.random.default_rng(seed);result=[]
    for i in range(objects):
        label=i%2;x=rng.normal(size=(24,3));x/=np.linalg.norm(x,axis=1,keepdims=True)
        if label:x*=np.array([2.4,.6,.6])
        x,_,_=normalize(x);parts=(x[:,2]>0).astype(int)
        result.append((x,label,parts))
    return result


def train(data,steps=120,rate=.15):
    steps=count(steps,10000)
    if not data or not np.isfinite(rate) or rate<=0:raise ValueError('Nonempty data and positive finite rate required')
    p=init_model();history=[]
    for _ in range(steps):
        total=0.;grad={k:np.zeros_like(v) for k,v in p.items()}
        for x,label,parts in data:
            loss,d,_=loss_grad(x,label,parts,p);total+=loss
            for key in p:grad[key]+=d[key]/len(data)
        history.append(total/len(data))
        for key in p:p[key]-=rate*grad[key]
    return p,history


def evaluate(data,p):
    obj=[];parts=[];baseline=[]
    for x,label,truth in data:
        a,b,_=predict(x,p);obj.append(int(a.argmax())==label);parts.extend(b.argmax(axis=1)==truth)
        # Deliberately simple known orientation baseline, not fitted on test objects.
        ratio=np.var(x[:,0])/np.mean(np.var(x[:,1:],axis=0))
        baseline.append(int(ratio>2)==label)
    return {'object_accuracy':float(np.mean(obj)),'part_accuracy':float(np.mean(parts)),
            'axis_variance_baseline_accuracy':float(np.mean(baseline))}


def demo():
    train_set=dataset(24,17);test_set=dataset(16,29);p,history=train(train_set)
    x,label,parts=test_set[0];permutation=np.random.default_rng(1).permutation(len(x))
    a,b,_=predict(x,p);ap,bp,_=predict(x[permutation],p)
    critical=np.unique(np.argmax(np.tanh(x@p['w']+p['b']),axis=0))
    reduced=predict(x[critical],p)[0]
    return {'train_objects':len(train_set),'test_objects':len(test_set),'points_per_object':len(x),
            'initial_train_loss':history[0],'final_train_loss':float(np.mean([loss_grad(*item,p)[0] for item in train_set])),
            'test':evaluate(test_set,p),'critical_points_on_first_test_object':len(critical),
            'critical_subset_classification_error':float(np.max(np.abs(a-reduced))),
            'permutation_classification_error':float(np.max(np.abs(a-ap))),
            'permutation_segmentation_error':float(np.max(np.abs(b[permutation]-bp))),
            'training_losses':history}


if __name__=='__main__':print(json.dumps(demo(),indent=2))
