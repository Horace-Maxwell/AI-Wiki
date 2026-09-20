"""Original finite compute allocation: known probabilities and an oracle verifier, not deployed LLM costs."""
import json
import numpy as np


def success(p,n):
    if not np.isfinite(p) or not 0<=p<=1 or type(n) is not int or n<0:raise ValueError("Invalid probability or count")
    return 1-(1-p)**n


def allocate(probabilities,budget):
    p=np.asarray(probabilities,dtype=float);m=len(p)
    if (p.ndim!=1 or m==0 or not np.isfinite(p).all() or np.any((p<0)|(p>1))
        or type(budget) is not int or budget<m):raise ValueError("At least one sample per task required")
    values=np.full((m+1,budget+1),-np.inf);choices=np.zeros((m+1,budget+1),dtype=int);values[0,0]=0
    for k in range(1,m+1):
        for b in range(k,budget+1):
            for n in range(1,b-k+2):
                candidate=values[k-1,b-n]+success(float(p[k-1]),n)
                if candidate>values[k,b]:values[k,b]=candidate;choices[k,b]=n
    counts=[];b=budget
    for k in range(m,0,-1):n=int(choices[k,b]);counts.append(n);b-=n
    return counts[::-1],float(values[m,budget])


def evaluate(probabilities,counts):return sum(success(float(p),int(n)) for p,n in zip(probabilities,counts))


def revision_accuracy(initial,repair,damage,steps):
    if type(steps) is not int or steps<0 or any(not np.isfinite(p) or not 0<=p<=1 for p in [initial,repair,damage]):raise ValueError("Invalid Markov parameters")
    p=initial
    for _ in range(steps):p=p*(1-damage)+(1-p)*repair
    return p


def demo():
    p=[.8,.6,.2,.05];B=12
    optimum,value=allocate(p,B);wrong,_=allocate(p[::-1],B);with_probe,_=allocate(p,B-4)
    allocations=[dict(name=n,counts=c,expected_correct=evaluate(p,c)) for n,c in [('uniform',[3]*4),('known_probabilities',optimum),('reversed_estimates',wrong),('four_unit_probe',with_probe)]]
    serial=[dict(n=n,repairing=revision_accuracy(.3,.4,.05,n-1),damaging=revision_accuracy(.8,.05,.3,n-1),parallel_oracle=success(.3,n)) for n in range(1,9)]
    return dict(probabilities=p,budget=B,allocations=allocations,optimal_value=value,serial=serial,
        scope='Expected count of solved tasks, equal sample units; probe cost is explicitly deducted.')


if __name__=='__main__':print(json.dumps(demo(),indent=2))
