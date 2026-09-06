from math import exp, isfinite


def loss_gradient(parameters):
    p=list(parameters)
    if len(p)!=7 or any(type(v) not in (int,float) or not isfinite(v) or abs(v)>100 for v in p):
        raise ValueError('seven finite parameters in [-100,100] required')
    w=p[:2];b=p[2:4];v=p[4:6];c=p[6];gradient=[0.0]*7;loss=0.0
    for x,y in [(-1,-1),(1,1)]:
        hidden=[];slopes=[]
        for j in range(2):
            z=w[j]*x+b[j];e=exp(-abs(z))
            hidden.append(1/(1+e) if z>=0 else e/(1+e));slopes.append(e/(1+e)**2)
        residual=sum(vj*hj for vj,hj in zip(v,hidden))+c-y
        loss+=residual**2/4
        for j in range(2):
            gradient[j]+=residual*v[j]*slopes[j]*x/2
            gradient[2+j]+=residual*v[j]*slopes[j]/2
            gradient[4+j]+=residual*hidden[j]/2
        gradient[6]+=residual/2
    return loss,gradient


def train(parameters, steps=40):
    if type(steps) is not int or not 0<=steps<=40:raise ValueError('zero to 40 steps required')
    p=list(parameters);history=[(p.copy(),loss_gradient(p)[0])]
    for _ in range(steps):
        _,gradient=loss_gradient(p)
        p=[a-0.2*g for a,g in zip(p,gradient)]
        history.append((p.copy(),loss_gradient(p)[0]))
    return history


if __name__=='__main__':
    starts={'zero':[0]*7,'matched':[0.2,0.2,0,0,0.1,0.1,0],
            'different':[-0.5,0.5,0,0,-0.5,0.5,0]}
    for name,p in starts.items():
        path=train(p);final=path[-1][0]
        print(name,'initial/final loss:',f'{path[0][1]:.9f}',f'{path[-1][1]:.9f}',
              'hidden weights still equal:',final[0]==final[1])
    _,g=loss_gradient([0.2,0.2,0,0,0.1,0.3,0])
    print('same incoming, unequal outgoing: hidden-weight gradients:',*[f'{v:.9f}' for v in g[:2]])
