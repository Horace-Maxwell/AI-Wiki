"""Original finite arithmetic probes for 015b research; not six publication programs."""
from fractions import Fraction as F
import itertools
import json
import math


def bernoulli_kl(p,q):
    return p*math.log(p/q)+(1-p)*math.log((1-p)/(1-q))


def main():
    results={}
    # Two independent decisions, one reward at each time; objective E[a0+gamma*a1].
    gamma=F(9,10);p=F(1,2)
    correct=[F(0),F(0)];omitted=[F(0),F(0)]
    for a0,a1 in itertools.product([0,1],repeat=2):
        probability=F(1,4);returns=[F(a0)+gamma*a1,F(a1)]
        for t,a in enumerate([a0,a1]):
            omitted[t]+=probability*returns[t]*(a-p)
            correct[t]+=probability*gamma**t*returns[t]*(a-p)
    assert correct==[F(1,4),F(9,40)] and omitted==[F(1,4),F(1,4)]
    results['outer_discount']=dict(exact=list(map(str,correct)),omitted=list(map(str,omitted)))

    # Bernoulli-logit score a-p; deterministic reward a. A valid value baseline
    # preserves the mean but need not minimize variance of the gradient.
    p=F(4,5);prob=[1-p,p];scores=[-p,1-p]
    baseline_results={}
    for label,b in [('zero',F(0)),('value',p),('optimal',1-p),('inexact_critic',F(7,10))]:
        gradients=[(F(a)-b)*scores[a] for a in [0,1]]
        mean=sum(w*g for w,g in zip(prob,gradients))
        variance=sum(w*(g-mean)**2 for w,g in zip(prob,gradients))
        assert mean==F(4,25)
        baseline_results[label]=dict(baseline=str(b),mean=str(mean),variance=str(variance))
    assert baseline_results['zero']['variance']=='4/625'
    assert baseline_results['value']['variance']=='36/625'
    assert baseline_results['optimal']['variance']=='0'
    results['baseline_variance']=baseline_results
    results['inexact_terminal_critic']=dict(note='One-step terminal TD=r-V(s): an inexact state baseline still gives the exact expected policy gradient, though conditional advantage values shift.',**baseline_results['inexact_critic'])

    # Finite segment: count discount factors from t to T-1, then bootstrap at T.
    rewards=list(map(F,[1,2,3]));values=[F(1,5),F(2,5),F(3,5),F(4,5)]
    gamma,lam=F(9,10),F(4,5)
    deltas=[r+gamma*values[t+1]-values[t] for t,r in enumerate(rewards)]
    gae=[sum((gamma*lam)**k*deltas[t+k] for k in range(3-t)) for t in range(3)]
    recursive=[];carry=F(0)
    for delta in reversed(deltas):
        carry=delta+gamma*lam*carry;recursive.append(carry)
    assert gae==list(reversed(recursive))
    telescoped=sum(gamma**t*r for t,r in enumerate(rewards))+gamma**3*values[3]-values[0]
    assert sum(gamma**t*d for t,d in enumerate(deltas))==telescoped==F(14033,2500)
    assert gae==[F(67472,15625),F(5483,1250),F(78,25)]
    results['finite_gae']=dict(deltas=list(map(str,deltas)),advantages=list(map(str,gae)),lambda1=str(telescoped),
                             last_reward_exponent='T-t-1',bootstrap_exponent='T-t',last_residual_exponent='T-t-1')

    # A mean-state constraint can conceal a large change in a rare state.
    rare_kl=bernoulli_kl(.5,.99);average=.001*rare_kl
    assert average<.01<rare_kl
    results['mean_vs_max_kl']=dict(state_weights=[.999,.001],mean=average,maximum=rare_kl,limit=.01)

    # Direction matters beyond the expansion point, even though the two local
    # Bernoulli-logit Hessians coincide at the old policy.
    forward=bernoulli_kl(.8,.5);reverse=bernoulli_kl(.5,.8)
    assert not math.isclose(forward,reverse)
    theta=math.log(4);h=1e-4
    sigmoid=lambda x:1/(1+math.exp(-x))
    curvatures=[]
    for direction in ['old-new','new-old']:
        loss=lambda x:bernoulli_kl(.8,sigmoid(x)) if direction=='old-new' else bernoulli_kl(sigmoid(x),.8)
        curvature=(loss(theta+h)-2*loss(theta)+loss(theta-h))/h**2
        assert abs(curvature-.16)<1e-7
        curvatures.append(curvature)
    results['kl_direction']=dict(forward=forward,reverse=reverse,local_logit_curvatures=curvatures)

    # The clipped objective bounds an individual surrogate contribution,
    # not the parameter step or the resulting probability ratio.
    epsilon=F(1,5);clip=lambda r:max(1-epsilon,min(1+epsilon,r))
    clipped_rows={}
    for advantage in [F(-2),F(0),F(2)]:
        row=[]
        for ratio in [F(7,10),F(1),F(13,10)]:
            value=min(ratio*advantage,clip(ratio)*advantage)
            assert value<=ratio*advantage
            row.append(str(value))
        clipped_rows[str(advantage)]=row
    assert clipped_rows['2']==['7/5','2','12/5']
    assert clipped_rows['-2']==['-8/5','-2','-13/5']
    # At theta0=0, sampled action1 with advantage1 has dL/dtheta=0.5.
    theta_new=10*.5;ratio_new=sigmoid(theta_new)/.5
    assert ratio_new>1.98>1+float(epsilon)
    results['ppo_clipping']=dict(ratios=['7/10','1','13/10'],contributions=clipped_rows,
                                 one_large_gradient_step=theta_new,resulting_ratio=ratio_new,
                                 actual_kl=bernoulli_kl(.5,sigmoid(theta_new)))
    print(json.dumps(dict(status='passed',scope='Seven finite research probes; exact fractions where applicable. No upstream execution, RL benchmark or convergence proof.',results=results),indent=2,allow_nan=False))


if __name__=='__main__':main()
