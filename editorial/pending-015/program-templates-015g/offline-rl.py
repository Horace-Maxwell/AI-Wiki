"""Original fixed-data tabular FQI/CQL(H) teaching example; NumPy only.
No new interactions during fitting; not the paper's QR-DQN or SAC experiments.
"""
import json
import numpy as np
GAMMA = .9


def positive_int(n):
    if isinstance(n, bool) or not isinstance(n, (int, np.integer)) or n < 1:
        raise ValueError('Expected a positive integer')
    return int(n)


def step(state, action, unknown_reward=-2.):
    if state not in (0, 1) or action not in (0, 1): raise ValueError('Invalid nonterminal decision')
    if state == 0: return (2, .4, True) if action == 0 else (1, 0., False)
    return 2, (1. if action == 0 else float(unknown_reward)), True


def collect(seed, episodes=64, rare=.05):
    if not np.isfinite(rare) or not 0 <= rare <= 1: raise ValueError('Invalid probability')
    rng = np.random.default_rng(seed); rows=[]
    for _ in range(positive_int(episodes)):
        state=0
        while state != 2:
            probability = .3 if state == 0 else rare
            action = int(rng.random() < probability)
            nxt,reward,done = step(state,action)
            rows.append((state,action,reward,nxt,done));state=nxt
    return np.asarray(rows,dtype=float)


def validate(data):
    d=np.asarray(data,dtype=float)
    if d.ndim != 2 or d.shape[1] != 5 or len(d) == 0 or not np.isfinite(d).all():
        raise ValueError('Nonempty finite transition table required')
    if not np.isin(d[:,0],[0,1]).all() or not np.isin(d[:,1],[0,1]).all() or not np.isin(d[:,3],[1,2]).all():
        raise ValueError('Invalid states or actions')
    if not np.isin(d[:,4],[0,1]).all() or not np.array_equal(d[:,4] == 1,d[:,3] == 2):
        raise ValueError('Explicit true terminal mask required')
    expected=np.where((d[:,0]==0)&(d[:,1]==1),1,2)
    if not np.array_equal(d[:,3],expected):raise ValueError('Transition violates the two-stage task')
    return d


def statistics(data):
    d=validate(data);counts=np.zeros((2,2),dtype=int)
    np.add.at(counts,(d[:,0].astype(int),d[:,1].astype(int)),1)
    return counts


def targets(data, q, supported=False):
    d=validate(data);nxt=d[:,3].astype(int);done=d[:,4].astype(bool)
    values=q.max(1).copy()
    if supported:
        counts=statistics(d)
        for state in (0,1):
            mask=counts[state]>0
            if np.any((nxt==state)&~done) and not mask.any():
                raise ValueError('No supported successor action for this backup')
            values[state]=float(q[state,mask].max()) if mask.any() else 0.
    values[2]=0.
    return d[:,2]+GAMMA*np.where(done,0.,values[nxt])


def loss_gradient(q, data, target, alpha):
    d=validate(data);target=np.asarray(target,dtype=float)
    if q.shape != (3,2) or target.shape != (len(d),) or not np.isfinite(q).all() or not np.isfinite(target).all():
        raise ValueError('Finite table and target required')
    if not np.isfinite(alpha) or alpha<0: raise ValueError('Nonnegative alpha required')
    counts=statistics(d);frequency=counts/len(d);state_frequency=frequency.sum(1)
    s,a=d[:,0].astype(int),d[:,1].astype(int);residual=q[s,a]-target
    gradient=np.zeros_like(q);np.add.at(gradient,(s,a),residual/len(d))
    maximum=q[:2].max(1,keepdims=True);e=np.exp(q[:2]-maximum);prob=e/e.sum(1,keepdims=True)
    logsum=maximum[:,0]+np.log(e.sum(1))
    penalty=float(state_frequency@logsum-np.sum(frequency*q[:2]))
    gradient[:2]+=alpha*(state_frequency[:,None]*prob-frequency)
    return float(.5*np.mean(residual**2)+alpha*penalty),gradient


def fit(data, alpha=0., outer=24, inner=80, learning_rate=.2, initial=2.):
    d=validate(data)
    if not np.isfinite(learning_rate) or learning_rate<=0 or not np.isfinite(initial): raise ValueError('Invalid optimizer')
    q=np.full((3,2),float(initial));q[2]=0.
    for _ in range(positive_int(outer)):
        y=targets(d,q)  # Fixed target throughout the inner optimization.
        for _ in range(positive_int(inner)):
            _,gradient=loss_gradient(q,d,y,alpha);q-=learning_rate*gradient
    return q


def supported_fqi(data, rounds=4):
    d=validate(data);counts=statistics(d);q=np.zeros((3,2))
    for _ in range(positive_int(rounds)):
        y=targets(d,q,supported=True)
        for state in (0,1):
            for action in (0,1):
                mask=(d[:,0]==state)&(d[:,1]==action)
                if mask.any():q[state,action]=y[mask].mean()
    policy=[]
    for state in (0,1):
        mask=counts[state]>0
        policy.append(int(np.argmax(np.where(mask,q[state],-np.inf))) if mask.any() else None)
    return q,policy


def real_value(policy, unknown_reward=-2.):
    state=0;value=0.;discount=1.
    while state!=2:
        action=policy[state]
        if action is None:raise ValueError('Policy abstains at a reached state')
        state,reward,_=step(state,action,unknown_reward);value+=discount*reward;discount*=GAMMA
    return value


def experiment(seed=0, rare=.05):
    d=collect(seed,rare=rare);counts=statistics(d);methods=[]
    for alpha in (0.,.1,1.):
        q=fit(d,alpha);policy=q[:2].argmax(1).tolist()
        methods.append(dict(method='fqi' if alpha==0 else 'cql',alpha=alpha,q=q[:2].tolist(),
            policy=policy,predicted_start=float(q[0].max()),real_return=real_value(policy),
            gradient_steps=24*80,transition_targets=24*len(d)))
    q,policy=supported_fqi(d)
    methods.append(dict(method='supported',q=q[:2].tolist(),policy=policy,real_return=real_value(policy)))
    policy=counts.argmax(1).tolist()
    methods.append(dict(method='behavior-cloning',policy=policy,real_return=real_value(policy)))
    return dict(seed=seed,rare_probability=rare,episodes=64,real_transitions=len(d),counts=counts.tolist(),
        methods=methods,optimal_real_return=max(real_value([a,b]) for a in (0,1) for b in (0,1)))


if __name__=='__main__':
    print(json.dumps(experiment(),indent=2))
