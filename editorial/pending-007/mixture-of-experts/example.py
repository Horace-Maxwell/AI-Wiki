import numpy as np


def softmax(scores):
    values = np.exp(scores - np.max(scores))
    return values / values.sum()


def initial():
    gates = np.array([[1,-1,0],[.5,-.5,0],[0,0,0]], dtype=float)
    experts = np.array([[1,0,0],[0,1,3],[-1,1,1]], dtype=float)
    return gates, experts


def mixture(x, gates, experts, k=None):
    x, gates, experts = [np.asarray(v,dtype=float) for v in (x,gates,experts)]
    if x.shape != (2,) or gates.shape != (3,3) or experts.shape != (3,3) or not all(np.isfinite(v).all() for v in (x,gates,experts)):
        raise ValueError('Use a two-feature input and two finite 3x3 parameter matrices.')
    if k is not None and (type(k) is not int or not 1 <= k <= 3):
        raise ValueError('Select one, two or three experts.')
    augmented = np.r_[x,1.0]; scores = gates @ augmented
    chosen = list(range(3)) if k is None else sorted(range(3),key=lambda i:(-scores[i],i))[:k]
    weights = softmax(scores[chosen])
    values = np.array([experts[i] @ augmented for i in chosen])
    return float(weights @ values), chosen, weights, values


def dense_loss_grad(x, target, gates, experts):
    value, _, probabilities, values = mixture(x,gates,experts)
    residual = value - target; augmented = np.r_[x,1.0]
    dg = residual * (probabilities * (values-value))[:,None] * augmented
    de = residual * probabilities[:,None] * augmented
    return residual**2/2, dg, de


def train(steps=100):
    if type(steps) is not int or not 0 <= steps <= 300:
        raise ValueError('Use 0 to 300 training steps.')
    gates, experts = initial()
    x = np.array([[1,-1],[-1,1],[1,1],[-1,-1]],dtype=float); y = np.array([.5,.5,1,1])
    history = []
    for _ in range(steps):
        rows = [dense_loss_grad(a,b,gates,experts) for a,b in zip(x,y)]
        history.append(float(np.mean([r[0] for r in rows])))
        gates -= .05*np.mean([r[1] for r in rows],axis=0)
        experts -= .05*np.mean([r[2] for r in rows],axis=0)
    final = float(np.mean([dense_loss_grad(a,b,gates,experts)[0] for a,b in zip(x,y)]))
    return gates, experts, history, final


if __name__ == '__main__':
    gates, experts = initial()
    for k in (None,2,1):
        value, chosen, weights, _ = mixture([1,-1],gates,experts,k)
        print('k',k,'chosen',chosen,'weights',weights.round(9).tolist(),'output',round(value,9),'expert evaluations',len(chosen))
    _, _, history, final = train()
    print('dense training initial / final loss',round(history[0],9),round(final,9))
    print('stored parameter entries',gates.size+experts.size,'router dot-product terms 9; expert terms 3 per chosen expert')
