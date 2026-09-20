"""Original exact Gaussian editing kernel and finite-step VE comparison."""
import json
import numpy as np
MU=.5
VAR=.25
GUIDE=1.5

def noise_value(s):
    if isinstance(s,bool) or not np.isscalar(s) or not np.isfinite(s) or not 0<=s<=100:raise ValueError('Noise variance must be in[0,100]')
    return float(s)

def exact_moments(s,guide=GUIDE):
    s=noise_value(s)
    if not np.isfinite(guide):raise ValueError('Finite guide required')
    keep=VAR/(VAR+s);mean=keep*guide+(1-keep)*MU;variance=keep**2*s+VAR*s/(VAR+s)
    return float(mean),float(variance)

def posterior(y,s):
    s=noise_value(s);y=np.asarray(y,float)
    if not np.isfinite(y).all():raise ValueError('Finite observations required')
    keep=VAR/(VAR+s)
    return keep*y+(1-keep)*MU,VAR*s/(VAR+s)

def exact_sample(s,count=32768,seed=22):
    s=noise_value(s)
    if not isinstance(count,int) or isinstance(count,bool) or not 1<=count<=100000:raise ValueError('Invalid sample count')
    rng=np.random.default_rng(seed);noisy=GUIDE+np.sqrt(s)*rng.normal(size=count);mean,var=posterior(noisy,s)
    return mean+np.sqrt(var)*rng.normal(size=count)

def em_moments(s,steps):
    s=noise_value(s)
    if not isinstance(steps,int) or isinstance(steps,bool) or not 1<=steps<=8192:raise ValueError('Positive step count required')
    mean,var=GUIDE,s;delta=s/steps
    for i in range(steps,0,-1):
        current=i*delta;shrink=1-delta/(VAR+current);mean=MU+shrink*(mean-MU);var=shrink**2*var+delta
    return float(mean),float(var)

def preserve_unedited(generated,guide,editable):
    generated=np.asarray(generated,float);guide=np.asarray(guide,float);mask=np.asarray(editable)
    if generated.shape!=guide.shape or mask.shape!=guide.shape or mask.dtype!=bool or not np.isfinite(generated).all() or not np.isfinite(guide).all():raise ValueError('Matched arrays and boolean editable mask required')
    return np.where(mask,generated,guide)

def dual_guidance(unconditional,image_only,both,image_scale,text_scale):
    u,i,b=[np.asarray(x,float) for x in [unconditional,image_only,both]]
    if u.shape!=i.shape or i.shape!=b.shape or not all(np.isfinite(x).all() for x in [u,i,b]) or not all(np.isfinite(x) and 0<=x<=20 for x in [image_scale,text_scale]):raise ValueError('Invalid guidance inputs')
    return u+image_scale*(i-u)+text_scale*(b-i)

def demo():
    rows={}
    for s in [0,.01,.1,1,10]:
        mean,var=exact_moments(s);kl=None if var==0 else .5*(var/VAR+(mean-MU)**2/VAR-1+np.log(VAR/var))
        rows[str(s)]=dict(mean=mean,variance=var,expected_squared_change=(mean-GUIDE)**2+var,kl_to_prior=kl,kl_infinite=var==0)
    draw=exact_sample(1);truth=exact_moments(1)
    return dict(noise_variances=rows,em_errors={str(n):abs(em_moments(1,n)[1]-truth[1]) for n in [1,8,64,512]},sample_mean=float(draw.mean()),sample_variance=float(draw.var()),guided_prediction=dual_guidance([.1,.2],[.3,.1],[.5,-.4],1.2,2.).tolist(),mask_example=preserve_unedited([9.,8.,7.],[1.,2.,3.],[False,True,False]).tolist(),scope='One-dimensional Gaussian prior; KL is an analytic distribution discrepancy, not human image realism. No neural score or instruction editor training.')
if __name__=='__main__':print(json.dumps(demo(),indent=2))
