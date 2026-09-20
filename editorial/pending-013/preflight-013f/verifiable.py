"""Original bounded arithmetic verifier and exact-expectation policy training; no generated code execution."""
import ast,json
from collections import Counter
from fractions import Fraction
import numpy as np


def evaluate(expression):
    if not isinstance(expression,str) or len(expression)>120:raise ValueError("Expression too long or not text")
    try:tree=ast.parse(expression,mode='eval')
    except (SyntaxError,RecursionError):raise ValueError("Invalid expression") from None
    if sum(1 for _ in ast.walk(tree))>64:raise ValueError("Expression too large")
    leaves=[]
    def visit(n,depth=0):
        if depth>12:raise ValueError("Expression too deep")
        if isinstance(n,ast.Constant) and type(n.value) is int and abs(n.value)<=100:
            leaves.append(n.value);return Fraction(n.value)
        if not isinstance(n,ast.BinOp) or not isinstance(n.op,(ast.Add,ast.Sub,ast.Mult,ast.Div)):
            raise ValueError("Only integer leaves and four binary arithmetic operations allowed")
        a,b=visit(n.left,depth+1),visit(n.right,depth+1)
        if isinstance(n.op,ast.Add):v=a+b
        elif isinstance(n.op,ast.Sub):v=a-b
        elif isinstance(n.op,ast.Mult):v=a*b
        else:
            if not b:raise ValueError("Division by zero")
            v=a/b
        if max(v.numerator.bit_length(),v.denominator.bit_length())>512:raise ValueError("Arithmetic size limit")
        return v
    value=visit(tree.body)
    return value,Counter(leaves)


def verify(expression,cards=(1,3,4,6),target=24,strict=True):
    try:value,used=evaluate(expression)
    except ValueError:return False
    return value==target and (not strict or used==Counter(cards))


def standardized(rewards):
    r=np.asarray(rewards,dtype=float)
    if r.ndim!=1 or not len(r) or not np.isfinite(r).all():raise ValueError("Finite reward vector required")
    std=float(r.std())
    return np.zeros_like(r) if std==0 else (r-r.mean())/std


def objective_grad(logits,rewards,beta=.2):
    if (logits.ndim!=1 or logits.shape!=rewards.shape or not len(logits)
        or not np.isfinite(logits).all() or not np.isfinite(rewards).all()
        or not np.isfinite(beta) or beta<=0):raise ValueError("Invalid policy objective")
    logp=logits-np.logaddexp.reduce(logits);p=np.exp(logp)
    adjusted=rewards-beta*(logp+np.log(len(p)))
    objective=float(p@adjusted)
    return objective,p*(adjusted-objective)


def train(rewards,steps=3000):
    z=np.zeros(len(rewards));trace=[]
    for k in range(steps+1):
        objective,g=objective_grad(z,rewards)
        if k%300==0:trace.append([k,objective])
        if k<steps:z+=.4*g
    return np.exp(z-np.logaddexp.reduce(z)),trace


def demo():
    expressions=['6/(1-3/4)','24','6*4','(6+4)*(3-1)','6/(3-3)']
    weak=np.array([verify(e,strict=False) for e in expressions],dtype=float)
    strict=np.array([verify(e) for e in expressions],dtype=float)
    runs=[]
    for name,rewards in [('value_only',weak),('card_usage_and_value',strict)]:
        p,trace=train(rewards);oracle=np.exp((rewards-rewards.max())/.2);oracle/=oracle.sum()
        runs.append(dict(name=name,rewards=rewards.tolist(),policy=p.tolist(),
            valid_probability=float(p@strict),oracle_error=float(np.max(abs(p-oracle))),trace=trace))
    return dict(expressions=expressions,runs=runs,group_advantages=standardized([1,0,0,1]).tolist(),
        all_equal_advantages=standardized([0,0,0,0]).tolist(),
        scope='Bounded AST interpreter, synthetic candidate set and exact policy gradient; no eval, model sampling, PPO or GRPO training.')


if __name__=='__main__':print(json.dumps(demo(),indent=2))
