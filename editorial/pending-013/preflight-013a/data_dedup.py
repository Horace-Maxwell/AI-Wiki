"""Original tiny deduplication pipeline with inspectable candidate/decision stages."""
from collections import defaultdict
import hashlib
import itertools
import json
import random


def canonical(text):
    return ' '.join(text.casefold().split())


def exact_groups(documents, normalize=False, digest=None):
    digest=digest or (lambda text:hashlib.sha256(text.encode('utf-8')).digest())
    buckets=defaultdict(list)
    for ident,text in sorted(documents.items()):
        value=canonical(text) if normalize else text
        # A hash match only chooses a bucket; equality is checked independently.
        groups=buckets[digest(value)]
        match=next((g for g in groups if g['text']==value),None)
        if match is None:
            match=dict(text=value,ids=[]);groups.append(match)
        match['ids'].append(ident)
    return sorted([g['ids'] for groups in buckets.values() for g in groups])


def shingles(text,n=1):
    if not isinstance(n,int) or n<1:
        raise ValueError("Positive shingle width required")
    tokens=canonical(text).split()
    return {tuple(tokens[i:i+n]) for i in range(len(tokens)-n+1)}


def jaccard(a,b):
    union=a|b
    return len(a&b)/len(union) if union else 1.


def signatures(sets,count=120,seed=13):
    if not sets or any(not s for s in sets.values()) or not isinstance(count,int) or count<1:
        raise ValueError("Nonempty shingle sets and positive signature length required")
    universe=sorted(set().union(*sets.values()));rng=random.Random(seed)
    signatures={key:[] for key in sets}
    for _ in range(count):
        order=universe.copy();rng.shuffle(order);rank={x:i for i,x in enumerate(order)}
        for key,values in sets.items():signatures[key].append(min(rank[x] for x in values))
    return signatures


def candidates(sig,bands=20):
    lengths={len(x) for x in sig.values()}
    if len(lengths)!=1 or not isinstance(bands,int) or bands<1:
        raise ValueError("Equal-length signatures and positive bands required")
    size=next(iter(lengths))
    if size==0 or size%bands:
        raise ValueError("Signature length must divide into equal bands")
    rows=size//bands;out=set()
    for band in range(bands):
        buckets=defaultdict(list)
        for key,values in sorted(sig.items()):buckets[tuple(values[band*rows:(band+1)*rows])].append(key)
        for keys in buckets.values():out.update(itertools.combinations(keys,2))
    return out


def components(ids,edges):
    neighbors={x:set() for x in ids}
    for a,b in edges:
        if a not in neighbors or b not in neighbors:raise ValueError("Unknown document ID")
        neighbors[a].add(b);neighbors[b].add(a)
    unseen=set(ids);out=[]
    while unseen:
        root=min(unseen);unseen.remove(root);todo=[root];group=[]
        while todo:
            current=todo.pop();group.append(current)
            for other in sorted(neighbors[current]&unseen):unseen.remove(other);todo.append(other)
        out.append(sorted(group))
    return sorted(out)


def choose_representatives(groups,splits):
    # A declared policy: protect a validation representative, otherwise lowest ID.
    if set(splits.values())-{'train','valid'}:raise ValueError("Unknown split")
    kept=[];removed={}
    for group in groups:
        winner=min(group,key=lambda x:(splits[x]!='valid',x));kept.append(winner)
        removed.update({x:winner for x in group if x!=winner})
    return sorted(kept),removed


def demo():
    docs={'a':'alpha beta gamma','b':'alpha beta gamma delta','c':'beta gamma delta',
          'copy':'alpha beta gamma','spaces':'alpha  beta gamma',
          'valid':'alpha beta gamma','unique':'an unrelated teaching note'}
    splits={x:('valid' if x=='valid' else 'train') for x in docs}
    sets={key:shingles(text) for key,text in docs.items()}
    sig=signatures(sets);proposed=candidates(sig)
    scores={f'{a}|{b}':jaccard(sets[a],sets[b]) for a,b in itertools.combinations(sorted(docs),2)}
    truth={(a,b) for a,b in itertools.combinations(sorted(docs),2) if jaccard(sets[a],sets[b])>=.75}
    verified={(a,b) for a,b in proposed if jaccard(sets[a],sets[b])>=.75}
    clusters=components(docs,verified);kept,removed=choose_representatives(clusters,splits)
    return dict(documents=docs,splits=splits,exact=exact_groups(docs),normalized_exact=exact_groups(docs,True),
                similarities=scores,candidates=[list(x) for x in sorted(proposed)],
                verified=[list(x) for x in sorted(verified)],missed=[list(x) for x in sorted(truth-verified)],
                clusters=clusters,kept=kept,removed=removed,
                chain=[scores['a|b'],scores['b|c'],scores['a|c']],
                candidate_probabilities={str(s):1-(1-s**6)**20 for s in [.5,.75,1.]},
                minhash_ab=sum(x==y for x,y in zip(sig['a'],sig['b']))/len(sig['a']))


if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
