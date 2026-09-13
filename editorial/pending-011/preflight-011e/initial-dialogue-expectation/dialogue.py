"""Original finite dialogue manager with supplied semantic observations.

Belief tracking and bounded clarification planning only: no ASR, learned NLU,
natural-language generator, external booking action or real-user performance.
"""
import json
import numpy as np


def probabilities(values,shape=None):
    x=np.asarray(values,dtype=float)
    if shape is not None and x.shape!=shape:raise ValueError('Probability shape mismatch')
    if not np.isfinite(x).all() or (x<0).any() or not np.allclose(x.sum(axis=-1),1,rtol=0,atol=1e-12):
        raise ValueError('Probabilities must be finite, nonnegative and sum to one')
    return x.copy()


def model(transition=None,observation=None,utility=None,ask_cost=.1,handoff=-.2,discount=1.):
    t=probabilities(np.eye(2) if transition is None else transition)
    if t.ndim!=2 or t.shape[0]!=t.shape[1] or not 1<=len(t)<=4:raise ValueError('Use 1..4 hidden goals')
    n=len(t);o=probabilities([[.9,.1],[.1,.9]] if observation is None else observation)
    if o.ndim!=2 or o.shape[0]!=n or not 1<=o.shape[1]<=4:raise ValueError('Use 1..4 observation symbols per goal')
    u=np.full((n,n),-3.) if utility is None else np.asarray(utility,float)
    if utility is None:np.fill_diagonal(u,1.)
    if u.shape!=(n,n) or not np.isfinite(u).all() or (np.abs(u)>100).any():raise ValueError('Bounded goal-by-offer utilities required')
    if not np.isfinite([ask_cost,handoff,discount]).all() or not 0<=ask_cost<=100 or abs(handoff)>100 or not 0<=discount<=1:raise ValueError('Invalid cost, fallback utility or discount')
    return dict(transition=t,observation=o,utility=u.copy(),ask_cost=float(ask_cost),handoff=float(handoff),discount=float(discount))


def update(m,belief,signal):
    b=probabilities(belief,(len(m['transition']),))
    if isinstance(signal,bool) or not isinstance(signal,int) or not 0<=signal<m['observation'].shape[1]:raise ValueError('Unknown supplied observation symbol')
    predicted=b@m['transition'];mass=predicted*m['observation'][:,signal];evidence=float(mass.sum())
    if evidence==0:return dict(status='impossible_observation',posterior=None,evidence=0.)
    return dict(status='updated',posterior=(mass/evidence).tolist(),evidence=evidence)


def plan(m,belief,queries_left=1):
    b=probabilities(belief,(len(m['transition']),))
    if isinstance(queries_left,bool) or not isinstance(queries_left,int) or not 0<=queries_left<=5:raise ValueError('Use a clarification budget of 0..5')
    def solve(b,h):
        # Ties favor handoff, then the lowest offer index, then clarification.
        values={'handoff':m['handoff']}
        values.update({f'offer:{i}':float(v) for i,v in enumerate(b@m['utility'])})
        if h:
            future=0.
            for o in range(m['observation'].shape[1]):
                r=update(m,b,o)
                if r['evidence']>0:future+=r['evidence']*solve(np.array(r['posterior']),h-1)['value']
            values['ask']=-m['ask_cost']+m['discount']*future
        best=max(values,key=values.get)
        return dict(action=best,value=values[best],action_values=values)
    return solve(b,queries_left)


def state_metrics(predicted,gold):
    predicted=list(predicted);gold=list(gold)
    if not gold or len(predicted)!=len(gold):raise ValueError('Equal nonempty turn lists required')
    slots=tuple(gold[0])
    if not slots or any(set(x)!=set(slots) for x in predicted+gold):raise ValueError('Declare the same slots on every turn')
    correct=[sum(p[k]==g[k] for k in slots) for p,g in zip(predicted,gold)]
    return dict(joint_goal_accuracy=sum(c==len(slots) for c in correct)/len(gold),
                slot_accuracy=sum(correct)/(len(gold)*len(slots)),turns=len(gold),slots=len(slots))


def demo():
    m=model();initial=[.5,.5];trace=[];b=initial
    for symbol in [0,1,0]:
        r=update(m,b,symbol);b=r['posterior'];trace.append(dict(signal=symbol,posterior=b,evidence=r['evidence'],next_action=plan(m,b,1)['action']))
    gold=[dict(area='north',price='low'),dict(area='south',price='low'),dict(area='north',price='high')]
    prediction=[dict(area='north',price='high'),dict(area='south',price='high'),dict(area='south',price='high')]
    return dict(goals=['north','south'],initial=initial,no_query=plan(m,initial,0),one_query=plan(m,initial,1),
                after_north=plan(m,[.9,.1],1),trace=trace,metrics=state_metrics(prediction,gold),
                conditions='Two invented static goals; observations conditionally independent given goal; utility units are illustrative; supplied signals are not speech understanding')


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
