"""Exact information limits in eight authored worlds, distinct from measured LM limitations."""
import itertools,json,math
import numpy as np

WORLDS=tuple(dict(zip(('a','b','c'),bits)) for bits in itertools.product([0,1],repeat=3))


def prior(prob_b_zero=.5):
    if isinstance(prob_b_zero,bool) or not math.isfinite(prob_b_zero) or not 0<=prob_b_zero<=1:raise ValueError('probability in[0,1] required')
    return np.array([(prob_b_zero if w['b']==0 else 1-prob_b_zero)/4 for w in WORLDS])


def observable(fields):
    if not isinstance(fields,(tuple,list)) or len(fields)>3 or len(set(fields))!=len(fields) or not set(fields)<={'a','b','c'}:raise ValueError('unique fields from a,b,c required')
    return [tuple(w[f] for f in fields) for w in WORLDS]


def optimal(fields,weights):
    obs=observable(fields);p=np.asarray(weights,dtype=float)
    if p.shape!=(8,) or not np.isfinite(p).all() or np.any(p<0) or not np.isclose(p.sum(),1):raise ValueError('normalized eight-world prior required')
    groups={}
    for w,o,mass in zip(WORLDS,obs,p):
        if o not in groups:groups[o]=np.zeros(2)
        groups[o][w['a']^w['b']]+=mass
    bound=sum(float(v.max()) for v in groups.values());rule={o:int(v.argmax()) for o,v in groups.items()};entropy=0.
    for values in groups.values():
        total=values.sum()
        if total:
            probs=values[values>0]/total;entropy+=float(-total*np.sum(probs*np.log2(probs)))
    return dict(accuracy_bound=bound,conditional_entropy=entropy,groups=len(groups)),rule


def evaluate(rule,fields,weights):
    optimal(fields,weights)
    return float(sum(p*int(rule[o]==(w['a']^w['b'])) for p,w,o in zip(weights,WORLDS,observable(fields))))


def window(fields,size):
    observable(fields)
    if type(size) is not int or not 1<=size<=3:raise ValueError('window size1..3 required')
    return list(fields[-size:])


def demo():
    p=prior();scenarios={'observe_a':['a'],'add_irrelevant_c':['a','c'],'add_relevant_b':['a','b'],'only_b':['b'],'window2_early_a':window(['a','c','b'],2),'window3':window(['a','c','b'],3),'window2_reordered':window(['c','a','b'],2)}
    bounds={k:dict(fields=v,**optimal(v,p)[0]) for k,v in scenarios.items()}
    train=prior(.9);test=prior(.5);adversarial=prior(0);info,rule=optimal(['a'],train)
    transfer=dict(training=evaluate(rule,['a'],train),shifted=evaluate(rule,['a'],test),reversed=evaluate(rule,['a'],adversarial),shifted_best_bound=optimal(['a'],test)[0]['accuracy_bound'])
    query_actions=[dict(action='none',cost=0,accuracy=optimal(['a'],p)[0]['accuracy_bound']),dict(action='ask_c',cost=1,accuracy=optimal(['a','c'],p)[0]['accuracy_bound']),dict(action='ask_b',cost=1,accuracy=optimal(['a','b'],p)[0]['accuracy_bound'])]
    return dict(worlds=[dict(w,answer=w['a']^w['b']) for w in WORLDS],prior=p.tolist(),bounds=bounds,distribution_shift=transfer,query_actions=query_actions,scope='Finite observation-equivalence bound for any predictor; fields are not language-model tokens and queries are perfect authored oracles.')

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
