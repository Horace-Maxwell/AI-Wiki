from fractions import Fraction as F


def scalar(x):
    if type(x) not in (int,F) or abs(x)>32:raise ValueError('bounded rational required')
    return F(x)


def bptt(inputs,targets,w,u,b,h0=0,cuts=()):
    x,y=[tuple(scalar(v) for v in seq) for seq in (inputs,targets)]
    if not 1<=len(x)<=16 or len(x)!=len(y):raise ValueError('matching sequences of length 1 through 16 required')
    w,u,b,h0=[scalar(v) for v in (w,u,b,h0)];n=len(x)
    if any(type(t) is not int or not 1<=t<n for t in cuts) or len(set(cuts))!=len(cuts):raise ValueError('unique interior cut boundaries required')
    h=[h0]
    for value in x:h.append(w*h[-1]+u*value+b)
    loss=sum(((h[t+1]-y[t])**2 for t in range(n)),F(0))/(2*n)
    gw=gu=gb=carry=F(0);deltas=[F(0)]*n
    for t in range(n,0,-1):
        delta=(h[t]-y[t-1])/n+(F(0) if t in cuts else w*carry)
        gw+=delta*h[t-1];gu+=delta*x[t-1];gb+=delta
        deltas[t-1]=delta;carry=delta
    return dict(states=h[1:],loss=loss,w=gw,u=gu,b=gb,h0=w*carry,
                inputs=[u*d for d in deltas],deltas=deltas)


if __name__=='__main__':
    x,y=[1,2,-1],[0,1,0];w,u,b=F(1,2),F(1),F(0)
    full=bptt(x,y,w,u,b);cut=bptt(x,y,w,u,b,cuts=(1,))
    print('states:',[str(v) for v in full['states']],'loss:',full['loss'])
    print('full adjoints:',[str(v) for v in full['deltas']])
    print('full gradients w,u,b,h0:',*[full[k] for k in ('w','u','b','h0')])
    print('cut after1 gradients w,u,b,h0:',*[cut[k] for k in ('w','u','b','h0')])
    updated=[value-F(1,10)*full[k] for value,k in zip((w,u,b),('w','u','b'))]
    print('updated parameters:',[str(v) for v in updated])
    print('new full loss:',f'{float(bptt(x,y,*updated)["loss"]):.9f}')
