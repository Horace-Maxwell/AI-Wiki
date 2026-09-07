import numpy as np


def route(logits, capacity_factor=1.0):
    logits = np.asarray(logits,dtype=float)
    if logits.ndim != 2 or not 1 <= logits.shape[0] <= 32 or not 2 <= logits.shape[1] <= 8 or not np.isfinite(logits).all():
        raise ValueError('Use a finite token-by-expert logit matrix.')
    if not np.isfinite(capacity_factor) or not 0 < capacity_factor <= 4:
        raise ValueError('Capacity factor must be in (0,4].')
    shifted = logits-logits.max(axis=1,keepdims=True); probabilities = np.exp(shifted); probabilities /= probabilities.sum(axis=1,keepdims=True)
    tokens, experts = logits.shape; choices = probabilities.argmax(axis=1)
    capacity = int(np.ceil(capacity_factor*tokens/experts))
    occupied = np.zeros(experts,dtype=int); accepted = np.zeros(tokens,dtype=bool)
    for token, expert in enumerate(choices):
        if occupied[expert] < capacity:
            accepted[token] = True; occupied[expert] += 1
    return probabilities, choices, accepted, occupied, capacity


def balance(probabilities, fractions):
    p, f = np.asarray(probabilities,dtype=float), np.asarray(fractions,dtype=float)
    tokens, experts = p.shape
    loss = float(experts*np.sum(f*p.mean(axis=0)))
    gradient = experts/tokens*p*(f-(p*f).sum(axis=1,keepdims=True))
    return loss, gradient


def dispatch(x, logits, capacity_factor=1.0):
    x = np.asarray(x,dtype=float)
    p, choices, accepted, occupied, capacity = route(logits,capacity_factor)
    if x.shape != (len(p),) or not np.isfinite(x).all():
        raise ValueError('Use one finite scalar feature per token.')
    output = x.copy(); evaluations = 0
    for i in np.flatnonzero(accepted):
        e = choices[i]
        output[i] += p[i,e]*(e+1)*x[i]; evaluations += 1
    fractions = np.bincount(choices,minlength=p.shape[1])/len(p)
    return output, fractions, balance(p,fractions)[0], (choices,accepted,occupied,capacity,evaluations)


def example_logits():
    return np.array([[3,1,0],[4,0,0],[2,1,0],[1,0,0],[0,3,1],[0,1,3]],dtype=float)


if __name__ == '__main__':
    for name, logits in [('uneven',example_logits()),('tied uniform',np.zeros((6,3)))]:
        output,f,aux,state = dispatch(np.arange(1,7),logits)
        choice,accepted,occupied,capacity,calls = state
        print(name,'assigned',np.bincount(choice,minlength=3).tolist(),'accepted',occupied.tolist(),'capacity',capacity)
        print('dropped contribution rows',np.flatnonzero(~accepted).tolist(),'expert evaluations',calls,'balance loss',round(aux,9))
        print('residual outputs',output.round(9).tolist())
