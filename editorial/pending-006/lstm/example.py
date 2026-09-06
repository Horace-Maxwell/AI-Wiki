import math


def scalar(x):
    if type(x) not in (int,float) or not math.isfinite(x) or abs(x)>32:raise ValueError('finite scalar with magnitude at most 32 required')
    return float(x)


def sigmoid(x):
    if x>=0:return 1/(1+math.exp(-x))
    e=math.exp(x);return e/(1+e)


def cell(x,h,c,wi,wh,bias):
    x,h,c=[scalar(v) for v in (x,h,c)]
    wi,wh,bias=[tuple(scalar(v) for v in row) for row in (wi,wh,bias)]
    if any(len(row)!=4 for row in (wi,wh,bias)):raise ValueError('four coefficients in i,f,g,o order required')
    a=[u*x+v*h+b for u,v,b in zip(wi,wh,bias)]
    i,f,g,o=sigmoid(a[0]),sigmoid(a[1]),math.tanh(a[2]),sigmoid(a[3])
    new_c=f*c+i*g;t=math.tanh(new_c);new_h=o*t
    di=i*(1-i)*wh[0];df=f*(1-f)*wh[1];dg=(1-g*g)*wh[2];do=o*(1-o)*wh[3]
    dc_dh=c*df+g*di+i*dg;read=o*(1-t*t)
    jacobian=[[t*do+read*dc_dh,read*f],[dc_dh,f]]
    return dict(h=new_h,c=new_c,i=i,f=f,g=g,o=o,jacobian=jacobian)


def run(inputs,wi,wh,bias,h0=0,c0=0):
    if not 1<=len(inputs)<=32:raise ValueError('1 through 32 time steps required')
    h,c=h0,c0;history=[];total=[[1.,0.],[0.,1.]]
    for x in inputs:
        state=cell(x,h,c,wi,wh,bias);j=state['jacobian']
        total=[[sum(j[a][k]*total[k][b] for k in range(2)) for b in range(2)] for a in range(2)]
        history.append(state);h,c=state['h'],state['c']
    return history,total


if __name__=='__main__':
    biases=[0,math.log(3),math.log(3),0]
    history,jac=run([0,0,0],[0]*4,[0]*4,biases)
    for t,state in enumerate(history,1):
        print('step:',t,'i,f,g,o:',*[f'{state[k]:.6f}' for k in ('i','f','g','o')],
              'c,h:',f'{state["c"]:.9f}',f'{state["h"]:.9f}')
    print('dc3/dc0:',f'{jac[1][1]:.9f}','dh3/dc0:',f'{jac[0][1]:.9f}')
    print('twenty-step direct retention:',f'{(.75**20):.9f}')
