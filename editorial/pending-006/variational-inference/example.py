from math import exp, isfinite, log


def mean_field(weights, start=(0.1,0.9), tol=1e-12, max_steps=1000):
    w=[list(row) for row in weights];start=list(start)
    if len(w)!=2 or any(len(row)!=2 for row in w):
        raise ValueError('a two-by-two weight table required')
    if any(type(v) not in (int,float) or not isfinite(v) or not 1e-6<=v<=1e6 for row in w for v in row):
        raise ValueError('finite weights between1e-6 and1e6 required')
    if len(start)!=2 or any(type(v) not in (int,float) or not isfinite(v) or not 1e-6<=v<=1-1e-6 for v in start):
        raise ValueError('two starting probabilities away from endpoints required')
    if type(tol) not in (int,float) or not isfinite(tol) or not 1e-14<=tol<=1e-3:
        raise ValueError('tolerance between1e-14 and1e-3 required')
    if type(max_steps) is not int or not 1<=max_steps<=1000:
        raise ValueError('one to1000 sweeps required')
    logs=[[log(v) for v in row] for row in w];z=sum(map(sum,w));logz=log(z)
    exact=[[v/z for v in row] for row in w]
    def sigmoid(v):return 1/(1+exp(-v)) if v>=0 else exp(v)/(1+exp(v))
    def distribution(r,s):return [[(1-r)*(1-s),(1-r)*s],[r*(1-s),r*s]]
    def bound(r,s):
        q=distribution(r,s)
        return sum(q[i][j]*(logs[i][j]-log(q[i][j])) for i in range(2) for j in range(2))
    r,s=map(float,start);history=[bound(r,s)];converged=False;residual=float('inf')
    for step in range(max_steps):
        old_r,old_s=r,s
        r=sigmoid((1-s)*(logs[1][0]-logs[0][0])+s*(logs[1][1]-logs[0][1]))
        s=sigmoid((1-r)*(logs[0][1]-logs[0][0])+r*(logs[1][1]-logs[1][0]))
        history.append(bound(r,s));residual=max(abs(r-old_r),abs(s-old_s))
        if residual<=tol:converged=True;break
    q=distribution(r,s);exact_r=sum(exact[1]);exact_s=exact[0][1]+exact[1][1]
    return dict(q=q,means=(r,s),exact=exact,exact_means=(exact_r,exact_s),
                exact_covariance=exact[1][1]-exact_r*exact_s,
                elbo=history[-1],log_normalizer=logz,kl=logz-history[-1],
                history=history,residual=residual,converged=converged,sweeps=step+1)


if __name__=='__main__':
    result=mean_field([[2,1],[1,2]])
    print('exact table:',result['exact'])
    print('variational means:',*[f'{v:.12f}' for v in result['means']])
    print('exact covariance:',f"{result['exact_covariance']:.12f}")
    print('variational covariance: 0 (product family)')
    for key in ('elbo','log_normalizer','kl','residual'):print(key,f'{result[key]:.12g}')
    print('converged:',result['converged'],'sweeps:',result['sweeps'])
