from fractions import Fraction as F


def warm_rate(t,base=F(2,5),length=4,mode='linear'):
    base=F(base)
    if type(t) is not int or not 0<=t<=1000 or type(length) is not int or not 0<=length<=1000:raise ValueError('bounded nonnegative integer counters required')
    if not 0<base<=1 or mode not in ('linear','constant','none','zero-start'):raise ValueError('valid base rate and mode required')
    if length==0 or mode=='none':return base
    if mode=='linear':return base*min(F(1),F(t+1,length))
    if mode=='zero-start':return base*min(F(1),F(t,length))
    return base/length if t<length else base


def fit(base=F(2,5),steps=12,mode='linear'):
    if type(steps) is not int or not 0<=steps<=64:raise ValueError('bounded integer steps required')
    theta=F(1);rows=[]
    for t in range(steps):
        rate=warm_rate(t,base,mode=mode);theta-=rate*4*theta
        rows.append((rate,theta,2*theta*theta))
    return rows


if __name__=='__main__':
    for mode in ('linear','constant','zero-start','none'):
        rows=fit(mode=mode);print(mode,'first five rates:',[str(r[0]) for r in rows[:5]],'12-step loss:',round(float(rows[-1][2]),9))
    for base in (F(2,5),F(3,5)):
        rows=fit(base);print('base',str(base),'position at updates 4 and 12:',str(rows[3][1]),round(float(rows[11][1]),9))
    print('first four linear rates sum:',str(sum(warm_rate(t) for t in range(4))))
