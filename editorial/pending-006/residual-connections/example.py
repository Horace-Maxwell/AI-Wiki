from fractions import Fraction as F


def rational(x):
    if type(x) not in (int,F) or abs(x)>1000:raise ValueError('bounded rational required')
    return F(x)


def merge(x, branch, projection=None):
    x=tuple(rational(v) for v in x);branch=tuple(rational(v) for v in branch)
    if not 1<=len(x)<=8 or not 1<=len(branch)<=8:raise ValueError('short nonempty vectors required')
    if projection is None:
        if len(x)!=len(branch):raise ValueError('identity skip requires matching dimensions')
        skip=x
    else:
        rows=[tuple(rational(v) for v in row) for row in projection]
        if len(rows)!=len(branch) or any(len(row)!=len(x) for row in rows):raise ValueError('projection must map input to branch shape')
        skip=tuple(sum((a*b for a,b in zip(row,x)),F(0)) for row in rows)
    return tuple(a+b for a,b in zip(skip,branch))


def loss_grad(a,b):
    a,b=rational(a),rational(b);loss=da=db=F(0)
    for x in (-2,-1,1,2):
        residual=b*x+a*x*x-(x+F(1,4)*x*x)
        loss+=residual**2/8;da+=residual*x*x/4;db+=residual*x/4
    return loss,da,db


def fit(steps=5,b0=1,learn_skip=False):
    if type(steps) is not int or not 0<=steps<=32 or type(learn_skip) is not bool:raise ValueError('bounded step count and Boolean policy required')
    a,b=F(0),rational(b0);trace=[(0,a,b,loss_grad(a,b)[0])]
    for step in range(1,steps+1):
        _,da,db=loss_grad(a,b);a-=da/17
        if learn_skip:b-=db/17
        trace.append((step,a,b,loss_grad(a,b)[0]))
    return trace


if __name__=='__main__':
    for row in fit():print('step,a,b,loss:',tuple(str(v) for v in row))
    matched=fit(b0=1,learn_skip=True);zero=fit(b0=0,learn_skip=True)
    print('matched learned-skip trajectory equals fixed identity:',matched==fit())
    print('zero-start learned-skip final loss:',f'{float(zero[-1][3]):.9f}')
    print('projected merge:',tuple(str(v) for v in merge((2,-1),(F(1,2),1,F(-1,2)),((1,0),(0,1),(1,1)))))
