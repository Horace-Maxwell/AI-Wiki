"""Original exact conditional autoregression over eight synthetic 4x4 bar images."""
import json
import numpy as np

def images():
    rows=np.repeat(np.eye(4),4,axis=1).reshape(4,4,4)
    return np.r_[rows,rows.transpose(0,2,1)].reshape(8,16).astype(int)

def probabilities(prompt):
    if prompt not in ['horizontal','vertical','unspecified']:raise ValueError('Use the declared three-label vocabulary')
    p=np.ones(8)/8
    if prompt=='horizontal':p=np.r_[np.ones(4)/4,np.zeros(4)]
    elif prompt=='vertical':p=np.r_[np.zeros(4),np.ones(4)/4]
    return p

def next_probability(prefix,prompt):
    prefix=np.asarray(prefix)
    if prefix.ndim!=1 or len(prefix)>15 or not np.isin(prefix,[0,1]).all():raise ValueError('Binary prefix of at most15 pixels required')
    x=images();p=probabilities(prompt);keep=np.all(x[:,:len(prefix)]==prefix,axis=1);weight=p*keep
    if weight.sum()==0:raise ValueError('Prefix outside conditional support')
    return float(weight@x[:,len(prefix)]/weight.sum())

def sequence_probability(bits,prompt):
    bits=np.asarray(bits)
    if bits.shape!=(16,) or not np.isin(bits,[0,1]).all():raise ValueError('A binary 4x4 image is required')
    product=1.
    for i,bit in enumerate(bits):
        if product==0:return 0.
        p=next_probability(bits[:i],prompt);product*=p if bit else 1-p
    return float(product)

def sample(prompt,count=4096,seed=31):
    probabilities(prompt)
    if not isinstance(count,int) or isinstance(count,bool) or not 1<=count<=20000:raise ValueError('Invalid sample count')
    rng=np.random.default_rng(seed);x=images();mass=np.broadcast_to(probabilities(prompt),(count,8)).copy();result=np.zeros((count,16),int)
    for i in range(16):
        p=(mass@x[:,i])/mass.sum(axis=1);bit=rng.random(count)<p;result[:,i]=bit;mass*=x[None,:,i]==bit[:,None]
    return result

def independent_valid_mass(prompt):
    p=probabilities(prompt);x=images();pixel=p@x;joint=np.prod(np.where(x==1,pixel,1-pixel),axis=1)
    return float(joint[p>0].sum())

def reranked_orientation_probability(budget):
    if not isinstance(budget,int) or isinstance(budget,bool) or not 1<=budget<=30:raise ValueError('Invalid candidate budget')
    return 1-2.**(-budget)

def demo():
    x=images();draws=sample('horizontal');counts=[int(np.all(draws==row,axis=1).sum()) for row in x]
    return dict(images=x.reshape(8,4,4).tolist(),horizontal_sequence_probabilities=[sequence_probability(row,'horizontal') for row in x],sample_counts=counts,conditional_nll=float(np.log(4)),unconditional_nll=float(np.log(8)),independent_valid_mass=independent_valid_mass('horizontal'),perfect_orientation_reranker={str(k):reranked_orientation_probability(k) for k in [1,2,4,8]},scope='Exact finite conditional law and ancestral pixel sampler; prompt is a label lookup, not a natural-language encoder, learned transformer or diffusion model.')
if __name__=='__main__':print(json.dumps(demo(),indent=2))
