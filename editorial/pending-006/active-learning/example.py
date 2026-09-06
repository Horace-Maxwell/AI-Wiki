from fractions import Fraction as F
from functools import lru_cache


def pool_size(n):
    if type(n) is not int or not 1<=n<=9:
        raise ValueError('integer pool size from one to nine required')


def identify_threshold(n, oracle, budget=None):
    pool_size(n)
    if not callable(oracle):raise ValueError('a callable labeling oracle required')
    if budget is None:budget=n
    if type(budget) is not int or not 0<=budget<=n:
        raise ValueError('integer query budget from zero to pool size required')
    version=tuple(range(1,n+2));pool=list(range(1,n+1));trace=[]
    while len(version)>1 and len(trace)<budget:
        x=min(pool,key=lambda point:(abs(2*sum(point>=t for t in version)-len(version)),point))
        label=oracle(x)
        if type(label) is not int or label not in (0,1):raise ValueError('oracle must return integer zero or one')
        version=tuple(t for t in version if int(x>=t)==label)
        pool.remove(x);trace.append((x,label,len(version)))
    return version,trace,len(version)==1


def random_query_expectation(n):
    pool_size(n)
    @lru_cache(None)
    def expected(version,pool):
        if len(version)==1:return F(0)
        result=F(1)
        for x in pool:
            remaining=tuple(v for v in pool if v!=x)
            for label in (0,1):
                child=tuple(t for t in version if int(x>=t)==label)
                if child:result+=F(len(child),len(version)*len(pool))*expected(child,remaining)
        return result
    return expected(tuple(range(1,n+2)),tuple(range(1,n+1)))


if __name__=='__main__':
    n=7;costs=[]
    for truth in range(1,n+2):
        version,trace,done=identify_threshold(n,lambda x,t=truth:int(x>=t))
        costs.append(len(trace))
        if truth==5:print('threshold5 trace (query,label,candidates):',trace)
        if not done or version!=(truth,):raise AssertionError('incorrect noiseless identification')
    print('active costs for all eight thresholds:',costs)
    print('active uniform-prior mean:',F(sum(costs),len(costs)))
    print('random-without-replacement exact mean:',random_query_expectation(n))
    version,trace,done=identify_threshold(n,lambda x:int(x>=5),budget=1)
    print('one-query remaining thresholds:',version,'identified:',done)
