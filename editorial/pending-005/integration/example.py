from fractions import Fraction as F


def integrate(f,a,b,n,method='trapezoid'):
    if type(n) is not int or not 1 <= n <= 1000:
        raise ValueError('integer subdivision count in [1,1000] required')
    if method not in ('trapezoid','simpson') or (method == 'simpson' and n % 2):
        raise ValueError('Simpson requires even n; unknown methods are rejected')
    if type(a) not in (int,F) or type(b) not in (int,F):
        raise ValueError('integer or Fraction endpoints required')
    a,b=F(a),F(b)
    if a == b:
        return F(0)
    h=(b-a)/n
    total=F(0)
    for i in range(n+1):
        value=f(a+i*h)
        if type(value) not in (int,F):
            raise ValueError('integrand must return an integer or Fraction')
        if method == 'trapezoid':
            weight=F(1,2) if i in (0,n) else F(1)
        else:
            weight=F(1) if i in (0,n) else F(4 if i % 2 else 2)
        total+=weight*value
    return h*total/(3 if method == 'simpson' else 1)


if __name__ == '__main__':
    square=lambda x:x*x
    for n in (2,4,8):
        trap=integrate(square,0,1,n)
        simp=integrate(square,0,1,n,'simpson')
        assert trap-F(1,3) == F(1,6*n*n)
        assert simp == F(1,3)
        print('n='+str(n),'trapezoid='+str(trap),'Simpson='+str(simp))
    expectation=integrate(lambda x:2*x*x*x,0,1,4,'simpson')
    print('E[X^2] under density 2x:',expectation)
    assert expectation == F(1,2)
