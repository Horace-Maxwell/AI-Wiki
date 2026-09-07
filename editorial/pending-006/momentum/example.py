from fractions import Fraction as F


def heavy_ball(initial,curvatures,rates,beta=F(1,4),velocity=None):
    theta=tuple(F(v) for v in initial);lam=tuple(F(v) for v in curvatures);rates=tuple(F(v) for v in rates);beta=F(beta)
    velocity=tuple(F(0) for _ in theta) if velocity is None else tuple(F(v) for v in velocity)
    if not 1<=len(theta)<=8 or len(lam)!=len(theta) or len(velocity)!=len(theta):raise ValueError('matching dimensions from one to eight required')
    if any(not 0<v<=100 for v in lam) or not 0<=beta<1 or len(rates)>64 or any(not 0<v<=1 for v in rates):raise ValueError('bounded positive curvature/rates and beta in [0,1) required')
    history=[(theta,velocity,sum(l*t*t for l,t in zip(lam,theta))/2)]
    for rate in rates:
        velocity=tuple(beta*v-rate*l*t for v,l,t in zip(velocity,lam,theta))
        theta=tuple(t+v for t,v in zip(theta,velocity))
        history.append((theta,velocity,sum(l*t*t for l,t in zip(lam,theta))/2))
    return history


def gradient_buffer(rates,beta=F(1,4)):
    theta=F(1);buffer=F(0);history=[theta]
    for rate in rates:
        buffer=beta*buffer+theta
        theta-=F(rate)*buffer;history.append(theta)
    return history


if __name__=='__main__':
    run=heavy_ball((1,1),(1,9),[F(1,4)]*6)
    gd=heavy_ball((1,1),(1,9),[F(1,5)]*6,beta=0)
    for t,(theta,velocity,loss) in enumerate(run):print(t,[str(v) for v in theta],str(loss))
    print('six-step gradient-descent loss:',str(gd[-1][2]))
    rates=(F(1,4),F(1,8))
    print('changed-rate displacement / gradient-buffer endpoints:',str(heavy_ball((1,),(1,),rates)[-1][0][0]),str(gradient_buffer(rates)[-1]))
    prefix=heavy_ball((1,1),(1,9),[F(1,4)]*3)
    continued=heavy_ball(prefix[-1][0],(1,9),[F(1,4)]*3,velocity=prefix[-1][1])
    print('checkpoint continuation matches:',continued[-1]==run[-1])
