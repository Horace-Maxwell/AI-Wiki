"""Original adjacent-level Gaussian consistency distillation with stopped EMA target."""
import json
import numpy as np

MU,VAR,EPS,END=.7,.36,.1,2.
TIMES=np.linspace(EPS,END,9)

def coefficients(time):
    t=np.asarray(time,float)
    if not np.all(np.isfinite(t)) or np.any((t<EPS)|(t>END)):raise ValueError('Time in[0.1,2] required.')
    slope=np.sqrt((VAR+EPS**2)/(VAR+t*t));return np.stack([slope,MU*(1-slope)],axis=-1)

def teacher_step(x,time,earlier,method='exact'):
    if not EPS<=earlier<time<=END:raise ValueError('Require epsilon<=earlier<time<=T.')
    if method=='exact':return MU+np.sqrt((VAR+earlier**2)/(VAR+time**2))*(x-MU)
    if method=='euler':return x+(earlier-time)*time/(VAR+time*time)*(x-MU)
    raise ValueError('Choose exact or euler teacher.')

def model(x,time,theta):
    coefficients(time);theta=np.asarray(theta,float)
    if theta.shape!=(8,2) or not np.all(np.isfinite(theta)):raise ValueError('Finite8 by2 online parameters required.')
    # Boundary row is fixed, never trained. Interpolation is for this teaching model.
    all_coef=np.vstack([[1.,0.],theta]);a=np.interp(time,TIMES,all_coef[:,0]);b=np.interp(time,TIMES,all_coef[:,1]);return a*x+b

def data(method='exact'):
    z,w=np.polynomial.hermite.hermgauss(9);z=np.sqrt(2)*z;w/=np.sqrt(np.pi)
    high=MU+np.sqrt(VAR+TIMES[1:,None]**2)*z
    low=np.array([teacher_step(high[i],TIMES[i+1],TIMES[i],method) for i in range(8)])
    return high,low,w

def objective(theta,target_theta,dataset):
    high,low,w=dataset;theta=np.asarray(theta,float);target_theta=np.asarray(target_theta,float)
    if theta.shape!=(8,2) or target_theta.shape!=(8,2):raise ValueError('8 by2 coefficient tables required.')
    target=np.vstack([[1.,0.],target_theta[:-1]])
    predicted=theta[:,0,None]*high+theta[:,1,None]
    stopped=target[:,0,None]*low+target[:,1,None]
    error=predicted-stopped
    return float(np.mean((error*error)@w)),2/8*np.column_stack([(error*high)@w,error@w])

def train(method='exact',updates=4000):
    if type(updates) is not int or not 1<=updates<=10000:raise ValueError('Updates1..10000 required.')
    dataset=data(method);theta=np.tile([1.,0.],(8,1));target=theta.copy();history=[objective(theta,target,dataset)[0]]
    for i in range(updates):
        theta-=.5*objective(theta,target,dataset)[1]
        target=.9*target+.1*theta
        if (i+1)%1000==0:history.append(objective(theta,target,dataset)[0])
    return theta,target,history

def sample_moments(theta,terminal='true'):
    if terminal=='true':mean,var=MU,VAR+END**2
    elif terminal=='prior':mean,var=0.,END**2
    else:raise ValueError('Choose true or prior terminal.')
    a,b=theta[-1];return [float(a*mean+b),float(a*a*var)]

def multistep_variance(time,wrong_noise=False):
    a=coefficients(time)[0];injected=time*time-(0 if wrong_noise else EPS*EPS)
    return float(a*a*(VAR+EPS**2+injected))

def demo():
    exact,target,history=train();euler,_,euler_history=train('euler')
    return dict(exact_teacher_loss=history,euler_teacher_loss=euler_history,parameter_error=float(np.max(abs(exact-coefficients(TIMES[1:])))),ema_gap=float(np.max(abs(exact-target))),exact_teacher_moments=sample_moments(exact),euler_teacher_moments=sample_moments(euler),standard_prior_moments=sample_moments(exact,'prior'),data_variance=VAR,epsilon_target_variance=VAR+EPS**2,multistep_variance=multistep_variance(.8),wrong_noise_variance=multistep_variance(.8,True),constant_pair_loss=0.,constant_boundary_error=1.)

if __name__=='__main__':print(json.dumps(demo(),indent=2))
