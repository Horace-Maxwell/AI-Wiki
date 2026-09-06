import math
import random


def summarize(values):
    if type(values) not in (list,tuple) or not 2 <= len(values) <= 100000:
        raise ValueError('2 to 100000 observations required')
    if any(type(v) not in (int,float) or not math.isfinite(v) or not 0 <= v <= 1 for v in values):
        raise ValueError('finite observations in [0,1] required')
    n=len(values);mean=math.fsum(values)/n
    variance=math.fsum((v-mean)**2 for v in values)/(n-1)
    se=math.sqrt(variance/n)
    return mean,se,(mean-1.96*se,mean+1.96*se)


def estimate(n,seed):
    if type(n) is not int or not 2 <= n <= 100000:
        raise ValueError('integer sample size in [2,100000] required')
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError('integer seed in [0,2**32) required')
    rng=random.Random(seed)
    return summarize([rng.random()**2 for _ in range(n)])


if __name__ == '__main__':
    for n in [2000,8000]:
        mean,se,interval=estimate(n,2026)
        print('n='+str(n),'estimate='+format(mean,'.6f'),'estimated SE='+format(se,'.6f'),
              'approximate interval='+str(tuple(round(v,6) for v in interval)))
    print('exact integral:',format(1/3,'.6f'))
    print('ideal SE at n=2000:',format(math.sqrt(4/(45*2000)),'.6f'))
