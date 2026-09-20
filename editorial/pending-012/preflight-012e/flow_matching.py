"""Original conditional-flow regression with a nonzero terminal noise floor."""
import json
import numpy as np

MU,VAR,SIGMA_MIN=1.4,.49,.1
TIMES=np.linspace(0,1,17)

def path(time):
    t=np.asarray(time,float)
    if not np.all(np.isfinite(t)) or np.any((t<0)|(t>1)):raise ValueError('Time in[0,1] required.')
    a=1-(1-SIGMA_MIN)*t;return MU*t,a*a+VAR*t*t

def oracle(time):
    mean,var=path(time);a=1-(1-SIGMA_MIN)*np.asarray(time)
    slope=(VAR*np.asarray(time)-(1-SIGMA_MIN)*a)/var
    return np.stack([slope,MU-slope*mean],axis=-1)

def training_data():
    z,w=np.polynomial.hermite.hermgauss(5);z=np.sqrt(2)*z;w=w/np.sqrt(np.pi)
    x0=np.broadcast_to(z[:,None],(5,5)).ravel();x1=np.broadcast_to(MU+np.sqrt(VAR)*z[None,:],(5,5)).ravel()
    weights=(w[:,None]*w[None,:]).ravel();t=TIMES[:,None];a=1-(1-SIGMA_MIN)*t
    return a*x0+t*x1,x1-(1-SIGMA_MIN)*x0,weights

def objective(theta,data,target=None):
    theta=np.asarray(theta,float);x,u,w=data
    if theta.shape!=(17,2) or not np.all(np.isfinite(theta)):raise ValueError('Finite17 by2 coefficients required.')
    y=u if target is None else target;error=theta[:,0,None]*x+theta[:,1,None]-y
    loss=np.mean((error*error)@w)
    gradient=2/17*np.column_stack([(error*x)@w,error@w])
    return float(loss),gradient

def train():
    data=training_data();theta=np.zeros((17,2));history=[objective(theta,data)[0]]
    for step in range(4000):
        theta-=objective(theta,data)[1]
        if (step+1)%800==0:history.append(objective(theta,data)[0])
    return theta,history

def velocity(x,time,theta=None):
    if theta is None:c=oracle(time)
    else:c=np.array([np.interp(time,TIMES,theta[:,j]) for j in range(2)])
    return c[0]*x+c[1]

def solve(x,steps,theta=None):
    if type(steps) is not int or not 1<=steps<=2048:raise ValueError('Steps1..2048 required.')
    x=np.asarray(x,float).copy();h=1/steps
    for i in range(steps):
        t=i*h;k1=velocity(x,t,theta);k2=velocity(x+h*k1/2,t+h/2,theta);k3=velocity(x+h*k2/2,t+h/2,theta);k4=velocity(x+h*k3,t+h,theta)
        x+=h*(k1+2*k2+2*k3+k4)/6
    return x

def demo():
    theta,history=train();x,u,w=training_data();c=oracle(TIMES);target=c[:,0,None]*x+c[:,1,None]
    offsets=[]
    for p in [np.zeros_like(theta),theta]:offsets.append(objective(p,(x,u,w))[0]-objective(p,(x,u,w),target)[0])
    probes=np.array([-2.,0.,2.]);exact=MU+np.sqrt(VAR+SIGMA_MIN**2)*probes
    return dict(training_mse=history,coefficient_error=float(np.max(abs(theta-oracle(TIMES)))),cfm_minus_fm=offsets,terminal_variance=VAR+SIGMA_MIN**2,data_variance=VAR,oracle_errors={str(n):float(np.max(abs(solve(probes,n)-exact))) for n in [4,16,64]},fitted_errors={str(n):float(np.max(abs(solve(probes,n,theta)-exact))) for n in [16,64,256]})

if __name__=='__main__':print(json.dumps(demo(),indent=2))
