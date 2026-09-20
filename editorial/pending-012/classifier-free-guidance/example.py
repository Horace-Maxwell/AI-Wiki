"""Original fixed-noise-level CFG geometry; analytic scores, no image network."""
import json
import numpy as np

A,DATA_VAR=.5,.25

def parameters(scale):
    if not np.isfinite(scale) or not 0<=scale<=12:raise ValueError('Guidance scale in[0,12] required.')
    return np.sqrt(A),A*DATA_VAR+1-A

def log_densities(x):
    x=np.asarray(x,float)
    if not np.all(np.isfinite(x)) or np.max(abs(x))>100:raise ValueError('Finite coordinates of magnitude<=100 required.')
    mean,var=parameters(1)
    positive=-.5*(x-mean)**2/var-.5*np.log(2*np.pi*var)
    negative=-.5*(x+mean)**2/var-.5*np.log(2*np.pi*var)
    return positive,np.logaddexp(positive,negative)-np.log(2)

def scores(x,scale=1.):
    mean,var=parameters(scale);x=np.asarray(x,float);log_densities(x)
    conditional=-(x-mean)/var
    unconditional=-(x-mean*np.tanh(mean*x/var))/var
    return unconditional+scale*(conditional-unconditional)

def potential(x,scale):
    parameters(scale);conditional,unconditional=log_densities(x)
    return scale*conditional+(1-scale)*unconditional

def moments(scale,order=256,limit=10.):
    parameters(scale)
    if type(order) is not int or not 32<=order<=1024 or not 6<=limit<=20:raise ValueError('Bounded quadrature required.')
    z,w=np.polynomial.legendre.leggauss(order);x=limit*z;w=limit*w
    lp=potential(x,scale);peak=lp.max();mass=w*np.exp(lp-peak);total=mass.sum();prob=mass/total
    mean=float(prob@x);var=float(prob@((x-mean)**2))
    return dict(mean=mean,variance=var,log_normalizer=float(np.log(total)+peak),mass_negative=float(prob[x<0].sum()))

def blend_noise(unconditional,conditional,scale):
    parameters(scale);u=np.asarray(unconditional,float);c=np.asarray(conditional,float)
    if u.shape!=c.shape or not np.all(np.isfinite(u)) or not np.all(np.isfinite(c)):raise ValueError('Matching finite predictions required.')
    return u+scale*(c-u)

def demo():
    result={str(s):moments(s) for s in [0,1,3,7]}
    x=np.array([-1.,0.,1.]);result['scores_at_minus1_0_1']={str(s):scores(x,s).tolist() for s in [0,1,3]}
    result['scope']='Normalized fixed-time density tilt, not a proof of a full guided sampler marginal or an image-quality benchmark.'
    return result

if __name__=='__main__':print(json.dumps(demo(),indent=2))
