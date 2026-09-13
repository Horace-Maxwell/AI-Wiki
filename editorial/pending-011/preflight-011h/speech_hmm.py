"""Left-to-right Gaussian HMM with an explicit final exit and EM statistics.

One scalar feature per frame, one Gaussian per state; no acoustic corpus or
lexicon. Continuous densities are not class posterior probabilities.
"""
import itertools,json,math
import numpy as np


def logsum(values):
    a=np.asarray(values,float);m=float(np.max(a))
    return m+float(np.log(np.exp(a-m).sum())) if np.isfinite(m) else -np.inf


def model(means,variances,stay):
    if any(np.iscomplexobj(x) for x in (means,variances,stay)):raise ValueError('Real parameters required')
    mu=np.asarray(means,float);var=np.asarray(variances,float);p=np.asarray(stay,float)
    if mu.ndim!=1 or not 1<=len(mu)<=4 or var.shape!=mu.shape or p.shape!=mu.shape or not all(np.isfinite(x).all() for x in (mu,var,p)) or (abs(mu)>20).any() or (var<1e-4).any() or (var>100).any() or (p<.05).any() or (p>.95).any():raise ValueError('Use 1–4 states, bounded means/variances and stay probabilities .05–.95')
    S=len(mu);q=np.zeros((S,S));np.fill_diagonal(q,p)
    for s in range(S-1):q[s,s+1]=1-p[s]
    exit=np.zeros(S);exit[-1]=1-p[-1]
    return dict(means=mu,variances=var,stay=p,transition=q,exit=exit)


def infer(values,parameters):
    if np.iscomplexobj(values):raise ValueError('Real observations required')
    x=np.asarray(values,float);p=model(parameters['means'],parameters['variances'],parameters['stay']);S=len(p['means'])
    if x.ndim!=1 or not S<=len(x)<=12 or not np.isfinite(x).all() or (abs(x)>20).any():raise ValueError('Use enough bounded scalar frames to visit every state, at most12')
    T=len(x);em=-.5*(np.log(2*np.pi*p['variances'])[None,:]+(x[:,None]-p['means'])**2/p['variances']);q=p['transition'];lq=np.full_like(q,-np.inf);np.log(q,out=lq,where=q>0)
    a=np.full((T,S),-np.inf);a[0,0]=em[0,0];v=a.copy();parent=np.zeros((T,S),int)
    for t in range(1,T):
        for s in range(S):
            a[t,s]=em[t,s]+logsum(a[t-1]+lq[:,s]);scores=v[t-1]+lq[:,s];parent[t,s]=int(np.argmax(scores));v[t,s]=scores[parent[t,s]]+em[t,s]
    end=np.full(S,-np.inf);end[-1]=math.log(p['exit'][-1]);z=logsum(a[-1]+end);b=np.full_like(a,-np.inf);b[-1]=end
    for t in range(T-2,-1,-1):
        for s in range(S):b[t,s]=logsum(lq[s]+em[t+1]+b[t+1])
    gamma=np.exp(a+b-z);xi=np.array([np.exp(a[t,:,None]+lq+em[t+1,None,:]+b[t+1,None,:]-z) for t in range(T-1)]).reshape(T-1,S,S)
    path=[S-1]
    for t in range(T-1,0,-1):path.append(int(parent[t,path[-1]]))
    return dict(log_likelihood=float(z),viterbi_log_joint=float(v[-1,-1]+end[-1]),path=path[::-1],posterior=gamma.tolist(),transition_posterior=xi.tolist(),emission_density=np.exp(em).tolist())


def enumerate_paths(values,parameters):
    # Nondecreasing paths are determined by positive state durations.
    p=model(parameters['means'],parameters['variances'],parameters['stay']);x=np.asarray(values,float);infer(x,p);T=len(x);S=len(p['means']);rows=[]
    for cuts in itertools.combinations(range(1,T),S-1):
        lengths=np.diff([0,*cuts,T]);states=np.repeat(np.arange(S),lengths);weight=math.log(p['exit'][-1])
        for t,s in enumerate(states):
            weight+=-.5*(math.log(2*np.pi*p['variances'][s])+(x[t]-p['means'][s])**2/p['variances'][s])
            if t:weight+=math.log(p['transition'][states[t-1],s])
        rows.append(dict(states=states.tolist(),log_joint=float(weight)))
    return dict(paths=rows,log_likelihood=logsum([r['log_joint'] for r in rows]))


def em_step(values,parameters):
    x=np.asarray(values,float);p=model(parameters['means'],parameters['variances'],parameters['stay']);r=infer(x,p);gamma=np.array(r['posterior']);xi=np.array(r['transition_posterior']);mass=gamma.sum(axis=0)
    if (mass<1e-10).any():raise ValueError('Insufficient occupancy for a stable update')
    means=(gamma*x[:,None]).sum(axis=0)/mass;variances=np.clip((gamma*(x[:,None]-means)**2).sum(axis=0)/mass,1e-4,100)
    counts=xi.sum(axis=0);self_counts=np.diag(counts);depart=counts.sum(axis=1);depart[-1]+=1 # final exit occurs once in every accepted path
    stay=np.clip(self_counts/depart,.05,.95);updated=model(means,variances,stay)
    return updated,dict(before=r['log_likelihood'],after=infer(x,updated)['log_likelihood'])


def demo():
    x=[-.2,.1,1.,1.2,2.1,1.9];p=model([0,1,2],[.3,.3,.3],[.55,.6,.65]);r=infer(x,p);ex=enumerate_paths(x,p);trained=p;history=[r['log_likelihood']]
    for _ in range(4):trained,step=em_step(x,trained);history.append(step['after'])
    duration=np.arange(1,7);stay=.6;mass=(stay**(duration-1))*(1-stay)
    return dict(observations=x,means=p['means'].tolist(),variances=p['variances'].tolist(),stay=p['stay'].tolist(),inference=r,enumeration=ex,training_log_likelihood=history,trained_means=trained['means'].tolist(),trained_variances=trained['variances'].tolist(),duration=dict(stay=stay,lengths=duration.tolist(),probabilities=mass.tolist(),mean=1/(1-stay),tail_after_six=stay**6),density_peak=float(1/math.sqrt(2*np.pi*.01)))


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
