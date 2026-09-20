"""Original quartic score fit, denoising equivalence and a boundary counterexample."""
import json
import numpy as np

MEANS=np.array([-1.,1.2]); WEIGHTS=np.array([.35,.65]); DATA_VAR=.25


def parameters(theta):
    t=np.asarray(theta,float)
    if t.shape!=(3,) or not np.all(np.isfinite(t)) or not 0<t[0]<=10 or np.max(abs(t))>20:
        raise ValueError('Expected [a,b,c] with0<a<=10 and finite magnitudes<=20.')
    return t


def quadrature(sigma=0., order=16):
    if not np.isfinite(sigma) or not 0<=sigma<=2 or type(order) is not int or not 4<=order<=128:
        raise ValueError('Require sigma in[0,2], integer quadrature order in[4,128].')
    z,w=np.polynomial.hermite.hermgauss(order)
    x=(MEANS[:,None]+np.sqrt(2*(DATA_VAR+sigma*sigma))*z).ravel()
    return x,(WEIGHTS[:,None]*w/np.sqrt(np.pi)).ravel()


def score(x,theta):
    a,b,c=parameters(theta);x=np.asarray(x,float)
    if not np.all(np.isfinite(x)) or np.max(abs(x))>100:raise ValueError('Finite inputs of magnitude<=100 required.')
    return -a*x**3-b*x+c


def objective(theta,sigma=0.):
    a,b,c=parameters(theta);x,w=quadrature(sigma)
    phi=np.column_stack([-x**3,-x,np.ones_like(x)])
    derivative=np.column_stack([-3*x*x,-np.ones_like(x),np.zeros_like(x)])
    s=phi@theta
    return float(w@(.5*s*s+derivative@theta)),phi.T@(w*s)+derivative.T@w


def analytic(sigma=0.):
    x,w=quadrature(sigma);phi=np.column_stack([-x**3,-x,np.ones_like(x)])
    h=phi.T@(w[:,None]*phi);r=np.array([-3*(w@(x*x)),-1.,0.])
    optimum=np.linalg.solve(h,-r)
    parameters(optimum)  # Normalizability checked, never silently projected.
    return optimum,h


def train():
    optimum,h=analytic();theta=np.array([.2,.5,0.]);history=[objective(theta)[0]]
    # Stable gradient descent on a positive-definite quadratic; a remains positive here.
    rate=1/np.linalg.eigvalsh(h)[-1]
    for step in range(2000):
        theta-=rate*objective(theta)[1];parameters(theta)
        if (step+1)%400==0:history.append(objective(theta)[0])
    return theta,history


def denoising(theta,sigma=.4):
    parameters(theta)
    if not np.isfinite(sigma) or not .05<=sigma<=2:raise ValueError('DSM sigma must be in[.05,2].')
    x,w=quadrature();z,v=np.polynomial.hermite.hermgauss(16);z=np.sqrt(2)*z;v=v/np.sqrt(np.pi)
    noisy=x[:,None]+sigma*z[None,:];weight=w[:,None]*v[None,:]
    target=-z[None,:]/sigma
    residual=score(noisy,theta)-target
    phi=np.stack([-noisy**3,-noisy,np.ones_like(noisy)],axis=-1)
    return float(np.sum(weight*.5*residual**2)),np.sum((weight*residual)[:,:,None]*phi,axis=(0,1))


def data_density_score(x,sigma=0.):
    if not np.isfinite(sigma) or not 0<=sigma<=2:raise ValueError('sigma must be in[0,2].')
    x=np.asarray(x,float);var=DATA_VAR+sigma*sigma
    residual=x[...,None]-MEANS
    log_components=np.log(WEIGHTS)-.5*np.log(2*np.pi*var)-.5*residual**2/var
    shift=np.max(log_components,axis=-1,keepdims=True)
    normalized=np.exp(log_components-shift);total=normalized.sum(axis=-1,keepdims=True)
    density=np.exp(shift[...,0])*total[...,0]
    return density,np.sum(normalized/total*(-residual/var),axis=-1)


def boundary_example(a):
    if not np.isfinite(a) or abs(a)>20:raise ValueError('Finite slope of magnitude<=20 required.')
    # Data uniform on[0,1], model score s(x)=a*x. The boundary term is a.
    return dict(explicit=a*a/6,implicit=a*a/6+a,boundary=a,corrected=a*a/6)


def demo():
    theta,history=train();opt,_=analytic();blur,_=analytic(.4)
    other=np.array([.4,-.2,.3])
    return dict(parameters=theta.tolist(),analytic_parameters=opt.tolist(),objective=history,
                coefficient_error=float(np.max(abs(theta-opt))),blurred_optimum=blur.tolist(),
                dsm_minus_implicit=[denoising(t)[0]-objective(t,.4)[0] for t in [theta,other]],
                boundary_zero=boundary_example(0),boundary_naive_minimum=boundary_example(-3))


if __name__=='__main__':print(json.dumps(demo(),indent=2))
