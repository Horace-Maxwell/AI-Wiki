from fractions import Fraction as F


def scalar(x):
    if type(x) not in (int,F) or abs(x)>32:raise ValueError('bounded rational required')
    return F(x)


def trace_network(inputs,layers):
    values=[scalar(x) for x in inputs];n=len(values)
    if not 1<=n<=32 or not 0<=len(layers)<=8:raise ValueError('bounded input and layer count required')
    coefficients=[[F(int(i==j)) for j in range(n)] for i in range(n)]
    supports=[{i} for i in range(n)];span=jump=1;left=0
    for kernel,stride,dilation,pad in layers:
        kernel=[scalar(w) for w in kernel]
        if not 1<=len(kernel)<=5:raise ValueError('kernel length must be 1 through 5')
        if any(type(v) is not int for v in (stride,dilation,pad)) or not 1<=stride<=4 or not 1<=dilation<=4 or not 0<=pad<=8:raise ValueError('invalid bounded geometry')
        effective=1+dilation*(len(kernel)-1);count=1+(len(values)+2*pad-effective)//stride
        if not 1<=count<=64:raise ValueError('output size outside teaching contract')
        new_values=[];new_coefficients=[];new_supports=[]
        for t in range(count):
            value=F(0);row=[F(0)]*n;support=set()
            for j,w in enumerate(kernel):
                index=t*stride-pad+j*dilation
                if 0<=index<len(values):
                    value+=w*values[index];support.update(supports[index])
                    for i,c in enumerate(coefficients[index]):row[i]+=w*c
            new_values.append(value);new_coefficients.append(row);new_supports.append(support)
        left-=pad*jump;span+=(effective-1)*jump;jump*=stride
        values,coefficients,supports=new_values,new_coefficients,new_supports
    return dict(values=values,coefficients=coefficients,supports=supports,span=span,jump=jump,left=left)


if __name__=='__main__':
    cases=[('strided boundary',list(range(8)),[([1,1,1],2,1,1),([1,1],1,1,0)]),
           ('dilation holes',list(range(7)),[([1,1],1,2,0)]*2),
           ('binomial influence',list(range(1,8)),[([1,2,1],1,1,0)]*3),
           ('cancellation',[1,2,3],[([1,1],1,1,0),([1,-1],1,1,0)])]
    for name,inputs,layers in cases:
        r=trace_network(inputs,layers)
        print(name,'span/jump/left:',r['span'],r['jump'],r['left'])
        print('first output:',r['values'][0],'potential inputs:',sorted(r['supports'][0]))
        print('input derivative:',[str(c) for c in r['coefficients'][0]])
