from math import sqrt, isfinite, hypot


def clip_gradient(gradient, threshold, mode='global'):
    g=list(gradient);tau=threshold
    if not 1<=len(g)<=64 or any(type(v) not in (int,float) or abs(v)>1e308 or not isfinite(v) for v in g):
        raise ValueError('one to 64 finite gradient values bounded by 1e308 required')
    if type(tau) not in (int,float) or abs(tau)>1e300 or not isfinite(tau) or tau<0:
        raise ValueError('finite nonnegative threshold at most 1e300 required')
    if mode not in ('global','value'):raise ValueError('global or value mode required')
    g=list(map(float,g));tau=float(tau)
    if mode=='value':return [min(tau,max(-tau,v)) for v in g]
    scale=max(abs(v) for v in g)
    if scale==0 or tau==0:return [0.0]*len(g)
    normalized=[v/scale for v in g]
    radius=sqrt(sum(v*v for v in normalized))
    if radius<=tau/scale:return g
    return [v*(tau/radius) for v in normalized]


if __name__=='__main__':
    g=[3,4]
    for mode in ('global','value'):
        result=clip_gradient(g,2,mode)
        print(mode,'result:',result,'norm:',f'{hypot(*result):.9f}')
    separate=clip_gradient([3],2)+clip_gradient([4],2)
    print('two separately clipped scalar parameters:',separate)
    print('mean of clipped samples (-1,3):',sum(clip_gradient([g],1)[0] for g in (-1,3))/2)
    print('clip of mean sample:',clip_gradient([1],1)[0])
    for tau in (1.0,1e-300):
        result=clip_gradient([1e308]*64,tau)
        print('large finite vector: threshold',tau,'clipped norm',f'{hypot(*result):.9g}')
