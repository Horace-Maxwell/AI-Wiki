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



def iterative_evaluation(P,rewards,policy,gamma=.9,tolerance=1e-9,max_sweeps=10000,mode='synchronous',initial=None):
    kernel,mean_reward = policy_model(P,rewards,policy,gamma)
    if not math.isfinite(tolerance) or tolerance <= 0 or type(max_sweeps) is not int or max_sweeps < 1:
        raise ValueError('positive tolerance and integer sweep budget required')
    if mode not in ('synchronous','in-place'):
        raise ValueError('unknown update mode')
    v = np.zeros(len(P)) if initial is None else np.array(initial,float,copy=True)
    if v.shape != (len(P),) or not np.isfinite(v).all():
        raise ValueError('one finite initial value per state required')
    trace=[]
    for sweep in range(max_sweeps+1):
        residual=float(np.max(np.abs(mean_reward+gamma*kernel@v-v)))
        trace.append(dict(sweep=sweep,value=v.tolist(),residual=residual,error_bound=residual/(1-gamma)))
        if residual/(1-gamma) <= tolerance:
            return v,trace
        if sweep == max_sweeps:
            raise RuntimeError('sweep budget exhausted before the requested error certificate')
        if mode == 'synchronous':
            v = mean_reward+gamma*kernel@v
        else:
            for s in range(len(v)):
                v[s] = mean_reward[s]+gamma*kernel[s]@v


def demo():
    P,r=model();policy=policy_matrix([1,1,0],P);rows=[]
    for mode in ['synchronous','in-place']:
        v,trace=iterative_evaluation(P,r,policy,mode=mode)
        exact=exact_value(P,r,policy,.9)
        rows.append(dict(mode=mode,sweeps=trace[-1]['sweep'],value=v.tolist(),exact=exact.tolist(),
                         actual_error=float(np.max(np.abs(v-exact))),certificate=trace[-1]['error_bound'],
                         trace=[x for x in trace if x['sweep'] in (0,1,2,5,10,20,trace[-1]['sweep'])]))
    return dict(policy=policy.tolist(),methods=rows)


if __name__ == '__main__':
    print(json.dumps(demo(),indent=2,allow_nan=False))
