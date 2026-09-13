"""Original finite-distribution laboratory; NumPy only, no learned media model."""
import itertools,json
import numpy as np

def states(d=3):
    if type(d) is not int or not 1<=d<=10:raise ValueError('Use one to ten binary variables')
    return np.array(list(itertools.product([0,1],repeat=d)),float)

def probabilities(p,size=None):
    a=np.asarray(p)
    if a.dtype.kind not in 'fiu' or a.ndim!=1 or not 1<=len(a)<=1024 or (size is not None and len(a)!=size) or not np.isfinite(a).all() or np.any(a<0) or not np.isclose(a.sum(),1,atol=1e-12,rtol=0):raise ValueError('Use a finite normalized nonnegative probability vector')
    return a.astype(float)

def bernoulli(theta):
    t=np.asarray(theta)
    if t.dtype.kind not in 'fiu' or t.ndim!=1 or not 1<=len(t)<=10 or not np.isfinite(t).all() or np.any((t<0)|(t>1)):raise ValueError('Invalid Bernoulli parameters')
    x=states(len(t));return np.prod(np.where(x==1,t,1-t),axis=1)

def independent(p,d=3):
    x=states(d);p=probabilities(p,len(x));return bernoulli(p@x)

def mixture(weights,theta):
    w=probabilities(weights);t=np.asarray(theta)
    if t.ndim!=2 or t.shape[0]!=len(w) or not 1<=len(w)<=8:raise ValueError('Use up to eight aligned mixture components')
    components=np.array([bernoulli(row) for row in t]);return w@components

def metrics(p,q,valid):
    p=probabilities(p);q=probabilities(q,len(p));v=np.asarray(valid)
    if v.dtype.kind!='b' or v.shape!=p.shape:raise ValueError('An explicit boolean validity label is required')
    positive=p>0;missing=positive&(q==0);entropy=float(-p[positive]@np.log(p[positive]))
    nll=None if missing.any() else float(-p[positive]@np.log(q[positive]))
    return dict(nll=nll,kl=None if nll is None else nll-entropy,entropy=entropy,total_variation=float(abs(p-q).sum()/2),valid_mass=float(q[v].sum()),support_failure=bool(missing.any()))

def fit_mixture(p,d=3,steps=40,floor=.05):
    x=states(d);p=probabilities(p,len(x))
    if type(steps) is not int or not 0<=steps<=200 or type(floor) not in (int,float) or not .001<=floor<.5:raise ValueError('Invalid constrained EM settings')
    w=np.array([.5,.5]);t=np.clip(np.array([np.full(d,.25),np.full(d,.75)]),floor,1-floor);history=[]
    for step in range(steps+1):
        component=np.array([bernoulli(row) for row in t]);joint=component*w[:,None];q=joint.sum(axis=0)
        history.append(float(-p@np.log(q)))
        if step==steps:break
        responsibility=(joint/q).T;counts=(p[:,None]*responsibility).sum(axis=0)
        t=np.clip((responsibility.T@(p[:,None]*x))/counts[:,None],floor,1-floor)
        w=counts/counts.sum()
    return dict(weights=w,theta=t,distribution=mixture(w,t),history=history)

def sample(q,count=2000,seed=17):
    q=probabilities(q)
    if type(count) is not int or not 1<=count<=20000 or type(seed) is not int or not 0<=seed<2**32:raise ValueError('Invalid sampling bounds')
    ids=np.random.default_rng(seed).choice(len(q),size=count,p=q);return np.bincount(ids,minlength=len(q))/count

def high_dimensional_mix(d=128,alpha=.01):
    if type(d) is not int or not 2<=d<=1024 or type(alpha) not in (int,float) or not 0<alpha<=1:raise ValueError('Invalid mixture settings')
    # True distribution: equal mass on all-zero and all-one strings.
    # Noise component: uniform over all 2**d strings; compute analytically.
    endpoint=alpha*.5+(1-alpha)*2.**(-d)
    return dict(dimension=d,good_component_probability=alpha,valid_sample_mass=2*endpoint,nll=-np.log(endpoint),excess_nll_per_dimension=(-np.log(endpoint)-np.log(2))/d,bound_per_dimension=-np.log(alpha)/d)

def clean(value):
    if isinstance(value,dict):return {k:clean(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [clean(v) for v in value]
    if isinstance(value,np.ndarray):return value.tolist()
    if isinstance(value,np.generic):return value.item()
    return value

def demo():
    x=states();p=np.zeros(8);p[[0,7]]=.5;valid=(x.sum(axis=1)==0)|(x.sum(axis=1)==3)
    fitted=fit_mixture(p);q=independent(p);memorizer=np.eye(8)[0]
    models={'truth':p,'independent':q,'latent_mixture':fitted['distribution'],'memorizer':memorizer}
    return clean(dict(states=x,truth=p,models=models,metrics={k:metrics(p,v,valid) for k,v in models.items()},mixture=fitted,sampled=sample(fitted['distribution']),high_dimensional=high_dimensional_mix(),density_example=dict(interval_width=.1,density=10.,interval_mass=1.,single_point_mass=0.),scope='Exact invented binary distribution and constrained two-component EM; validity means all bits equal, not visual quality. No real-data benchmark.'))
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
