import numpy as np


def solve(theta,steps,initial=.4,method='rk4'):
    if type(steps) is not int or not 1 <= steps <= 256 or not np.isfinite([theta,initial]).all() or abs(theta)>5 or abs(initial)>5 or method not in ('rk4','euler'):
        raise ValueError('Use bounded finite parameters and 1..256 fixed steps.')
    value=np.array([initial,0.]);dt=1/steps
    def field(z):
        h,s=z;t=np.tanh(h)
        return np.array([theta*t,t+theta*(1-t*t)*s])
    for _ in range(steps):
        k1=field(value)
        if method=='euler':value+=dt*k1
        else:
            k2=field(value+dt*k1/2);k3=field(value+dt*k2/2);k4=field(value+dt*k3)
            value+=dt*(k1+2*k2+2*k3+k4)/6
    return value


def exact(theta,initial=.4):
    v=np.exp(theta)*np.sinh(initial)
    return np.array([np.arcsinh(v),v/np.sqrt(1+v*v)])


def reverse_euler(theta,steps,terminal):
    h=float(terminal)
    for _ in range(steps):h-=theta*np.tanh(h)/steps
    return h


if __name__ == '__main__':
    ref=exact(2.);print('exact state and sensitivity',ref.round(9).tolist())
    for steps in (4,8,16):
        value=solve(2.,steps);print('RK4 steps',steps,'state/sensitivity',value.round(9).tolist(),'max error',float(np.max(np.abs(value-ref))))
    terminal=solve(2.,4,method='euler')[0];print('Euler reverse reconstruction',round(reverse_euler(2.,4,terminal),9),'true initial',.4)
    theta=0.;loss0=.5*(solve(theta,16)[0]-2)**2
    for _ in range(150):
        state,s=solve(theta,16);theta-=.2*(state-2)*s
    print('trained theta',round(theta,9),'loss',round(loss0,9),round(.5*(solve(theta,16)[0]-2)**2,12),'analytic target theta',round(float(np.log(np.sinh(2)/np.sinh(.4))),9))
