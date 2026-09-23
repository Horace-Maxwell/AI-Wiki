"""Explicit finite proposition annotations; no automatic natural-language judge."""
import json
import math

# Evidence and truth are deliberately independent annotations in an invented world.
EVIDENCE = {'new': {'orion_tuesday', 'orion_noon'}, 'old': {'orion_monday'}, 'lyra': {'lyra_friday'}}
TRUTH = {'orion_tuesday', 'orion_noon', 'lyra_friday'}


def score(retrieved, claims, citations, relevant, should_answer=True):
    if len(set(retrieved)) != len(retrieved) or len(set(claims)) != len(claims):
        raise ValueError('unique evidence and atomic claims required')
    if set(retrieved)-EVIDENCE.keys() or set(relevant)-EVIDENCE.keys():
        raise ValueError('unknown source')
    if set(citations)-set(claims):
        raise ValueError('citation assigned to absent claim')
    if any(set(ids)-set(retrieved) for ids in citations.values()):
        raise ValueError('citation must refer to retrieved evidence')
    supported = set().union(*(EVIDENCE[d] for d in retrieved))
    total = len(claims)
    cited = [(c,d) for c in claims for d in citations.get(c,[])]
    valid = [(c,d) for c,d in cited if c in EVIDENCE[d]]
    return dict(recall=len(set(retrieved)&set(relevant))/len(relevant) if relevant else None,
                faithfulness=sum(c in supported for c in claims)/total if total else None,
                correctness=sum(c in TRUTH for c in claims)/total if total else None,
                citation_precision=len(valid)/len(cited) if cited else None,
                citation_coverage=len(set(c for c,d in valid))/total if total else None,
                answered=bool(claims), appropriate_decision=(bool(claims)==should_answer))


def wilson(successes, n, z=1.96):
    if not isinstance(n,int) or not isinstance(successes,int) or not 0 <= successes <= n or n == 0 or not math.isfinite(z) or z <= 0:
        raise ValueError('positive n and valid count required')
    p = successes/n; den = 1+z*z/n
    center = (p+z*z/(2*n))/den
    radius = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [center-radius,center+radius]


def demo():
    cases = [
        ('grounded',['new'],['orion_tuesday'],{'orion_tuesday':['new']},['new'],True),
        ('stale',['old'],['orion_monday'],{'orion_monday':['old']},['new'],True),
        ('unsupported',['lyra'],['orion_tuesday'],{'orion_tuesday':['lyra']},['new'],True),
        ('mixed',['new'],['orion_tuesday','orion_monday'],{'orion_tuesday':['new'],'orion_monday':['new']},['new'],True),
        ('abstain',[],[],{},[],False)]
    return dict(cases=[dict(name=name,**score(*args)) for name,*args in cases],
                illustrative_wilson=wilson(8,10), interval_scope='hypothetical iid Bernoulli sample; not the five designed cases')


if __name__ == '__main__':
    print(json.dumps(demo(), allow_nan=False))
