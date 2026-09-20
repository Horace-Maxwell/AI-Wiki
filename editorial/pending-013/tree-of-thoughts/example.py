"""Original rational-arithmetic search analogue; generator and heuristic are rules, not LMs."""
from fractions import Fraction
from itertools import combinations
import json


def key(state):return tuple(sorted(x[0] for x in state))


def successors(state):
    results={}
    for i,j in combinations(range(len(state)),2):
        a,ea=state[i];b,eb=state[j]
        rest=[x for k,x in enumerate(state) if k not in (i,j)]
        options=[(a+b,f'({ea}+{eb})'),(a*b,f'({ea}*{eb})'),
                 (a-b,f'({ea}-{eb})'),(b-a,f'({eb}-{ea})')]
        if b:options.append((a/b,f'({ea}/{eb})'))
        if a:options.append((b/a,f'({eb}/{ea})'))
        for item in options:
            out=tuple(sorted(rest+[item],key=lambda x:(x[0],x[1])))
            results.setdefault(key(out),out)
    return list(results.values())


def heuristic(state,target):return -min(abs(x[0]-target) for x in state)


def beam(numbers,width,target=24):
    if (len(numbers)<2 or len(numbers)>5 or any(type(x) is not int for x in numbers)
        or type(width) is not int or width<1):raise ValueError("Two to five integer cards and positive width required")
    frontier=[tuple((Fraction(n),str(n)) for n in numbers)];trace=[];generated=0
    for depth in range(1,len(numbers)):
        candidates={}
        for state in frontier:
            children=successors(state);generated+=len(children)
            for child in children:candidates.setdefault(key(child),child)
        ordered=sorted(candidates.values(),key=lambda s:(-heuristic(s,target),key(s)))
        frontier=ordered[:width]
        trace.append(dict(depth=depth,candidates=len(candidates),retained=len(frontier),generated=generated))
        if not frontier:break
    solution=next((s[0][1] for s in frontier if len(s)==1 and s[0][0]==target),None)
    return dict(width=width,solution=solution,success=solution is not None,generated=generated,trace=trace)


def reachable(numbers,target=24):
    memo=set()
    def dfs(state):
        k=key(state)
        if k in memo:return None
        memo.add(k)
        if len(state)==1:return state[0][1] if state[0][0]==target else None
        for child in successors(state):
            answer=dfs(child)
            if answer is not None:return answer
        return None
    solution=dfs(tuple((Fraction(n),str(n)) for n in numbers))
    return dict(solution=solution,visited=len(memo))


def demo():
    cards=[1,3,4,6]
    return dict(cards=cards,target=24,runs=[beam(cards,w) for w in [1,5,20,100,1000]],
        exhaustive=reachable(cards),known_solution=str(Fraction(6)/(1-Fraction(3,4))),
        needed_intermediate=str(Fraction(3,4)))


if __name__=='__main__':print(json.dumps(demo(),indent=2))
