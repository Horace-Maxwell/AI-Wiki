from fractions import Fraction as F
from math import exp, isfinite


def backward(matrices, terminal):
    matrices=[[list(row) for row in a] for a in matrices];g=list(terminal)
    if len(matrices)>20 or len(g)!=2 or any(len(a)!=2 or any(len(row)!=2 for row in a) for a in matrices):
        raise ValueError('at most 20 two-by-two matrices and a two-vector required')
    entries=g+[v for a in matrices for row in a for v in row]
    if any(type(v) not in (int,F) or abs(v)>4 for v in entries):
        raise ValueError('rational entries bounded by 4 required')
    g=list(map(F,g))
    for a in reversed(matrices):
        g=[sum((F(a[i][j])*g[i] for i in range(2)),F(0)) for j in range(2)]
    return g


def sigmoid_chain(x, weight, depth):
    if type(depth) is not int or not 0<=depth<=20:raise ValueError('depth from zero to 20 required')
    if any(type(v) not in (int,float) or not isfinite(v) or abs(v)>4 for v in (x,weight)):
        raise ValueError('finite bounded input and weight required')
    derivative=1.0;h=float(x)
    for _ in range(depth):
        z=weight*(h-0.5);e=exp(-abs(z))
        h=1/(1+e) if z>=0 else e/(1+e)
        derivative*=weight*e/(1+e)**2
    return h,derivative


if __name__=='__main__':
    a=[[2,0],[0,F(1,2)]];b=[[F(1,2),0],[0,2]]
    for name,matrices,g in [('same, shrinking direction',[a]*10,[0,1]),
                            ('same, expanding direction',[a]*10,[1,0]),
                            ('alternating directions',[a,b]*5,[1,1])]:
        print(name,':',[str(v) for v in backward(matrices,g)])
    for weight in (2,4):
        value,derivative=sigmoid_chain(0.5,weight,20)
        print('centered sigmoid weight:',weight,'output:',value,'input derivative:',f'{derivative:.12g}')
