"""Original Gaussian rectification/reflow example with population optimal fields."""
import json
import numpy as np

MU,STD=2.,.6

def field(x,time,reflow=False):
    if not np.isfinite(time) or not 0<=time<=1:raise ValueError('Time in[0,1] required.')
    x=np.asarray(x,float)
    if not np.all(np.isfinite(x)):raise ValueError('Finite state required.')
    if reflow:
        width=1+(STD-1)*time
        return MU+(STD-1)/width*(x-MU*time)
    var=(1-time)**2+(STD*time)**2
    return MU+(STD**2*time-(1-time))/var*(x-MU*time)

def exact(x,time=1.,reflow=False):
    if not 0<=time<=1:raise ValueError('Time in[0,1] required.')
    width=1+(STD-1)*time if reflow else np.sqrt((1-time)**2+(STD*time)**2)
    return MU*time+width*np.asarray(x)

def euler(x,steps,reflow=False):
    if type(steps) is not int or not 1<=steps<=2048:raise ValueError('Steps1..2048 required.')
    x=np.asarray(x,float).copy()
    for i in range(steps):x+=field(x,i/steps,reflow)/steps
    return x

def fitted_field(time,reflow=False):
    # Independent weighted regression from the endpoint coupling, not ODE outputs.
    z,w=np.polynomial.hermite.hermgauss(5);z=np.sqrt(2)*z;w/=np.sqrt(np.pi)
    if reflow:x0=z;x1=MU+STD*z;weight=w
    else:
        x0=np.broadcast_to(z[:,None],(5,5)).ravel();x1=np.broadcast_to(MU+STD*z[None,:],(5,5)).ravel();weight=(w[:,None]*w[None,:]).ravel()
    xt=(1-time)*x0+time*x1;u=x1-x0;design=np.column_stack([xt,np.ones_like(xt)])
    coef=np.linalg.solve(design.T@(weight[:,None]*design),design.T@(weight*u))
    residual=design@coef-u
    return coef,float(weight@(residual*residual))

def demo():
    probes=np.array([-2.,0.,2.]);reference=exact(probes)
    before=MU**2+1+STD**2;after=MU**2+(STD-1)**2
    result=dict(original_coupling_squared_cost=before,rectified_coupling_squared_cost=after,independent_pair_covariance=0.,rectified_pair_covariance=STD,one_step_original_variance=0.,one_step_reflow_variance=STD**2,endpoint_variance=STD**2,errors={str(n):dict(original=float(np.max(abs(euler(probes,n)-reference))),reflow=float(np.max(abs(euler(probes,n,True)-reference)))) for n in [1,4,16,64]},regression={str(t):dict(original=fitted_field(t)[1],reflow=fitted_field(t,True)[1]) for t in [0,.25,.5,.75,1]})
    return result

if __name__=='__main__':print(json.dumps(demo(),indent=2))
