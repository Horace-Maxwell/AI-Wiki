from fractions import Fraction as F


def scalar(x):
    if type(x) not in (int,F) or abs(x)>32:raise ValueError('bounded rational required')
    return F(x)


def loss_gradient(table,ids,targets,pad=None):
    if not 1<=len(table)<=32 or not 1<=len(table[0])<=8:raise ValueError('bounded table required')
    d=len(table[0]);e=[tuple(scalar(v) for v in row) for row in table]
    if any(len(row)!=d for row in e):raise ValueError('rectangular table required')
    if not 1<=len(ids)<=32 or len(ids)!=len(targets):raise ValueError('matching nonempty positions and targets required')
    if any(type(i) is not int or not 0<=i<len(e) for i in ids):raise ValueError('valid integer indices required')
    if pad is not None and (type(pad) is not int or not 0<=pad<len(e)):raise ValueError('invalid padding index')
    targets=[tuple(scalar(v) for v in row) for row in targets]
    if any(len(row)!=d for row in targets):raise ValueError('target width mismatch')
    valid=[t for t,i in enumerate(ids) if i!=pad]
    if not valid:raise ValueError('at least one non-padding position required')
    output=[e[i] for i in ids];gradient=[[F(0)]*d for _ in e];loss=F(0)
    for t in valid:
        for j in range(d):
            error=output[t][j]-targets[t][j]
            loss+=error**2/(2*len(valid));gradient[ids[t]][j]+=error/len(valid)
    return output,loss,gradient


def train_step(table,ids,targets,rate,pad=None):
    rate=scalar(rate)
    if not 0<=rate<=1:raise ValueError('rate must be in [0,1]')
    _,loss,g=loss_gradient(table,ids,targets,pad)
    updated=[tuple(F(v)-rate*delta for v,delta in zip(row,grad)) for row,grad in zip(table,g)]
    return updated,loss,g


if __name__=='__main__':
    table=[(0,0),(1,-1),(2,1),(-1,2)]
    ids=[1,2,1,0];targets=[(0,0),(1,1),(2,0),(9,9)]
    updated,loss,g=train_step(table,ids,targets,F(1,2),pad=0)
    print('initial loss:',loss)
    print('gradient:',[[str(v) for v in row] for row in g])
    print('updated table:',[[str(v) for v in row] for row in updated])
    print('new loss:',loss_gradient(updated,ids,targets,pad=0)[1])
