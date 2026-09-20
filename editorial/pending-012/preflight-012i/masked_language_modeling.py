"""Exact synthetic two-piece word scoring: single-piece versus whole-word masks."""
import json
import numpy as np


def scores(joint):
    p=np.asarray(joint,float)
    if p.ndim!=2 or min(p.shape)<2 or not np.isfinite(p).all() or (p<=0).any() or not np.isclose(p.sum(),1):
        raise ValueError('Positive normalized joint table required')
    rows=p.sum(axis=1,keepdims=True);columns=p.sum(axis=0,keepdims=True)
    # Mask piece1 while showing piece2, then mask piece2 while showing piece1.
    first=p/columns;second=p/rows
    pll=np.log(first)+np.log(second)
    # Hide both pieces, predict each independently from its marginal.
    whole=np.log(rows)+np.log(columns)
    return dict(conditional_first=first,conditional_second=second,pll=pll,whole=whole,
                true_log_joint=np.log(p),normalized_pll=np.exp(pll)/np.exp(pll).sum())


def rescore(base_log_scores,pll,weight):
    base=np.asarray(base_log_scores,float);pll=np.asarray(pll,float)
    if base.shape!=pll.shape or base.ndim!=1 or not np.isfinite(base).all() or not np.isfinite(pll).all() or not np.isfinite(weight) or weight<0:
        raise ValueError('Matching finite candidate vectors and nonnegative weight required')
    mixed=base+weight*pll
    return int(np.argmax(mixed)),mixed


def demo():
    p=np.array([[.45,.05],[.1,.4]])
    s=scores(p)
    pll=s['pll'].ravel()
    base=np.log([.1,.7,.1,.1])
    winner,mixed=rescore(base,pll,1.)
    # Pseudo-perplexity uses two pieces, not one synthetic word.
    expected_pll=float(np.sum(p*s['pll']))
    expected_whole=float(np.sum(p*s['whole']))
    return dict(joint=p.tolist(),pll=s['pll'].tolist(),whole_mask_scores=s['whole'].tolist(),
                pseudo_mass=float(np.exp(s['pll']).sum()),normalized_pll=s['normalized_pll'].tolist(),
                token_pseudo_perplexity=float(np.exp(-expected_pll/2)),
                word_pseudo_perplexity=float(np.exp(-expected_pll)),
                whole_mask_token_pseudo_perplexity=float(np.exp(-expected_whole/2)),
                before_winner=int(np.argmax(base)),after_winner=winner,mixed_scores=mixed.tolist(),
                scope='Four artificial words, two pieces each; exact conditional oracle, not BERT scores or a fluency benchmark')


if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
