from fractions import Fraction as F
from math import sqrt,isfinite


def lookahead(gradient,steps,initial=F(1),rate=F(1,4),beta=F(1,2),classic=False):
    theta=F(initial);rate=F(rate);beta=F(beta);v=F(0)
    if type(steps) is not int or not 0<=steps<=32 or not 0<rate<=1 or not 0<=beta<1:raise ValueError('bounded steps, positive rate and beta in [0,1) required')
    rows=[(theta,v,theta+beta*v)]
    for _ in range(steps):
        point=theta if classic else theta+beta*v
        v=beta*v-rate*F(gradient(point));theta+=v
        rows.append((theta,v,theta+beta*v))
    return rows


def buffer_nag(gradient,steps,initial=F(1),rate=F(1,4),beta=F(1,2)):
    p=F(initial);b=F(0);rows=[(p,b)]
    for _ in range(steps):
        g=F(gradient(p));b=beta*b+g;p-=rate*(g+beta*b);rows.append((p,b))
    return rows


def accelerated_quadratic(initial,curvatures,L,steps):
    x=tuple(float(v) for v in initial);lam=tuple(float(v) for v in curvatures);L=float(L)
    if len(x)!=len(lam) or not 1<=len(x)<=8 or not all(isfinite(v) for v in (*x,*lam,L)):raise ValueError('finite matching bounded dimensions required')
    if not all(0<v<=L for v in lam) or type(steps) is not int or not 0<=steps<=100:raise ValueError('positive curvatures bounded by L and integer steps required')
    if any(abs(v)>100 for v in x) or L>100:raise ValueError('teaching magnitude limit exceeded')
    y=x;a=1.;rows=[x]
    for _ in range(steps):
        new=tuple((1-l/L)*v for l,v in zip(lam,y))
        next_a=(1+sqrt(1+4*a*a))/2
        y=tuple(n+(a-1)/next_a*(n-old) for n,old in zip(new,x))
        x=new;a=next_a;rows.append(x)
    return rows


if __name__=='__main__':
    nag=lookahead(lambda x:x,4);buf=buffer_nag(lambda x:x,4);cm=lookahead(lambda x:x,4,classic=True)
    print('step / NAG position / lookahead / buffer-stored parameter / classical position')
    for k,(n,b,c) in enumerate(zip(nag,buf,cm)):print(k,str(n[0]),str(n[2]),str(b[0]),str(c[0]))
    print('reparameterized sequences agree:',all(n[2]==b[0] and n[1]==-F(1,4)*b[1] for n,b in zip(nag,buf)))
    rows=accelerated_quadratic((1,1),(1,4),4,10)
    loss=(rows[-1][0]**2+4*rows[-1][1]**2)/2
    print('scheduled ten-step point:',[round(v,9) for v in rows[-1]])
    print('scheduled loss / theoretical upper bound:',round(loss,9),round(16/121,9))
