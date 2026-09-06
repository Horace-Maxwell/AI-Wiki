from fractions import Fraction as F
from itertools import product
from math import sqrt
from random import Random


def xavier_parameters(fan_in, fan_out):
    if any(type(n) is not int or not 1<=n<=64 for n in (fan_in,fan_out)):
        raise ValueError('integer fans from 1 to 64 required')
    variance=F(2,fan_in+fan_out)
    return variance,sqrt(float(variance)),sqrt(3*float(variance))


def initialize(fan_in, fan_out, seed):
    _,_,bound=xavier_parameters(fan_in,fan_out)
    if type(seed) is not int or not 0<=seed<=1000000:raise ValueError('bounded integer seed required')
    rng=Random(seed)
    return [[rng.uniform(-bound,bound) for _ in range(fan_in)] for _ in range(fan_out)]


def exact_sign_variance(terms, scale):
    if type(terms) is not int or not 1<=terms<=8:raise ValueError('one to eight terms required')
    if type(scale) not in (int,F) or not 0<=scale<=4:raise ValueError('bounded rational scale required')
    values=[F(scale)*sum(signs) for signs in product((-1,1),repeat=terms)]
    mean=sum(values)/len(values)
    return sum((v-mean)**2 for v in values)/len(values)


if __name__=='__main__':
    variance,std,bound=xavier_parameters(2,6)
    print('fan_in2/fan_out6: variance',variance,'std',f'{std:.9f}','uniform bound',f'{bound:.9f}')
    print('exact sign-law forward/backward variances:',exact_sign_variance(2,F(1,2)),exact_sign_variance(6,F(1,2)))
    weights=initialize(2,6,7)
    print('uniform matrix shape:',len(weights),len(weights[0]),'first row:',*[f'{v:.9f}' for v in weights[0]])
    print('same seed reproduces matrix:',weights==initialize(2,6,7))
