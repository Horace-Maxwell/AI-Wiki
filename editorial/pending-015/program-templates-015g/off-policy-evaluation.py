"""Original finite-trajectory off-policy estimators with independent model fitting.
Known logged propensities, two-stage Markov task, NumPy only; no deployment claim.
"""
import json
import numpy as np
GAMMA=.9
TARGET=np.array([[.2,.8],[.3,.7]])


def policy(p):
    p=np.asarray(p,dtype=float)
    if p.shape!=(2,2) or not np.isfinite(p).all() or np.any(p<0) or not np.allclose(p.sum(1),1,rtol=0,atol=1e-12):
        raise ValueError('Two finite action distributions required')
    return p


def overlap(target,behavior):
    target,behavior=policy(target),policy(behavior)
    if np.any((target>0)&(behavior==0)):raise ValueError('Target action lacks behavior support')


def generate(seed,n=64,behavior=None):
    mu=policy(np.array([[.7,.3],[.95,.05]]) if behavior is None else behavior)
    if isinstance(n,bool) or not isinstance(n,(int,np.integer)) or n<1:raise ValueError('Positive trajectory count required')
    rng=np.random.default_rng(seed);data=[]
    for _ in range(n):
        state=0;episode=[]
        while state!=2:
            action=int(rng.random()<mu[state,1]);prob=float(mu[state,action])
            if state==0:
                nxt,reward,done=(2,.4,True) if action==0 else (1,-.05,False)
            else:
                nxt,done=2,True
                reward=(1. if action==0 else -2.)+rng.choice([-1.,1.])
            episode.append((state,action,float(reward),nxt,done,prob));state=nxt
        data.append(episode)
    return data


def validate_episode(episode):
    if not episode or len(episode)>2:raise ValueError('Complete one/two-step episode required')
    expected=0
    for i,row in enumerate(episode):
        if len(row)!=6:raise ValueError('Malformed transition')
        s,a,r,nxt,done,p=row
        if s!=expected or s not in (0,1) or a not in (0,1) or not np.isfinite(r):raise ValueError('Invalid state/action/reward')
        if done not in (False,True) or bool(done)!=(nxt==2) or bool(done)!=(i==len(episode)-1):raise ValueError('Invalid true terminal boundary')
        if nxt not in (1,2) or not np.isfinite(p) or not 0<p<=1:raise ValueError('Invalid transition or logged probability')
        if nxt!=(1 if s==0 and a==1 else 2):raise ValueError('Transition violates the two-stage task')
        expected=nxt


def fit_q(data,target=TARGET):
    pi=policy(target)
    if not data:raise ValueError('Need separate fitting data')
    rows=[]
    for ep in data:validate_episode(ep);rows.extend(ep)
    q=np.zeros((3,2))
    for _ in range(2):
        values=np.r_[np.sum(pi*q[:2],axis=1),0.];new=q.copy()
        for s in (0,1):
            for a in (0,1):
                observed=[r+GAMMA*(0. if done else values[nxt]) for st,ac,r,nxt,done,p in rows if st==s and ac==a]
                if observed:new[s,a]=np.mean(observed)
        q=new
    return q  # Unobserved pairs retain a declared zero prior, not a proof of value0.


def per_episode(episode,target,q,propensity_model=None,clip=5.):
    validate_episode(episode);pi=policy(target);q=np.asarray(q,dtype=float)
    if q.shape!=(3,2) or not np.isfinite(q).all() or np.any(q[2]!=0):raise ValueError('Finite value table with terminal zeros required')
    if not np.isfinite(clip) or clip<=0:raise ValueError('Positive weight cap required')
    mu_hat=policy(propensity_model) if propensity_model is not None else None
    values=np.r_[np.sum(pi*q[:2],axis=1),0.]
    weight=1.;discount=1.;ret=0.;pdis=0.;dr=float(values[0])
    for s,a,r,nxt,done,logged in episode:
        denominator=logged if mu_hat is None else mu_hat[s,a]
        if denominator<=0:raise ValueError('Zero modeled probability for a logged action')
        weight*=pi[s,a]/denominator;ret+=discount*r;pdis+=discount*weight*r
        residual=r+GAMMA*(0. if done else values[nxt])-q[s,a]
        dr+=discount*weight*residual;discount*=GAMMA
    return dict(dm=float(values[0]),is_value=float(weight*ret),pdis=float(pdis),dr=float(dr),
                weight=float(weight),observed_return=float(ret),clipped_is=float(min(weight,clip)*ret))


def estimate(data,target,q,behavior,propensity_model=None):
    if not data:raise ValueError('Need evaluation trajectories')
    overlap(target,behavior)  # A simulator-known check; logs alone cannot certify all missing actions.
    rows=[per_episode(ep,target,q,propensity_model) for ep in data]
    weights=np.array([r['weight'] for r in rows]);total=float(weights.sum())
    means={k:float(np.mean([r[k] for r in rows])) for k in ('dm','is_value','pdis','dr','clipped_is','observed_return')}
    se={k:float(np.std([r[k] for r in rows],ddof=1)/np.sqrt(len(rows))) if len(rows)>1 else None for k in ('is_value','pdis','dr')}
    return dict(**means,wis=float(sum(r['weight']*r['observed_return'] for r in rows)/total) if total>0 else None,
        effective_sample_size=float(total**2/(weights@weights)) if total>0 else 0.,
        weight_mean=float(weights.mean()),max_weight=float(weights.max()),standard_errors=se,
        trajectories=len(rows),rows=rows)


def exact_value(target=TARGET):
    pi=policy(target)
    return float(pi[0,0]*.4+pi[0,1]*(-.05+GAMMA*(pi[1,0]*1.+pi[1,1]*-2.)))


def experiment(seed=0):
    mu=np.array([[.7,.3],[.95,.05]])
    training=generate(10000+seed,256,mu);evaluation=generate(seed,64,mu)
    q=fit_q(training);result=estimate(evaluation,TARGET,q,mu)
    counts=np.zeros((2,2),dtype=int)
    for ep in evaluation:
        for s,a,*_ in ep:counts[s,a]+=1
    return dict(seed=seed,target=TARGET.tolist(),behavior=mu.tolist(),
        fitting_trajectories=256,fitting_transitions=sum(map(len,training)),
        evaluation_transitions=sum(map(len,evaluation)),evaluation_counts=counts.tolist(),
        q_fitted=q.tolist(),true_target_value=exact_value(),true_behavior_value=exact_value(mu),estimates=result)


if __name__=='__main__':
    result=experiment();result['estimates'].pop('rows')
    print(json.dumps(result,indent=2))
