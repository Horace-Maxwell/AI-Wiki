from math import exp, log, log1p, isfinite


def binary_objective(logits, targets, positive_weight=1, reduction='mean'):
    logits=list(logits);targets=list(targets);c=positive_weight
    if not 1<=len(logits)==len(targets)<=128:
        raise ValueError('matching nonempty vectors of at most 128 elements required')
    if type(c) not in (int,float) or not isfinite(c) or not 0<c<=100:
        raise ValueError('positive finite weight at most 100 required')
    if reduction not in ('mean','sum'):raise ValueError('mean or sum required')
    if any(type(z) not in (int,float) or not isfinite(z) or abs(z)>1000 for z in logits):
        raise ValueError('bounded finite logits required')
    if any(type(y) not in (int,float) or not isfinite(y) or not 0<=y<=1 for y in targets):
        raise ValueError('targets in [0,1] required')
    values=[];gradients=[]
    for z,y in zip(logits,targets):
        e=exp(-abs(z));p=1/(1+e) if z>=0 else e/(1+e)
        q=e/(1+e) if z>=0 else 1/(1+e)
        softplus=log1p(e)
        values.append((1-y)*(max(z,0)+softplus)+c*y*(max(-z,0)+softplus))
        gradients.append((1-y)*p-c*y*q)
    divisor=len(values) if reduction=='mean' else 1
    return sum(values)/divisor,[g/divisor for g in gradients]


def fit_constant(targets, positive_weight=1):
    targets=list(targets)
    binary_objective([0]*len(targets),targets,positive_weight)
    if any(type(y) is not int or y not in (0,1) for y in targets):
        raise ValueError('constant fit uses hard binary integer labels')
    positives=sum(targets);negatives=len(targets)-positives
    if not positives or not negatives:raise ValueError('both classes needed for finite optimum')
    return log(positive_weight*positives/negatives)


if __name__=='__main__':
    y=[1,0,0,0]
    for c in (1,3):
        z=fit_constant(y,c);loss,grad=binary_objective([z]*4,y,c)
        p=1/(1+exp(-z))
        print('positive weight:',c,'fitted logit/probability/mean loss:',*[f'{v:.9f}' for v in (z,p,loss)],
              'shared-logit gradient:',f'{sum(grad):.9f}')
    mean,g=binary_objective([0]*4,y,3)
    total,_=binary_objective([0]*4,y,3,'sum')
    print('weighted per-element gradients:',g)
    print('mean by 4 elements:',f'{mean:.9f}','sum:',f'{total:.9f}',
          'alternative normalized by total class weight 6:',f'{total/6:.9f}')
