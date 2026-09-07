from math import sqrt,isfinite


def rms_step(theta,second,average,gradient,rate=.2,rho=.5,eps=.1,centered=False):
    values=(theta,second,average,gradient,rate,rho,eps)
    if not all(isfinite(v) and abs(v)<=1e6 for v in values):raise ValueError('finite bounded values required')
    if second<0 or second-average*average < -1e-10*max(1.,second):raise ValueError('inconsistent running moments')
    if not 0<=rho<1 or not 0<rate<=1 or not 0<eps<=1:raise ValueError('invalid smoothing, rate or epsilon')
    second=rho*second+(1-rho)*gradient*gradient
    average=rho*average+(1-rho)*gradient
    scale=max(0.,second-average*average) if centered else second
    theta-=rate*gradient/(sqrt(scale)+eps)
    return theta,second,average


def replay(gradients,centered=False):
    state=(0.,0.,0.);rows=[]
    for g in gradients:
        state=rms_step(*state,g,centered=centered);rows.append(state)
    return rows


if __name__=='__main__':
    gradients=(4.,0.,0.,1.)
    plain=replay(gradients);centered=replay(gradients,True)
    print('running second moments:',[r[1] for r in plain])
    print('running means:',[r[2] for r in plain])
    print('plain / centered final positions:',round(plain[-1][0],9),round(centered[-1][0],9))
    theta,second,average=0.,0.,0.
    for _ in range(12):theta,second,average=rms_step(theta,second,average,theta-1,rate=.1)
    print('fitted point / loss:',round(theta,9),round((theta-1)**2/2,9))
    print('epsilon outside / inside root:',round(1/(sqrt(.01)+.1),9),round(1/sqrt(.01+.1),9))
