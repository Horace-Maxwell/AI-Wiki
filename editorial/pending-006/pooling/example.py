from fractions import Fraction as F


def scalar(x):
    if type(x) not in (int,F) or abs(x)>32:raise ValueError('bounded rational required')
    return F(x)


def pool(values,kernel,stride,pad=0,mode='max',include_pad=True,upstream=None):
    x=[scalar(v) for v in values];n=len(x)
    if not 1<=n<=32 or any(type(v) is not int for v in (kernel,stride,pad)):raise ValueError('bounded input and integer geometry required')
    if not 1<=kernel<=8 or not 1<=stride<=8 or not 0<=pad<=kernel//2:raise ValueError('invalid bounded geometry')
    if mode not in ('max','mean') or type(include_pad) is not bool:raise ValueError('invalid mode or padding policy')
    count=1+(n+2*pad-kernel)//stride
    if count<1:raise ValueError('no output windows')
    seeds=[F(1)]*count if upstream is None else [scalar(v) for v in upstream]
    if len(seeds)!=count:raise ValueError('upstream length mismatch')
    output=[];gradient=[F(0)]*n;routes=[]
    for t in range(count):
        valid=[i for i in range(t*stride-pad,t*stride-pad+kernel) if 0<=i<n]
        if not valid:raise ValueError('window has no observed values')
        if mode=='max':
            winner=max(valid,key=lambda i:x[i])  # First valid maximum wins ties.
            output.append(x[winner]);route=[(winner,F(1))]
        else:
            divisor=kernel if include_pad else len(valid)
            output.append(sum((x[i] for i in valid),F(0))/divisor)
            route=[(i,F(1,divisor)) for i in valid]
        for i,weight in route:gradient[i]+=seeds[t]*weight
        routes.append(route)
    return dict(output=output,gradient=gradient,routes=routes)


if __name__=='__main__':
    for mode in ('max','mean'):
        r=pool([1,3,3,0],2,1,mode=mode)
        print(mode,'output:',[str(v) for v in r['output']],'gradient of sum:',[str(v) for v in r['gradient']])
    for include in (True,False):
        r=pool([2,4],3,1,1,'mean',include)
        print('include padding:',include,'output:',[str(v) for v in r['output']],'gradient:',[str(v) for v in r['gradient']])
    print('negative max boundary:',pool([-4,-2],3,1,1)['output'])
    print('one-pixel shift:',pool([0,1,0,0],2,2)['output'],pool([0,0,1,0],2,2)['output'])
