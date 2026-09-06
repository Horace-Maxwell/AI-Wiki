from math import fsum, isfinite, log


LOW=(9/16,6/16,1/16)
HIGH=(1/16,6/16,9/16)


def em_mixture_weight(data, initial=0.5, steps=100):
    data=list(data)
    if not 1<=len(data)<=10000 or any(type(k) is not int or k not in (0,1,2) for k in data):
        raise ValueError('one to10000 two-trial success counts required')
    if type(initial) not in (int,float) or not isfinite(initial) or not 1e-6<=initial<=1-1e-6:
        raise ValueError('finite initial weight in [1e-6,1-1e-6] required')
    if type(steps) is not int or not 0<=steps<=200:
        raise ValueError('integer steps in [0,200] required')
    pi=float(initial)
    def log_likelihood(weight):
        return fsum(log((1-weight)*LOW[k]+weight*HIGH[k]) for k in data)
    history=[(pi,log_likelihood(pi))]
    for _ in range(steps):
        r=[pi*HIGH[k]/((1-pi)*LOW[k]+pi*HIGH[k]) for k in data]
        pi=fsum(r)/len(r)
        history.append((pi,log_likelihood(pi)))
    return history


if __name__ == '__main__':
    data=[0,0,1,1,2,2,2]
    history=em_mixture_weight(data)
    for step in [0,1,2,10,100]:
        weight,ll=history[step]
        print('step',step,'weight:',f'{weight:.9f}','log-likelihood:',f'{ll:.9f}')
    print('closed-form optimum:',5/8)
    print('minimum observed likelihood increment:',f'{min(b[1]-a[1] for a,b in zip(history,history[1:])):.3e}')
