"""Original one-hidden-layer binary MADE teaching model; dense masked NumPy."""
import itertools,json
import numpy as np
D=4;H=6

def binary(x):
    a=np.asarray(x)
    if a.dtype.kind not in 'fiu' or a.ndim!=2 or a.shape[1]!=D or not 1<=len(a)<=20000 or not np.isfinite(a).all() or np.any((a!=0)&(a!=1)):raise ValueError('Use a nonempty batch of four-bit rows')
    return a.astype(float)

def order(value):
    a=np.asarray(value)
    if a.dtype.kind not in 'iu' or a.shape!=(D,) or set(a.tolist())!=set(range(D)):raise ValueError('Use a permutation of the four physical coordinate indices')
    return a.astype(int)

def masks(permutation=(0,1,2,3)):
    sequence=order(permutation);degree=np.empty(D,int);degree[sequence]=np.arange(1,D+1);hidden=np.tile(np.arange(1,D),2)
    return {'w':degree[:,None]<=hidden,'v':hidden[:,None]<degree,'a':degree[:,None]<degree},degree,hidden

def initialize(seed=11):
    if type(seed) is not int or not 0<=seed<2**32:raise ValueError('Invalid seed')
    rng=np.random.default_rng(seed)
    return dict(w=rng.normal(0,.2,(D,H)),v=rng.normal(0,.2,(H,D)),a=np.zeros((D,D)),b=np.zeros(H),c=np.zeros(D))

def parameters(p):
    shapes=dict(w=(D,H),v=(H,D),a=(D,D),b=(H,),c=(D,));result={}
    if not isinstance(p,dict) or set(p)!=set(shapes):raise ValueError('Invalid parameter keys')
    for k,shape in shapes.items():
        a=np.asarray(p[k])
        if a.dtype.kind not in 'fiu' or a.shape!=shape or not np.isfinite(a).all() or np.any((a< -20)|(a>20)):raise ValueError('Invalid bounded parameter array')
        result[k]=a.astype(float)
    return result

def objective(x,p,weights=None,permutation=(0,1,2,3)):
    x=binary(x);p=parameters(p);mask,degree,hidden=masks(permutation)
    if weights is None:weights=np.full(len(x),1/len(x))
    weights=np.asarray(weights)
    if weights.dtype.kind not in 'fiu' or weights.shape!=(len(x),) or not np.isfinite(weights).all() or np.any(weights<0) or not np.isclose(weights.sum(),1,rtol=0,atol=1e-12):raise ValueError('Invalid normalized row weights')
    w=p['w']*mask['w'];v=p['v']*mask['v'];a=p['a']*mask['a'];h=np.tanh(x@w+p['b']);z=h@v+x@a+p['c']
    prob=np.exp(-np.logaddexp(0,-z));losses=np.sum(np.logaddexp(0,z)-x*z,axis=1);dz=(prob-x)*weights[:,None]
    dh=(dz@v.T)*(1-h*h)
    grad=dict(w=(x.T@dh)*mask['w'],v=(h.T@dz)*mask['v'],a=(x.T@dz)*mask['a'],b=dh.sum(axis=0),c=dz.sum(axis=0))
    return dict(loss=float(weights@losses),log_joint=-losses,probabilities=prob,gradient=grad)

def all_states():return np.array(list(itertools.product([0,1],repeat=D)),float)

def target():
    x=all_states();return .5*np.prod(np.where(x[:,1:]==x[:,:-1],.9,.1),axis=1)

def fit(steps=500,rate=.25,permutation=(0,1,2,3)):
    if type(steps) is not int or not 0<=steps<=1000 or type(rate) not in (int,float) or not 0<rate<=.5:raise ValueError('Invalid training settings')
    p=initialize();x=all_states();weight=target();history=[]
    for i in range(steps+1):
        r=objective(x,p,weight,permutation);history.append(r['loss'])
        if i<steps:p={k:v-rate*r['gradient'][k] for k,v in p.items()}
    return dict(parameters=p,history=history)

def sample(p,count=4000,seed=7,permutation=(0,1,2,3)):
    sequence=order(permutation);parameters(p)
    if type(count) is not int or not 1<=count<=20000 or type(seed) is not int or not 0<=seed<2**32:raise ValueError('Invalid sampling bounds')
    x=np.zeros((count,D));rng=np.random.default_rng(seed)
    for j in sequence:
        prob=objective(x,p,permutation=sequence)['probabilities'][:,j]
        x[:,j]=rng.random(count)<prob
    return x

def leaky_identity(k=4.):
    if type(k) not in (int,float) or not 0<=k<=20:raise ValueError('Invalid identity strength')
    x=all_states();z=k*(2*x-1);score=np.exp(-np.sum(np.logaddexp(0,z)-x*z,axis=1))
    return dict(scores=score,total=float(score.sum()),per_row_reconstruction_nll=float(-np.log(score[0])))

def clean(x):
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean(v) for v in x]
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,np.generic):return x.item()
    return x

def demo():
    trained=fit();p=trained['parameters'];x=all_states();r=objective(x,p);q=np.exp(r['log_joint']);samples=sample(p);ids=(samples@np.array([8,4,2,1])).astype(int);mask,degree,hidden=masks()
    changed=x.copy();changed[:,2:]=1-changed[:,2:];other=objective(changed,p)
    reversed_order=(3,2,1,0);reversed_q=np.exp(objective(x,p,permutation=reversed_order)['log_joint'])
    return clean(dict(states=x,target=target(),distribution=q,total=q.sum(),training=dict(first=trained['history'][0],last=trained['history'][-1],history=trained['history'][::10]),parameters=p,parameter_count=sum(v.size for v in p.values()),active_weights={k:int(v.sum()) for k,v in mask.items()},masks=mask,degrees=degree,hidden_degrees=hidden,probabilities=r['probabilities'],causal_error=float(abs(r['probabilities'][:,:3]-other['probabilities'][:,:3]).max()),sampled=np.bincount(ids,minlength=16)/len(ids),samples_first=samples[:8],reversed_distribution=reversed_q,reversed_total=reversed_q.sum(),leaky=leaky_identity(),scope='Exact four-bit Markov target; same-distribution training, dense masked tanh MADE with direct connections. Reversed order reuses weights without retraining; no image or language benchmark.'))
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
