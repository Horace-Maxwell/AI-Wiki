"""Original continuous compute-allocation examples in declared teaching units."""
import json
import math

E, A, B, ALPHA, BETA = 1.0, 4.0, 9.0, .5, .5


def loss(n, d):
    if not math.isfinite(n) or not math.isfinite(d) or min(n, d) <= 0:
        raise ValueError("Positive finite model and data sizes required")
    return E + A / n ** ALPHA + B / d ** BETA


def training_optimum(budget, nmax=math.inf, dmax=math.inf):
    if not math.isfinite(budget) or budget < 6 or nmax < 1 or dmax < 1:
        raise ValueError("Need budget >= 6 and size caps >= 1")
    if math.isnan(nmax) or math.isnan(dmax):
        raise ValueError("Caps cannot be NaN")
    product = budget / 6
    if nmax * dmax <= product:
        n, d = nmax, dmax
    else:
        n0 = ((ALPHA*A)/(BETA*B)) ** (1/(ALPHA+BETA)) * product ** (BETA/(ALPHA+BETA))
        lower, upper = max(1., product/dmax), min(nmax, product)
        n = min(max(n0, lower), upper)
        d = product / n
    return dict(n=n, d=d, loss=loss(n,d), used=6*n*d, unspent=max(0.,budget-6*n*d))


def golden_minimum(fn, left, right, iterations=120):
    if left > right:
        raise ValueError("Reversed interval")
    ratio = (math.sqrt(5)-1)/2
    x, y = right-ratio*(right-left), left+ratio*(right-left)
    fx, fy = fn(x), fn(y)
    for _ in range(iterations):
        if fx < fy:
            right, y, fy = y, x, fx
            x = right-ratio*(right-left); fx = fn(x)
        else:
            left, x, fx = x, y, fy
            y = left+ratio*(right-left); fy = fn(y)
    return min([left,right,x,y], key=fn)


def lifetime_optimum(budget, inference_tokens):
    if not math.isfinite(inference_tokens) or inference_tokens < 0:
        raise ValueError("Inference demand must be finite and nonnegative")
    if not math.isfinite(budget) or budget < 6 + 2*inference_tokens:
        raise ValueError("Cannot afford N >= 1 and D >= 1")
    upper = budget / (6 + 2*inference_tokens)
    def data(n): return (budget - 2*n*inference_tokens)/(6*n)
    log_n = golden_minimum(lambda z:loss(math.exp(z),data(math.exp(z))),0.,math.log(upper))
    n = math.exp(log_n);d=data(n)
    return dict(n=n,d=d,loss=loss(n,d),training=6*n*d,inference=2*n*inference_tokens)


def demo():
    budget=60000.
    sizes=[10.,20.,40.,80.,160.]
    return dict(units='N and D are continuous teaching units; cost is defined as 6ND.',
                budget=budget,curve=[dict(n=n,d=budget/(6*n),loss=loss(n,budget/(6*n))) for n in sizes],
                unconstrained=training_optimum(budget),memory_cap=training_optimum(budget,nmax=20),
                data_cap=training_optimum(budget,dmax=100),both_caps=training_optimum(budget,20,100),
                fourfold_budget=training_optimum(4*budget),
                lifetime={str(i):lifetime_optimum(budget,i) for i in [0,100,500]})


if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
