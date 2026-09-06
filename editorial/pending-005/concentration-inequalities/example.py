from fractions import Fraction as F
from math import comb,exp,ceil,log


def compare(n,epsilon):
    if type(n) is not int or not 1 <= n <= 200:
        raise ValueError('integer sample size in [1,200] required')
    if type(epsilon) not in (int,F) or not 0 < epsilon <= 1:
        raise ValueError('rational epsilon in (0,1] required')
    epsilon=F(epsilon)
    exact=sum((F(comb(n,k),2**n) for k in range(n+1)
               if abs(F(k,n)-F(1,2)) >= epsilon),F(0))
    chebyshev=min(F(1),F(1,4*n)/epsilon**2)
    hoeffding=min(1.0,2*exp(-2*n*float(epsilon)**2))
    return exact,chebyshev,hoeffding


if __name__ == '__main__':
    for epsilon in [F(1,5),F(3,10)]:
        exact,cheb,hoeff=compare(20,epsilon)
        print('epsilon='+str(epsilon),'exact='+format(float(exact),'.6f'),
              'Chebyshev='+format(float(cheb),'.6f'),'Hoeffding='+format(hoeff,'.6f'))
    required=ceil(log(2/0.05)/(2*0.1**2))
    print('Hoeffding sufficient n for epsilon=0.1, delta=0.05:',required)
    assert required==185
