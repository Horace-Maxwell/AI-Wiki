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



def improve(q,actions,tie_tolerance=0.0):
    q=np.asarray(q,float);actions=np.asarray(actions)
    if q.ndim != 2 or not q.size or not np.isfinite(q).all():
        raise ValueError('finite state-action scores required')
    if actions.shape != (len(q),) or not np.issubdtype(actions.dtype,np.integer) or np.any(actions<0) or np.any(actions>=q.shape[1]):
        raise ValueError('valid current actions required')
    if not math.isfinite(tie_tolerance) or tie_tolerance < 0:
        raise ValueError('nonnegative finite tie tolerance required')
    best=np.argmax(q,axis=1);indices=np.arange(len(q))
    # Retain the incumbent on exact or declared near ties.
    return np.where(q[indices,best]>q[indices,actions]+tie_tolerance,best,actions)


def policy_iteration(P,rewards,gamma=.9,initial=None,tie_tolerance=1e-12,max_rounds=100):
    P,rewards=validate(P,rewards,gamma)
    if type(max_rounds) is not int or max_rounds<1:raise ValueError('positive round budget required')
    actions=np.zeros(len(P),dtype=int) if initial is None else np.asarray(initial).copy()
    policy_matrix(actions,P);trace=[]
    for round_ in range(max_rounds):
        v=exact_value(P,rewards,policy_matrix(actions,P),gamma)
        q=action_values(P,rewards,v,gamma)
        new=improve(q,actions,tie_tolerance)
        residual=float(np.max(np.abs(np.max(q,axis=1)-v)))
        trace.append(dict(round=round_,actions=actions.tolist(),values=v.tolist(),
                          changed=int(np.count_nonzero(new!=actions)),optimality_residual=residual))
        if np.array_equal(new,actions):
            return dict(actions=actions.tolist(),values=v.tolist(),trace=trace,
                        value_error_bound=residual/(1-gamma),tie_tolerance=tie_tolerance)
        actions=new
    raise RuntimeError('round budget exhausted without a stable policy')


def demo():
    P,r=model()
    return dict(result=policy_iteration(P,r),
                tied_incumbents=improve([[1,1],[2,2]],[1,0]).tolist(),
                tolerated_small_gain=improve([[1,1+5e-7]],[0],1e-6).tolist())


if __name__ == '__main__':
    print(json.dumps(demo(),indent=2,allow_nan=False))
