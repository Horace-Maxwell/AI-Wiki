from math import isfinite


def propagate(weights, labels, tol=1e-12, max_steps=5000):
    w=[list(row) for row in weights];n=len(w)
    if not 1<=n<=32 or any(len(row)!=n for row in w):
        raise ValueError('a square matrix with one to32 nodes required')
    if any(type(v) not in (int,float) or not isfinite(v) or not 0<=v<=10000 for row in w for v in row):
        raise ValueError('finite nonnegative weights at most10000 required')
    if any(w[i][i]!=0 or any(w[i][j]!=w[j][i] for j in range(n)) for i in range(n)):
        raise ValueError('symmetric weights and zero diagonal required')
    if type(labels) is not dict or not labels or any(type(i) is not int or not 0<=i<n or type(v) is not int or v not in (0,1) for i,v in labels.items()):
        raise ValueError('known binary labels keyed by node index required')
    if type(tol) not in (int,float) or not isfinite(tol) or not 1e-14<=tol<=1e-3 or type(max_steps) is not int or not 1<=max_steps<=5000:
        raise ValueError('bounded tolerance and sweep budget required')
    reached=set(labels);stack=list(labels)
    while stack:
        i=stack.pop()
        for j in range(n):
            if w[i][j]>0 and j not in reached:reached.add(j);stack.append(j)
    if len(reached)!=n:raise ValueError('every component must contain a labeled node')
    f=[float(labels.get(i,.5)) for i in range(n)];degree=list(map(sum,w))
    for step in range(max_steps):
        new=[float(labels[i]) if i in labels else sum(w[i][j]*f[j] for j in range(n))/degree[i] for i in range(n)]
        residual=max(abs(a-b) for a,b in zip(new,f));f=new
        if residual<=tol:return f,True,step+1,residual
    return f,False,max_steps,residual


def chain(shortcut=0):
    w=[[0]*5 for _ in range(5)]
    for i in range(4):w[i][i+1]=w[i+1][i]=1
    w[0][3]=w[3][0]=shortcut
    return w


if __name__=='__main__':
    for name,w in [('chain',chain()),('misleading shortcut',chain(10))]:
        f,done,steps,residual=propagate(w,{0:0,4:1})
        predicted=[int(v>.5) for v in f[1:4]]
        print(name,'scores:',*[f'{v:.12f}' for v in f])
        print('unlabeled predictions:',predicted,'errors:',sum(a!=b for a,b in zip(predicted,[0,0,1])))
        print('converged:',done,'sweeps:',steps,'residual:',f'{residual:.3g}')
    known={0:0,4:1}
    baseline=[known[min(known,key=lambda j:(abs(i-j),j))] for i in (1,2,3)]
    print('nearest labeled endpoint baseline errors:',sum(a!=b for a,b in zip(baseline,[0,0,1])))
