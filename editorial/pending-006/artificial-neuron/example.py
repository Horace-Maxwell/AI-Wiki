from math import exp, isfinite


def neuron(x, weights, bias, target):
    x=list(x);weights=list(weights)
    if not 1<=len(x)==len(weights)<=32:
        raise ValueError('matching nonempty dimensions, at most 32 required')
    if any(type(v) not in (int,float) or not isfinite(v) or abs(v)>1e6
           for v in x+weights+[bias,target]) or not 0<=target<=1:
        raise ValueError('bounded finite inputs and target in [0,1] required')
    z=sum(a*b for a,b in zip(x,weights))+bias
    e=exp(-abs(z));a=1/(1+e) if z>=0 else e/(1+e)
    slope=e/(1+e)**2
    delta=(a-target)*slope
    return z,a,(a-target)**2/2,[delta*v for v in x],delta


if __name__=='__main__':
    x=[1,2];weights=[2,-1];bias=0;target=1
    z,a,loss,gradient,db=neuron(x,weights,bias,target)
    print('z, activation, half squared loss:',z,a,loss)
    print('weight and bias gradients:',gradient,db)
    updated=[w-g for w,g in zip(weights,gradient)]
    after=neuron(x,updated,bias-db,target)
    print('updated weights and bias:',updated,bias-db)
    print('new z, activation, loss:',*[f'{v:.9f}' for v in after[:3]])
