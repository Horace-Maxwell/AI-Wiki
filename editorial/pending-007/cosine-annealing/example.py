from math import cos,pi,isfinite


def phase_rate(u,period,low,high):
    return low+(high-low)*(1+cos(pi*u/period))/2


def rate_at(t,period=4,low=.1,high=.5,mode='clamp'):
    if type(t) is not int or not 0<=t<=10000 or type(period) is not int or not 1<=period<=1000:raise ValueError('bounded integer clock and positive period required')
    if not isfinite(low) or not isfinite(high) or not 0<=low<=high<=1:raise ValueError('ordered finite rates in [0,1] required')
    if mode=='clamp':phase=min(t,period)
    elif mode=='restart':phase=t%period
    elif mode=='raw':phase=t
    else:raise ValueError('unknown boundary policy')
    return phase_rate(phase,period,low,high)


def train(steps=8,mode='clamp',initial=1.,start=0):
    if type(steps) is not int or not 0<=steps<=64 or not isfinite(initial):raise ValueError('bounded steps and finite initial value required')
    theta=float(initial);rows=[]
    for t in range(start,start+steps):
        rate=rate_at(t,mode=mode);theta-=rate*theta;rows.append((rate,theta,theta*theta/2))
    return rows


if __name__=='__main__':
    for mode in ('clamp','restart','raw'):
        rows=train(mode=mode);print(mode,'rates:',[round(r[0],9) for r in rows],'endpoint:',round(rows[-1][1],9))
    print('closed-interval samples 0..T:',[round(rate_at(t),9) for t in range(5)])
    print('four applied-rate sum:',round(sum(rate_at(t) for t in range(4)),9))
    a=train(steps=4,mode='restart');b=train(steps=4,mode='restart',initial=a[-1][1],start=4)
    print('restart preserves weights:',abs(b[-1][1]-train(mode='restart')[-1][1])<1e-15)
