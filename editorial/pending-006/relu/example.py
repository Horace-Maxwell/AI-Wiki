from fractions import Fraction as F


def objective(bias, alpha):
    if any(type(v) not in (int,F) or abs(v)>1000 for v in (bias,alpha)):
        raise ValueError('bounded rational bias and slope required')
    bias=F(bias);alpha=F(alpha)
    active=bias>0
    value=bias if active else alpha*bias
    slope=F(1) if active else alpha
    residual=value-1
    return value,residual*residual/2,residual*slope,residual*min(bias,0)


def fit_bias(alpha, steps=20):
    if type(steps) is not int or not 0<=steps<=20:
        raise ValueError('zero to 20 steps required')
    objective(-1,alpha);b=F(-1);history=[b]
    for _ in range(steps):
        b-=objective(b,alpha)[2]
        history.append(b)
    return history


if __name__=='__main__':
    for alpha in (F(0),F(1,4)):
        path=fit_bias(alpha)
        first=next((i for i,b in enumerate(path) if b>0),None)
        print('fixed slope:',alpha,'first positive bias step:',first,
              'final bias:',f'{float(path[-1]):.6f}','loss:',f'{float(objective(path[-1],alpha)[1]):.6f}')
    value,loss,db,da=objective(F(-1),F(1,4))
    print('initial value/loss/db/da:',value,loss,db,da)
    new_alpha=F(1,4)-F(1,4)*da
    print('slope-only PReLU step: alpha',new_alpha,'value/loss',*objective(-1,new_alpha)[:2])
