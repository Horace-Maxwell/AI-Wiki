"""Finite Markov speculative sampler; target scoring is serial Python, not a speed benchmark."""
import json
import numpy as np


def distribution(p):
    p=np.asarray(p,dtype=float)
    if p.ndim!=1 or not len(p) or not np.isfinite(p).all() or (p<0).any() or not np.isclose(p.sum(),1,rtol=0,atol=1e-12):
        raise ValueError('A finite normalized probability vector is required')
    return p/p.sum()


def correction(target,draft):
    p,q=distribution(target),distribution(draft)
    if p.shape!=q.shape:raise ValueError('Common vocabulary required')
    accepted=np.minimum(p,q);residual=np.maximum(p-q,0)
    reject=float(residual.sum())
    return accepted, None if reject==0 else residual/reject


def models():
    p0=np.array([.5,.3,.2]);q0=np.array([.2,.5,.3])
    p=np.array([[.55,.25,.2],[.2,.6,.2],[.3,.2,.5]])
    q=np.array([[.4,.35,.25],[.25,.4,.35],[.4,.25,.35]])
    return (p0,p),(q0,q)


def probabilities(model,prefix):
    return model[0] if not prefix else model[1][prefix[-1]]


def step(prefix,target,draft,gamma,rng):
    if type(gamma) is not int or gamma<1:raise ValueError('Positive integer lookahead required')
    guesses=[];qs=[]
    for _ in range(gamma):
        q=distribution(probabilities(draft,prefix+guesses));qs.append(q)
        guesses.append(int(rng.choice(len(q),p=q)))
    # A real Transformer can score these known prefixes in one causal forward pass.
    ps=[distribution(probabilities(target,prefix+guesses[:i])) for i in range(gamma+1)]
    accepted=[]
    for i,x in enumerate(guesses):
        if rng.random()<min(1.,ps[i][x]/qs[i][x]):
            accepted.append(x)
        else:
            _,r=correction(ps[i],qs[i])
            if r is None:raise ArithmeticError('Rejected equal distributions')
            return accepted+[int(rng.choice(len(r),p=r))],len(accepted)
    p=ps[-1]
    return accepted+[int(rng.choice(len(p),p=p))],len(accepted)


def generate(target,draft,length,gamma,rng):
    if type(length) is not int or length<1:raise ValueError('Positive integer output length required')
    prefix=[];iterations=0;accepted=0
    while len(prefix)<length:
        emitted,n=step(prefix,target,draft,gamma,rng)
        prefix+=emitted;iterations+=1;accepted+=n
    return prefix[:length],dict(iterations=iterations,accepted=accepted)


def ideal_gain(alpha,gamma,draft_cost):
    if not 0<=alpha<=1 or type(gamma) is not int or gamma<1 or not np.isfinite(draft_cost) or draft_cost<0:
        raise ValueError('Invalid acceptance/cost assumptions')
    return sum(alpha**i for i in range(gamma+1))/(1+gamma*draft_cost)


def demo():
    target,draft=models();a,r=correction(target[0],draft[0]);rng=np.random.default_rng(43)
    samples=4000;counts=np.zeros(3);iterations=0
    for _ in range(samples):
        sequence,stats=generate(target,draft,4,2,rng);counts[sequence[-1]]+=1;iterations+=stats['iterations']
    return dict(target=target[0].tolist(),draft=draft[0].tolist(),accepted_mass=a.tolist(),
                acceptance=float(a.sum()),residual=r.tolist(),exact_one_step=(a+(1-a.sum())*r).tolist(),
                last_target=(target[0]@np.linalg.matrix_power(target[1],3)).tolist(),
                last_empirical=(counts/samples).tolist(),samples=samples,
                iterations_per_four_tokens=iterations/samples,
                gain=[dict(gamma=g,value=ideal_gain(.7,g,.1)) for g in range(1,9)],
                scope='Fixed length, no EOS; cost curve assumes iid acceptance and constant batched target latency')


if __name__=='__main__':print(json.dumps(demo()))
