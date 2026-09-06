from fractions import Fraction as F


def one_draw_design(values, probabilities):
    y, pi = list(values), list(probabilities)
    if len(y)!=len(pi) or not 1 <= len(y) <= 30:
        raise ValueError('matching arrays with one to thirty units required')
    if any(type(v) not in (int,F) for v in y+pi):
        raise ValueError('rational values and probabilities required')
    y,pi = list(map(F,y)),list(map(F,pi))
    if any(p<=0 or p>1 for p in pi) or sum(pi,F(0))!=1:
        raise ValueError('strictly positive probabilities summing to one required')
    n = len(y)
    target = sum(y,F(0))/n
    naive = y
    ht = [v/(n*p) for v,p in zip(y,pi)]
    def moments(estimates):
        expectation = sum((p*v for p,v in zip(pi,estimates)),F(0))
        variance = sum((p*(v-expectation)**2 for p,v in zip(pi,estimates)),F(0))
        bias = expectation-target
        return expectation,bias,variance,variance+bias*bias
    return target,ht,moments(naive),moments(ht)


if __name__ == '__main__':
    target,outcomes,naive,ht=one_draw_design([0,2,8],[F(1,2),F(1,3),F(1,6)])
    print('population mean:',target)
    print('HT mean estimate by selected unit:',[str(x) for x in outcomes])
    print('naive: expectation, bias, variance, MSE:',*[str(x) for x in naive])
    print('HT: expectation, bias, variance, MSE:',*[str(x) for x in ht])
    equal=one_draw_design([0,2,8],[F(1,3)]*3)
    print('equal-probability expectations:',equal[2][0],equal[3][0])
