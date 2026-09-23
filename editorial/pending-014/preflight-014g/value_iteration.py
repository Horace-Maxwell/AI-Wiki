"""Original finite-MDP teaching program; Python 3.12 and NumPy 1.26.4."""
import json
import math
import numpy as np


def model():
    # States: entry, room, terminal. Actions: exit, advance/spin.
    P = np.array([[[0,0,1],[0,1,0]], [[0,0,1],[.4,.4,.2]], [[0,0,1],[0,0,1]]], float)
    rewards = np.array([[2,0],[4,1.6],[0,0]], float)
    return P, rewards


def validate(P, rewards, gamma):
    P, rewards = np.asarray(P,float), np.asarray(rewards,float)
    if P.ndim != 3 or P.shape[0] == 0 or P.shape[1] == 0 or P.shape[2] != P.shape[0]:
        raise ValueError('P must have shape (states, actions, states)')
    if rewards.shape != P.shape[:2] or not np.isfinite(P).all() or not np.isfinite(rewards).all():
        raise ValueError('finite P and state-action rewards required')
    if np.any(P < 0) or not np.allclose(P.sum(axis=2),1,rtol=0,atol=1e-12):
        raise ValueError('each transition row must be a probability distribution')
    if not math.isfinite(gamma) or not 0 <= gamma < 1:
        raise ValueError('gamma must be in [0, 1)')
    return P, rewards


def policy_matrix(actions, P):
    actions = np.asarray(actions)
    if actions.shape != (len(P),) or not np.issubdtype(actions.dtype,np.integer):
        raise ValueError('one integer action index per state required')
    if np.any(actions < 0) or np.any(actions >= P.shape[1]):
        raise ValueError('action outside the model')
    return np.eye(P.shape[1])[actions]


def policy_model(P, rewards, policy, gamma):
    P, rewards = validate(P,rewards,gamma)
    policy = np.asarray(policy,float)
    if policy.shape != P.shape[:2] or not np.isfinite(policy).all() or np.any(policy < 0):
        raise ValueError('finite nonnegative action probabilities required')
    if not np.allclose(policy.sum(axis=1),1,rtol=0,atol=1e-12):
        raise ValueError('policy rows must sum to one')
    return np.einsum('sa,san->sn',policy,P), np.sum(policy*rewards,axis=1)


def exact_value(P, rewards, policy, gamma):
    kernel, mean_reward = policy_model(P,rewards,policy,gamma)
    return np.linalg.solve(np.eye(len(P))-gamma*kernel,mean_reward)


def action_values(P, rewards, value, gamma):
    P,rewards = validate(P,rewards,gamma)
    value = np.asarray(value,float)
    if value.shape != (len(P),) or not np.isfinite(value).all():
        raise ValueError('one finite value per state required')
    return rewards+gamma*np.einsum('san,n->sa',P,value)



def value_iteration(P,rewards,gamma=.9,tolerance=1e-9,max_sweeps=10000,initial=None):
    P,rewards=validate(P,rewards,gamma)
    if not math.isfinite(tolerance) or tolerance<=0 or type(max_sweeps) is not int or max_sweeps<1:
        raise ValueError('positive tolerance and integer sweep budget required')
    v=np.zeros(len(P)) if initial is None else np.array(initial,float,copy=True)
    if v.shape!=(len(P),) or not np.isfinite(v).all():raise ValueError('finite initial values required')
    trace=[]
    for sweep in range(max_sweeps+1):
        q=action_values(P,rewards,v,gamma);updated=np.max(q,axis=1)
        residual=float(np.max(np.abs(updated-v)))
        actions=np.argmax(q,axis=1)
        trace.append(dict(sweep=sweep,values=v.tolist(),greedy_actions=actions.tolist(),
                          residual=residual,value_error_bound=residual/(1-gamma)))
        if residual/(1-gamma)<=tolerance:
            return dict(values=v.tolist(),actions=actions.tolist(),trace=trace,
                        value_error_bound=residual/(1-gamma),
                        greedy_policy_loss_bound=2*gamma*residual/(1-gamma)**2)
        if sweep==max_sweeps:raise RuntimeError('sweep budget exhausted before the error certificate')
        v=updated


def demo():
    P,r=model();result=value_iteration(P,r)
    exact=exact_value(P,r,policy_matrix(result['actions'],P),.9)
    trace=result.pop('trace');last=trace[-1]['sweep']
    result.update(sweeps=last,selected_trace=[x for x in trace if x['sweep'] in (0,1,2,3,4,10,20,last)],
                  exact_greedy_policy_value=exact.tolist())
    rows=[]
    for gamma in (0,.5,.9,.99):
        run=value_iteration(P,r,gamma)
        rows.append(dict(gamma=gamma,sweeps=run['trace'][-1]['sweep'],actions=run['actions'],values=run['values']))
    return dict(result=result,discount_comparison=rows)


if __name__ == '__main__':
    print(json.dumps(demo(),indent=2,allow_nan=False))
