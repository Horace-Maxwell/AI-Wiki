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



def discounted_occupancy(P, rewards, policy, start, gamma):
    kernel,_ = policy_model(P,rewards,policy,gamma)
    start = np.asarray(start,float)
    if start.shape != (len(P),) or not np.isfinite(start).all() or np.any(start < 0) or not np.isclose(start.sum(),1,rtol=0,atol=1e-12):
        raise ValueError('start must be a state distribution')
    # Column-vector solution; terminal self-loops are included in this occupancy.
    return np.linalg.solve(np.eye(len(P))-gamma*kernel.T,(1-gamma)*start)


def demo():
    P,r = model(); gamma = .9
    policy = np.array([[.5,.5],[.5,.5],[1,0]])
    v = exact_value(P,r,policy,gamma);q = action_values(P,r,v,gamma)
    occupancy = discounted_occupancy(P,r,policy,[1,0,0],gamma)
    _,rp = policy_model(P,r,policy,gamma)
    extremes = [exact_value(P,r,policy_matrix(a,P),gamma) for a in ([0,0,0],[1,1,0])]
    return dict(policy=policy.tolist(),values=v.tolist(),action_values=q.tolist(),
                state_value_from_q=np.sum(policy*q,axis=1).tolist(),
                discounted_occupancy=occupancy.tolist(),
                occupancy_start_value=float(occupancy@rp/(1-gamma)),
                half_mixture_of_whole_policies=((extremes[0]+extremes[1])/2).tolist(),
                extreme_values=[x.tolist() for x in extremes])


if __name__ == '__main__':
    print(json.dumps(demo(),indent=2,allow_nan=False))
