"""Finite wav2vec 2.0 objectives, not a waveform encoder or speech recognizer."""
import json
import numpy as np


def array(values, ndim):
    raw = np.asarray(values)
    if raw.dtype.kind not in 'fiu' or raw.ndim != ndim:
        raise ValueError('Real numeric array with the declared rank required')
    x = raw.astype(float)
    if not np.isfinite(x).all() or np.max(np.abs(x), initial=0) > 20:
        raise ValueError('Finite values within +/-20 required')
    return x


def softmax(x):
    e = np.exp(x - np.max(x, axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


def temperature(value):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, float, np.integer, np.floating)) or not .05 <= value <= 5:
        raise ValueError('Temperature must be in [0.05, 5]')
    return float(value)


def quantize(logits, books, tau=.5, uniforms=None, hard=True):
    l, e = array(logits, 3), array(books, 3)
    t, g, v = l.shape
    if not (1 <= t <= 16 and 1 <= g <= 3 and 2 <= v <= 5):
        raise ValueError('Quantizer bounds: 1..16 frames, 1..3 groups, 2..5 entries')
    if e.shape[:2] != (g, v) or not 1 <= e.shape[2] <= 4 or not isinstance(hard, bool):
        raise ValueError('Matching group/entry dimensions and Boolean hard mode required')
    tau = temperature(tau)
    noise = np.zeros_like(l)
    if uniforms is not None:
        u = array(uniforms, 3)
        if u.shape != l.shape or not ((u >= 1e-6) & (u <= 1-1e-6)).all():
            raise ValueError('Explicit uniforms must match logits and stay inside (0,1)')
        noise = -np.log(-np.log(u))
    p = softmax((l + noise) / tau)
    choices = np.argmax(l + noise, axis=-1)
    weights = np.eye(v)[choices] if hard else p
    features = np.einsum('tgv,gvd->tgd', weights, e).reshape(t, -1)
    return dict(features=features, probabilities=p, weights=weights,
                choices=choices, tau=tau, hard=hard)


def quantizer_vjp(logits, books, upstream, tau=.5, uniforms=None, hard=True):
    r = quantize(logits, books, tau, uniforms, hard)
    e = array(books, 3); u = array(upstream, 2)
    if u.shape != r['features'].shape:
        raise ValueError('Upstream derivative must match concatenated features')
    u = u.reshape(len(u), e.shape[0], e.shape[2])
    score = np.einsum('tgd,gvd->tgv', u, e)
    p = r['probabilities']
    dl = p * (score - (p * score).sum(axis=-1, keepdims=True)) / r['tau']
    de = np.einsum('tgv,tgd->gvd', r['weights'], u)
    # In hard mode dl is a straight-through surrogate, not the hard-map derivative.
    return dict(logits=dl, books=de)


def diversity(logits):
    l = array(logits, 3); t, g, v = l.shape
    if not (1 <= t <= 16 and 1 <= g <= 3 and 2 <= v <= 5):
        raise ValueError('Use the finite quantizer dimensions')
    p = softmax(l); mean = p.mean(axis=0)
    entropy = -(mean * np.log(mean)).sum(axis=-1)
    perplexity = np.exp(entropy)
    hard_mean = np.eye(v)[np.argmax(l, axis=-1)].mean(axis=0)
    positive = hard_mean > 0
    hard_terms = np.zeros_like(hard_mean)
    hard_terms[positive] = hard_mean[positive] * np.log(hard_mean[positive])
    slope = (np.log(mean) + 1) * perplexity[:, None] / (g*v*t)
    gradient = p * (slope - (p*slope).sum(axis=-1, keepdims=True))
    return dict(mean_probabilities=mean, entropy=entropy,
                probability_perplexity=float(perplexity.sum()),
                code_perplexity=float(np.exp(-hard_terms.sum(axis=-1)).sum()),
                negative_entropy=float(-entropy.sum()/(g*v)),
                loss=float(1-perplexity.sum()/(g*v)), gradient=gradient)


