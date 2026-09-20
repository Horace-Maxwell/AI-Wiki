"""Original visual bridge: synthetic objects and a frozen two-token decoder."""
import itertools,json
import numpy as np
MIX=np.array([[.4,1.],[-.8,.2]])

def data():
    records=[];questions=[];targets=[]
    for values in itertools.product([-1.,1.],repeat=4):
        objects=np.array(values).reshape(2,2)
        for index in [0,1]:
            records.append(np.c_[[-1.,1.],objects@MIX]);questions.append([-1.,1.][index]);targets.append(objects[index])
    return np.array(records),np.array(questions),np.array(targets)

def pool(tokens,question,sharpness=2.):
    tokens=np.asarray(tokens,float);question=np.asarray(question,float)
    if tokens.ndim!=3 or tokens.shape[1:]!=(2,3) or question.shape!=(len(tokens),) or not np.isfinite(tokens).all() or not np.isfinite(question).all() or not np.isfinite(sharpness) or not 0<=sharpness<=20:raise ValueError('Invalid scene/question')
    logits=sharpness*question[:,None]*tokens[:,:,0];logits-=logits.max(axis=1,keepdims=True);w=np.exp(logits);w/=w.sum(axis=1,keepdims=True)
    return np.sum(w[:,:,None]*tokens[:,:,1:],axis=1),w

def objective(theta,features,target):
    theta=np.asarray(theta,float);features=np.asarray(features,float);target=np.asarray(target,float)
    if theta.shape!=(2,2) or features.ndim!=2 or features.shape[1]!=2 or target.shape!=features.shape or not len(features) or not np.isfinite(theta).all() or not np.isfinite(features).all() or not np.isin(target,[-1,1]).all():raise ValueError('Invalid bridge or binary-token target')
    logits=4*features@theta;z=-target*logits;loss=np.logaddexp(0,z).mean();sigmoid=np.exp(-np.logaddexp(0,-z));gradient=features.T@(-4*target*sigmoid)/target.size
    return float(loss),gradient,logits

def attention_mask(queries,text,mode):
    if not all(isinstance(n,int) and not isinstance(n,bool) and 1<=n<=16 for n in [queries,text]):raise ValueError('Invalid lengths')
    n=queries+text;m=np.zeros((n,n),bool);m[:queries,:queries]=True
    if mode=='matching':m[:]=True
    elif mode=='contrastive':m[queries:,queries:]=True
    elif mode=='generation':m[queries:,:queries]=True;m[queries:,queries:]=np.tri(text,dtype=bool)
    else:raise ValueError('Unknown objective')
    return m

def masked_token_loss(logits,targets,mask):
    logits=np.asarray(logits,float);targets=np.asarray(targets);mask=np.asarray(mask)
    if logits.ndim!=2 or targets.shape!=(len(logits),) or mask.shape!=targets.shape or mask.dtype!=bool or not mask.any() or targets.dtype.kind not in 'iu' or np.any(targets[mask]<0) or np.any(targets[mask]>=logits.shape[1]) or not np.isfinite(logits).all():raise ValueError('Invalid supervised tokens')
    z=logits[mask];y=targets[mask];z=z-z.max(axis=1,keepdims=True)
    return float(np.mean(np.log(np.exp(z).sum(axis=1))-z[np.arange(len(z)),y]))

def train(updates=600):
    if not isinstance(updates,int) or isinstance(updates,bool) or not 0<=updates<=2000:raise ValueError('Invalid update count')
    tokens,q,target=data();x,_=pool(tokens,q);theta=np.eye(2)*.1;history=[]
    for step in range(updates+1):
        loss,g,_=objective(theta,x,target)
        if step%100==0 or step==updates:history.append(loss)
        if step<updates:theta-=.2*g
    return theta,history

def mean_pool_bound():
    tokens,q,y=data();pooled=tokens[:,:,1:].mean(axis=1);groups={}
    for features,question,targets in zip(pooled,q,y):
        key=tuple(np.round(features,12))+(question,);groups.setdefault(key,[]).append(targets)
    correct=sum(np.maximum((np.array(values)==1).sum(axis=0),(np.array(values)==-1).sum(axis=0)).sum() for values in groups.values())
    return float(correct/y.size)

def demo():
    theta,history=train();tokens,q,y=data();x,w=pool(tokens,q);logits=objective(theta,x,y)[2];wrong=objective(theta,*[pool(tokens,-q)[0],y])[2];blind=objective(theta,np.zeros_like(x),y)
    return dict(training_loss=history,token_accuracy=float(np.mean(np.sign(logits)==y)),opposite_object_accuracy=float(np.mean(np.sign(wrong)==y)),blind_loss=blind[0],attention_weights=w[:2].tolist(),projection=theta.tolist(),mean_pool_information_bound=mean_pool_bound(),supervised_tokens=int(y.size),scope='Four trained bridge parameters, fixed positional pooling and binary-token head; no pretrained image encoder, LLM or Q-Former training.')
if __name__=='__main__':print(json.dumps(demo(),indent=2))
