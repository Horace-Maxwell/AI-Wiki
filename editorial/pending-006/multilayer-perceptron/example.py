from fractions import Fraction as F
from itertools import product


def layer(x, weights, bias, relu=False):
    x=list(x);weights=[list(row) for row in weights];bias=list(bias)
    if type(relu) is not bool or not 1<=len(x)<=32 or not 1<=len(weights)==len(bias)<=32:
        raise ValueError('bounded nonempty layer dimensions required')
    if any(len(row)!=len(x) for row in weights):
        raise ValueError('each row must match the input dimension')
    values=x+bias+[v for row in weights for v in row]
    if any(type(v) not in (int,F) or abs(v)>1000000 for v in values):
        raise ValueError('bounded rational values required')
    z=[sum((F(w)*a for w,a in zip(row,x)),F(b)) for row,b in zip(weights,bias)]
    return [max(F(0),v) for v in z] if relu else z


def xor_network(x, nonlinear=True):
    h=layer(x,[[1,-1],[-1,1]],[0,0],relu=nonlinear)
    return layer(h,[[1,1]],[0])[0]


if __name__=='__main__':
    for x in product((0,1),repeat=2):
        print('input:',x,'ReLU output:',xor_network(x),'identity output:',xor_network(x,False))
    print('off-corner input (1/4,3/4):',xor_network([F(1,4),F(3,4)]))
    print('trainable scalar slots in dense 2-2-1 architecture:',2*2+2+1*2+1)
