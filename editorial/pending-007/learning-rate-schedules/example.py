from fractions import Fraction as F


def rate_at(t,kind='step',base=F(1,2),gamma=F(1,2),period=2,c=F(1,2)):
    base,gamma,c=F(base),F(gamma),F(c)
    if type(t) is not int or not 0<=t<=1000 or type(period) is not int or period<1:raise ValueError('bounded nonnegative counter and positive period required')
    if not 0<base<1 or not 0<gamma<=1 or c<0:raise ValueError('invalid schedule parameters')
    if kind=='constant':return base
    if kind=='step':return base*gamma**(t//period)
    if kind=='exponential':return base*gamma**t
    if kind=='inverse':return base/(1+c*t)
    raise ValueError('unknown schedule')


def train(updates=6,microbatches=3,clock='update',kind='step',start=0,theta=F(0)):
    if type(updates) is not int or not 0<=updates<=32 or type(microbatches) is not int or not 1<=microbatches<=8:raise ValueError('bounded update and accumulation counts required')
    if clock not in ('update','microbatch'):raise ValueError('unknown clock')
    theta=F(theta);rows=[]
    for t in range(start,start+updates):
        gradients=[theta-3 for _ in range(microbatches)]
        gradient=sum(gradients)/microbatches
        tick=t if clock=='update' else t*microbatches
        rate=rate_at(tick,kind);theta-=rate*gradient
        rows.append((tick,rate,theta))
    return rows


if __name__=='__main__':
    for kind in ('constant','step','exponential','inverse'):
        rows=train(kind=kind);print(kind,'rates:',[str(r[1]) for r in rows],'endpoint:',str(rows[-1][2]))
    wrong=train(clock='microbatch');print('microbatch-clock rates:',[str(r[1]) for r in wrong]);print('microbatch-clock endpoint:',str(wrong[-1][2]))
    prefix=train(updates=3);resumed=train(updates=3,start=3,theta=prefix[-1][2])
    print('resumed update clock matches:',resumed[-1]==train()[-1])
    print('32-step exponential endpoint:',round(float(train(updates=32,kind='exponential')[-1][2]),9))
