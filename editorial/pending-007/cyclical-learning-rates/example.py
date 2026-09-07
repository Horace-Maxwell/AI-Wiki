from fractions import Fraction as F


def rate_at(t,up=2,down=3,low=F(1,10),high=F(4,5),mode='triangular'):
    low,high=F(low),F(high)
    if type(t) is not int or not 0<=t<=10000 or any(type(v) is not int or not 1<=v<=1000 for v in (up,down)):raise ValueError('bounded integer clock and positive phase lengths required')
    if not 0<=low<=high<=1 or mode not in ('triangular','triangular2'):raise ValueError('ordered rates and supported mode required')
    cycle,phase=divmod(t,up+down)
    shape=F(phase,up) if phase<=up else 1-F(phase-up,down)
    amplitude=F(1) if mode=='triangular' else F(1,2**cycle)
    return low+(high-low)*amplitude*shape


def train(steps=10,mode='triangular',theta=F(1),start=0):
    if type(steps) is not int or not 0<=steps<=64:raise ValueError('bounded integer step count required')
    theta=F(theta);rows=[]
    for t in range(start,start+steps):
        rate=rate_at(t,mode=mode);theta-=4*rate*theta;rows.append((rate,theta,2*theta*theta))
    return rows


if __name__=='__main__':
    for mode in ('triangular','triangular2'):
        rows=train(mode=mode)
        print(mode,'rates:',[str(r[0]) for r in rows])
        print('five / ten-step position:',str(rows[4][1]),str(rows[9][1]))
        print('largest loss in first cycle:',str(max(r[2] for r in rows[:5])))
    print('first three triangular2 peaks:',[str(rate_at(t,mode='triangular2')) for t in (2,7,12)])
    print('zero start stays zero:',all(r[1]==0 for r in train(theta=0)))