def contrastive(context, targets, negatives, kappa=.3):
    c, q = array(context, 2), array(targets, 2); ix = np.asarray(negatives)
    if c.shape != q.shape or not (2 <= len(c) <= 16 and 1 <= c.shape[1] <= 12):
        raise ValueError('Matched context/target arrays with 2..16 rows required')
    if ix.ndim != 2 or ix.dtype.kind not in 'iu' or ix.shape[0] != len(c) or not 1 <= ix.shape[1] <= 8:
        raise ValueError('Integer negative-index matrix with 1..8 candidates required')
    if not ((ix >= 0) & (ix < len(c))).all() or (ix == np.arange(len(c))[:, None]).any():
        raise ValueError('Negatives must index other supplied target rows')
    kappa = temperature(kappa)
    cn, qn = np.linalg.norm(c, axis=1), np.linalg.norm(q, axis=1)
    if (cn < 1e-8).any() or (qn < 1e-8).any():
        raise ValueError('Cosine inputs must have nonzero norms')
    ch, qh = c/cn[:, None], q/qn[:, None]
    dc, dq = np.zeros_like(c), np.zeros_like(q); losses=[]; probabilities=[]; discarded=[]
    for t in range(len(c)):
        candidates = np.r_[t, ix[t]]
        duplicate = np.r_[False, np.all(q[ix[t]] == q[t], axis=1)]
        cosine = qh[candidates] @ ch[t]
        score = cosine/kappa; score[duplicate] = -np.inf
        maximum = np.max(score); exp = np.exp(score-maximum); p = exp/exp.sum()
        losses.append(float(maximum + np.log(exp.sum()) - score[0]))
        probabilities.append(p); discarded.append(duplicate)
        weight = p.copy(); weight[0] -= 1; weight /= len(c)*kappa
        for j, index in enumerate(candidates):
            dc[t] += weight[j]*(qh[index]-cosine[j]*ch[t])/cn[t]
            dq[index] += weight[j]*(ch[t]-cosine[j]*qh[index])/qn[index]
    return dict(loss=float(np.mean(losses)), per_frame=losses,
                probabilities=np.array(probabilities), discarded=np.array(discarded),
                context_gradient=dc, target_gradient=dq)


def span_mask(length, starts, span):
    if type(length) is not int or not 1 <= length <= 32 or type(span) is not int or not 1 <= span <= length:
        raise ValueError('Positive finite integer length/span required')
    if not isinstance(starts, (list, tuple)) or any(type(i) is not int for i in starts) or len(set(starts)) != len(starts):
        raise ValueError('Unique integer starts required')
    if any(i < 0 or i+span > length for i in starts):
        raise ValueError('Every full span must fit')
    mask = np.zeros(length, bool)
    for i in starts: mask[i:i+span] = True
    return mask


def geometry(samples):
    if type(samples) is not int or not 400 <= samples <= 1_000_000:
        raise ValueError('At least one full receptive field is required')
    length, jump, field = samples, 1, 1
    for kernel, stride in zip((10,3,3,3,3,2,2), (5,2,2,2,2,2,2)):
        length = (length-kernel)//stride+1
        field += (kernel-1)*jump; jump *= stride
    return dict(frames=length, stride_samples=jump, receptive_field_samples=field)


def clean(x):
    if isinstance(x, np.ndarray): return x.tolist()
    if isinstance(x, dict): return {k:clean(v) for k,v in x.items()}
    if isinstance(x, (list, tuple)): return [clean(v) for v in x]
    if isinstance(x, np.generic): return x.item()
    return x


def demo():
    logits = np.array([[[3,0,-1],[0,3,-1]],[[0,3,-1],[3,0,-1]],
                       [[-1,0,3],[0,3,-1]],[[3,0,-1],[-1,0,3]]], float)
    books = np.array([[[1,0],[0,1],[-1,0]],[[0,1],[1,0],[0,-1]]], float)
    quantized = quantize(logits, books)
    q = quantized['features']; context = .3*q + .7*np.roll(q,1,axis=0) + .1
    negatives = np.array([[j for j in range(4) if j != i] for i in range(4)])
    initial = contrastive(context,q,negatives); losses=[]; trained=context.copy()
    for step in range(7):
        result=contrastive(trained,q,negatives);losses.append(result['loss'])
        if step<6:trained -= .2*result['context_gradient']
    uniform=np.zeros((4,2,3));collapsed=np.tile([[[8,-8,-8],[8,-8,-8]]],(4,1,1))
    duplicate=contrastive([[1,.2],[.2,1]],[[1,0],[1,0]],[[1],[0]])
    return clean(dict(logits=logits,books=books,quantized=quantized,context=context,
        negatives=negatives,initial=initial,training_losses=losses,diversity=diversity(logits),
        uniform_diversity=diversity(uniform),collapsed_diversity=diversity(collapsed),
        duplicate_example=duplicate,mask=span_mask(12,[2,4],4),geometry=geometry(16000)))


if __name__ == '__main__':
    print(json.dumps(demo(), ensure_ascii=False, indent=2, allow_nan=False))
