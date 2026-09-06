from fractions import Fraction as F
from itertools import product


def data(inputs, targets):
    inputs=[list(row) for row in inputs];targets=list(targets)
    if not 1<=len(inputs)<=32 or len(targets)!=len(inputs) or any(len(row)!=2 for row in inputs):
        raise ValueError('one to32 paired two-dimensional examples required')
    if any(type(x) is not int or x not in (-1,1) for row in inputs for x in row):
        raise ValueError('teaching inputs must have two coordinates in{-1,1}')
    if any(type(y) not in (int,F) or abs(y)>1000000 for y in targets):
        raise ValueError('bounded rational targets required')
    return inputs,list(map(F,targets))


def weights(values):
    values=list(values)
    if len(values)!=2 or any(type(v) not in (int,F) or abs(v)>1000000 for v in values):
        raise ValueError('two bounded rational weights required')
    return list(map(F,values))


def fit_linear(inputs, targets):
    x,y=data(inputs,targets);a=sum(row[0]**2 for row in x);b=sum(row[0]*row[1] for row in x);c=sum(row[1]**2 for row in x)
    d=sum(row[0]*v for row,v in zip(x,y));e=sum(row[1]*v for row,v in zip(x,y));det=a*c-b*b
    if det==0:raise ValueError('two weights are not uniquely identifiable from these inputs')
    return ((c*d-b*e)/det,(a*e-b*d)/det)


def frozen_head(representation, inputs, targets):
    u=weights(representation);x,y=data(inputs,targets);z=[sum(v*t for v,t in zip(u,row)) for row in x]
    denominator=sum(v*v for v in z)
    if denominator==0:raise ValueError('frozen feature is zero on every training input')
    head=sum(v*t for v,t in zip(z,y))/denominator
    return tuple(head*v for v in u)


def fine_tune(inputs, targets, start, steps=20, rate=F(1,2)):
    x,y=data(inputs,targets);w=weights(start)
    if type(steps) is not int or not 0<=steps<=100 or type(rate) not in (int,F) or not 0<rate<=F(1,2):
        raise ValueError('zero to100 steps and rational rate in(0,1/2] required')
    for _ in range(steps):
        residual=[sum(v*t for v,t in zip(w,row))-value for row,value in zip(x,y)]
        gradient=[sum(row[j]*r for row,r in zip(x,residual))/len(x) for j in range(2)]
        w=[v-F(rate)*g for v,g in zip(w,gradient)]
    return tuple(w)


def mse(inputs, targets, parameters):
    x,y=data(inputs,targets);w=weights(parameters)
    return sum((sum(v*t for v,t in zip(w,row))-value)**2 for row,value in zip(x,y))/len(x)


if __name__=='__main__':
    x=list(product((-1,1),repeat=2));source_y=[row[0] for row in x];target_y=[row[1] for row in x]
    source=fit_linear(x,source_y);frozen=frozen_head(source,x,target_y)
    tuned=fine_tune(x,target_y,source);scratch=fine_tune(x,target_y,(0,0))
    print('learned source representation:',*[str(v) for v in source])
    for name,w in [('unadapted source',source),('constant-zero baseline',(0,0)),('frozen feature with fitted head',frozen),('fine-tuned20 steps',tuned),('target-only20 steps',scratch)]:
        print(name,'target MSE:',mse(x,target_y,w))
    aligned=frozen_head(source,[(1,1)],[2])
    print('aligned target from one head-training example, four-point MSE:',mse(x,[2*row[0] for row in x],aligned))
