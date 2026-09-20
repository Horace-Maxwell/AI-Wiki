"""Original exact-score Gaussian VP example: reverse SDE, flow ODE and likelihood."""
import json
import numpy as np

MU,VAR,BETA,END=.7,.36,2.,2.


def marginal(time):
    t=np.asarray(time,float)
    if not np.all(np.isfinite(t)) or np.any((t<0)|(t>END)):
        raise ValueError('Time must lie in[0,2].')
    a=np.exp(-BETA*t)
    return np.sqrt(a)*MU,1+(VAR-1)*a


def score(x,time):
    mean,var=marginal(time)
    return -(np.asarray(x,float)-mean)/var


def coefficients(time,kind):
    mean,var=marginal(time)
    if kind=='sde':factor=1.
    elif kind=='ode':factor=.5
    else:raise ValueError('kind must be sde or ode.')
    # Positive reverse clock tau=END-time; signs differ from equations with dt<0.
    return BETA*(.5-factor/var),factor*BETA*mean/var


def count_steps(steps):
    if type(steps) is not int or not 2<=steps<=2048:raise ValueError('steps must be in[2,2048].')
    return END/steps


def log_normal(x,mean,var):
    return -.5*(np.asarray(x)-mean)**2/var-.5*np.log(2*np.pi*var)


def initial_values(x):
    x=np.asarray(x,float)
    if x.ndim!=1 or not 1<=len(x)<=65536 or not np.all(np.isfinite(x)) or np.max(abs(x))>100:
        raise ValueError('Expected1..65536 finite values of magnitude<=100.')
    return x.copy()


def exact_flow(x,time=0.):
    x=initial_values(x);mean,var=marginal(time);mt,vt=marginal(END)
    return mean+np.sqrt(var/vt)*(x-mt)


def flow(x,steps=32,kind='ode'):
    x=initial_values(x);h=count_steps(steps);mt,vt=marginal(END);logp=log_normal(x,mt,vt)
    # kind='sde' here intentionally removes noise from the full reverse drift:
    # it is the WRONG probability flow, retained as a counterexample.
    def rhs(y,tau):
        a,b=coefficients(max(0.,END-tau),kind)
        return a*y+b,-a
    for i in range(steps):
        tau=i*h;k1,l1=rhs(x,tau);k2,l2=rhs(x+.5*h*k1,tau+.5*h)
        k3,l3=rhs(x+.5*h*k2,tau+.5*h);k4,l4=rhs(x+h*k3,tau+h)
        x+=h*(k1+2*k2+2*k3+k4)/6
        logp+=h*(l1+2*l2+2*l3+l4)/6
    return x,logp


def reverse_moments(steps):
    h=count_steps(steps);mean,var=marginal(END)
    for i in range(steps):
        a,b=coefficients(END-i*h,'sde');scale=1+h*a
        mean,var=scale*mean+h*b,scale*scale*var+BETA*h
    return np.array([mean,var])


def reverse_sample(initial,steps=128,seed=4):
    x=initial_values(initial);h=count_steps(steps);rng=np.random.default_rng(seed)
    for i in range(steps):
        a,b=coefficients(END-i*h,'sde')
        x+=h*(a*x+b)+np.sqrt(BETA*h)*rng.normal(size=x.shape)
    return x


def demo():
    mt,vt=marginal(END);z=np.random.default_rng(31).normal(size=16384);terminal=mt+np.sqrt(vt)*z
    probes=mt+np.sqrt(vt)*np.array([-2.,0.,2.]);exact=exact_flow(probes)
    convergence={}
    for steps in [8,32,128,512]:
        x,lp=flow(probes,steps)
        convergence[str(steps)]=dict(sde_moments=reverse_moments(steps).tolist(),ode_max_error=float(np.max(abs(x-exact))),
                                    log_density_error=float(np.max(abs(lp-log_normal(x,MU,VAR)))))
    generated=reverse_sample(terminal);wrong,_=flow(probes,128,kind='sde')
    wrong_variance=float(((wrong[-1]-wrong[0])/4)**2)
    return dict(target=[MU,VAR],terminal=[float(mt),float(vt)],convergence=convergence,
                sde_sample_moments=[float(generated.mean()),float(generated.var())],
                wrong_noiseless_reverse_variance=wrong_variance,
                exact_flow_jacobian=float(np.sqrt(VAR/vt)),
                exact_log_density_at_mean=float(log_normal(MU,MU,VAR)))


if __name__=='__main__':print(json.dumps(demo(),indent=2))
