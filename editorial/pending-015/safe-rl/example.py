"""Original finite CMDP: expected budgets do not imply incident-free trajectories."""
import itertools
import json
import math
import random

REWARD = ((1., 2.), (1., 4.), (1., 4.))
HAZARD = ((0., .1), (0., .1), (0., .4))
POLICIES = list(itertools.product((0, 1), repeat=3))


def policy_table(costs):
    if len(costs) != 3 or any(len(row) != 2 for row in costs):
        raise ValueError('Three states and two actions required')
    if any(not math.isfinite(v) or v < 0 for row in costs for v in row):
        raise ValueError('Finite nonnegative costs required')
    result = []
    for policy in POLICIES:
        first = policy[0];state = 1 + first;second = policy[state]
        result.append(dict(policy=policy,reward=REWARD[0][first]+REWARD[state][second],
                           cost=costs[0][first]+costs[state][second]))
    return result


def exact_table():
    return policy_table([[10*p for p in row] for row in HAZARD])


def mixture(weights, table):
    if len(weights) != len(table) or any(not math.isfinite(w) or w < 0 for w in weights) or not math.isclose(sum(weights),1.):
        raise ValueError('A normalized nonnegative mixture is required')
    return dict(reward=sum(w*r['reward'] for w,r in zip(weights,table)),
                cost=sum(w*r['cost'] for w,r in zip(weights,table)))


def solve(table, budget):
    """Enumerate vertices of one-budget simplex; no hidden optimizer."""
    if not table or not math.isfinite(budget):raise ValueError('Invalid optimization problem')
    candidates = []
    for i,row in enumerate(table):
        if row['cost'] <= budget:
            w=[0.]*len(table);w[i]=1.;candidates.append(w)
    for i,j in itertools.combinations(range(len(table)),2):
        ci,cj=table[i]['cost'],table[j]['cost']
        if min(ci,cj) < budget < max(ci,cj):
            wi=(budget-cj)/(ci-cj);w=[0.]*len(table);w[i]=wi;w[j]=1-wi;candidates.append(w)
    if not candidates:return None
    w=max(candidates,key=lambda x:mixture(x,table)['reward'])
    return dict(weights=w,**mixture(w,table))


def incident_probability(weights):
    probability=0.
    for w,policy in zip(weights,POLICIES):
        first=policy[0];state=1+first;second=policy[state]
        probability+=w*(1-(1-HAZARD[0][first])*(1-HAZARD[state][second]))
    return probability


def sample_costs(seed,queries_per_pair=32):
    if not isinstance(queries_per_pair,int) or queries_per_pair<1:raise ValueError('Positive query count required')
    rng=random.Random(seed);counts=[]
    for row in HAZARD:
        counts.append([sum(rng.random()<p for _ in range(queries_per_pair)) for p in row])
    return [[10*n/queries_per_pair for n in row] for row in counts],counts


def dual_learning(table,budget,iterations=200,rate=.1):
    """Exact best response plus projected multiplier; every iterate is retained."""
    if iterations<1 or rate<=0:raise ValueError('Positive optimization budget required')
    multiplier=0.;counts=[0]*len(table);trace=[]
    for step in range(iterations):
        i=max(range(len(table)),key=lambda j:table[j]['reward']-multiplier*(table[j]['cost']-budget))
        row=table[i];before=multiplier;counts[i]+=1
        multiplier=max(0.,multiplier+rate*(row['cost']-budget))
        trace.append(dict(step=step,policy=i,reward=row['reward'],cost=row['cost'],before=before,after=multiplier))
    weights=[n/iterations for n in counts]
    return dict(last=table[trace[-1]['policy']],average=dict(weights=weights,**mixture(weights,table)),
                violating_iterates=sum(r['cost']>budget for r in trace),trace=trace)


def experiment(seed=0):
    truth=exact_table();budget=.5
    costs,counts=sample_costs(seed);estimated_table=policy_table(costs)
    estimated=solve(estimated_table,budget);optimal=solve(truth,budget)
    evaluation=mixture(estimated['weights'],truth)
    frontier=[dict(budget=b,solution=solve(truth,b)) for b in (0.,.25,.5,1.,2.,5.)]
    return dict(seed=seed,budget=budget,true_table=truth,estimated_costs=costs,observed_incidents=counts,
                queries_per_pair=32,generative_queries=192,optimal=optimal,
                optimal_incident_probability=incident_probability(optimal['weights']),
                estimated=estimated,evaluation=dict(evaluation,violation=max(0.,evaluation['cost']-budget),
                    incident_probability=incident_probability(estimated['weights'])),
                frontier=frontier,dual=dual_learning(truth,budget))


if __name__=='__main__':
    result=experiment();result['dual']={k:v for k,v in result['dual'].items() if k!='trace'}
    print(json.dumps(result,indent=2))
