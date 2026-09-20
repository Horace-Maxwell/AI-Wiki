"""Original population-PCA codec and exact Gaussian latent reverse chain."""
import json
import numpy as np

Q=np.array([[1,1,1,1],[1,-1,1,-1],[1,1,-1,-1],[1,-1,-1,1]],float)/2
EIGEN=np.array([4.,1.,.09,.01]);MEAN=np.array([1.,-.5,.25,0.])
COV=(Q*EIGEN)@Q.T

def codec(rank=2):
    if type(rank) is not int or not 1<=rank<=4:raise ValueError('Rank must be1..4.')
    values,vectors=np.linalg.eigh(COV);order=np.argsort(values)[::-1][:rank]
    basis=vectors[:,order];variance=values[order];scale=1/np.sqrt(variance.mean())
    return basis,variance,float(scale)

def encode(x,rank=2):
    x=np.asarray(x,float)
    if x.ndim!=2 or x.shape[1]!=4 or not np.all(np.isfinite(x)):raise ValueError('Finite N by4 input required.')
    basis,_,scale=codec(rank);return ((x-MEAN)@basis)*scale

def decode(z,rank=2,undo_scale=True):
    basis,_,scale=codec(rank);z=np.asarray(z,float)
    if z.ndim!=2 or z.shape[1]!=rank or not np.all(np.isfinite(z)):raise ValueError('Finite matching latent required.')
    return (z/(scale if undo_scale else 1))@basis.T+MEAN

def latent_sample(count=16384,rank=2,seed=61):
    if type(count) is not int or not 1<=count<=65536:raise ValueError('Count1..65536 required.')
    _,v,scale=codec(rank);v=v*scale**2
    beta=np.linspace(.01,.2,24);alpha=1-beta;a=np.cumprod(alpha);previous=np.r_[1,a[:-1]]
    vt=a[:,None]*v+1-a[:,None];vp=previous[:,None]*v+1-previous[:,None]
    rng=np.random.default_rng(seed);z=rng.normal(size=(count,rank))*np.sqrt(vt[-1])
    # Exact Gaussian reverse conditionals, including the positive final variance.
    for t in range(23,-1,-1):
        z=z*(np.sqrt(alpha[t])*vp[t]/vt[t])+rng.normal(size=z.shape)*np.sqrt(beta[t]*vp[t]/vt[t])
    return z

def attention(query,context,wq,wk,wv):
    q=np.asarray(query)@wq;k=np.asarray(context)@wk;v=np.asarray(context)@wv
    logits=q@k.T/np.sqrt(q.shape[1]);weights=np.exp(logits-logits.max(axis=1,keepdims=True));weights/=weights.sum(axis=1,keepdims=True)
    return weights@v,weights

def demo():
    basis,var,scale=codec();z=latent_sample();x=decode(z);projector=basis@basis.T
    covariance=projector@COV@projector
    rng=np.random.default_rng(3);query=rng.normal(size=(4,2));context=rng.normal(size=(3,5))
    y,w=attention(query,context,rng.normal(size=(2,3)),rng.normal(size=(5,3)),rng.normal(size=(5,2)))
    return dict(reconstruction_squared_error_by_rank={str(k):float(EIGEN[k:].sum()) for k in [1,2,3,4]},scale=scale,scaled_latent_variances=(var*scale**2).tolist(),decoded_covariance_eigenvalues=np.linalg.eigvalsh(covariance).tolist(),sample_mean=x.mean(axis=0).tolist(),sample_covariance_error=float(np.max(abs(np.cov(x,rowvar=False,bias=True)-covariance))),wrong_scale_covariance_multiplier=scale**2,spatial_reduction=8**2,element_reduction=(256*256*3)/(32*32*4),attention_shape=list(y.shape),attention_row_sums=w.sum(axis=1).tolist())

if __name__=='__main__':print(json.dumps(demo(),indent=2))
