"""Original exact plurality calculations and sampled categorical answers; no LLM."""
from collections import Counter
from fractions import Fraction
from math import factorial
import json
import numpy as np


def normalized_answer(text):
    if not isinstance(text,str) or len(text)>60:raise ValueError("Short numeric answer required")
    try:return str(Fraction(text.strip()))
    except (ValueError,ZeroDivisionError):raise ValueError("Invalid numeric answer") from None


def vote(answers):
    if not answers:raise ValueError("At least one answer required")
    labels=[normalized_answer(x) for x in answers];counts=Counter(labels)
    return max(counts,key=counts.get)  # Counter preserves first occurrence for ties.


def plurality_accuracy(probabilities,n):
    p=np.asarray(probabilities,dtype=float)
    if (p.shape!=(3,) or not np.isfinite(p).all() or np.any(p<0)
        or not np.isclose(p.sum(),1) or type(n) is not int or not 1<=n<=100):
        raise ValueError("Three probabilities and an integer sample count1..100 required")
    total=0.
    for a in range(n+1):
        for b in range(n-a+1):
            counts=(a,b,n-a-b);largest=max(counts)
            if a!=largest:continue
            ties=sum(c==largest for c in counts)
            multiplicity=factorial(n)//(factorial(a)*factorial(b)*factorial(n-a-b))
            mass=multiplicity*float(np.prod([q**c for q,c in zip(p,counts)]))
            # Conditional on tied equal counts, each tied label is first equally often.
            total+=mass/ties
    return total


def common_shock_accuracy(p,n,rho):
    if not np.isfinite(rho) or not 0<=rho<=1:raise ValueError("rho must be in[0,1]")
    return rho*p[0]+(1-rho)*plurality_accuracy(p,n)


def demo():
    p=np.array([.4,.35,.25]);sizes=[1,3,5,9,21,51]
    rows=[dict(n=n,independent=plurality_accuracy(p,n),correlated=common_shock_accuracy(p,n,.4)) for n in sizes]
    rng=np.random.default_rng(37);draws=rng.choice(3,size=(20000,9),p=p)
    wins=sum(vote([str([18,16,20][i]) for i in row])=='18' for row in draws)
    return dict(probabilities=p.tolist(),rows=rows,rho=.4,
        correlation_limit=.4*p[0]+.6,simulation_n=9,simulation_trials=len(draws),
        simulated_accuracy=wins/len(draws),normalized_vote=vote(['18','18.0','36/2','16','16']),
        wrong_modal_accuracy_n51=plurality_accuracy([.25,.5,.25],51))


if __name__=='__main__':print(json.dumps(demo(),indent=2))
