from fractions import Fraction as F
from itertools import product
from math import sqrt
from random import Random


def moment_audit(fan_in=2, weight_scale=1, alpha=0):
    if type(fan_in) is not int or not 1<=fan_in<=4:raise ValueError('fan from 1 to 4 required')
    if any(type(v) not in (int,F) or not 0<=v<=4 for v in (weight_scale,alpha)):
        raise ValueError('nonnegative bounded rational scale and slope required')
    scale=F(weight_scale);alpha=F(alpha);count=0
    sz=sz2=sh=sh2=active=F(0)
    for x in product((-1,1),repeat=fan_in):
        for signs in product((-1,1),repeat=fan_in):
            z=scale*sum(a*b for a,b in zip(x,signs))
            h=z if z>0 else alpha*z
            sz+=z;sz2+=z*z;sh+=h;sh2+=h*h;active+=int(z>0);count+=1
    mean=sh/count
    return dict(z_mean=sz/count,z_second=sz2/count,h_mean=mean,
                h_second=sh2/count,h_variance=sh2/count-mean*mean,active_probability=active/count)


def weight_variance(fan_in, alpha=0):
    if type(fan_in) is not int or not 1<=fan_in<=1024:raise ValueError('positive bounded fan required')
    if type(alpha) not in (int,F) or not 0<=alpha<=4:raise ValueError('bounded rational slope required')
    return F(2,fan_in)/(1+F(alpha)**2)


def gaussian_weights(fan_in, fan_out, seed, alpha=0):
    variance=weight_variance(fan_in,alpha)
    if type(fan_out) is not int or not 1<=fan_out<=64 or type(seed) is not int or not 0<=seed<=1000000:
        raise ValueError('bounded integer output fan and seed required')
    rng=Random(seed);std=sqrt(float(variance))
    return [[rng.gauss(0,std) for _ in range(fan_in)] for _ in range(fan_out)]


if __name__=='__main__':
    for scale,alpha in [(F(1),F(0)),(F(1,2),F(0)),(F(1),F(1,4))]:
        print('weight scale:',scale,'negative slope:',alpha)
        print('moments:',{key:str(value) for key,value in moment_audit(2,scale,alpha).items()})
    print('fan2 desired variance: ReLU',weight_variance(2),'slope1/4',weight_variance(2,F(1,4)))
    weights=gaussian_weights(2,3,7)
    print('Gaussian matrix shape:',len(weights),len(weights[0]),'first row:',*[f'{v:.9f}' for v in weights[0]])
