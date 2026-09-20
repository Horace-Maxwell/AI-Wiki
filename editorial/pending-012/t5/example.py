"""Original sentinel transform and inverse; supplied spans, no T5 training."""
import json


def sentinel(i):
    return f'<extra_id_{i}>'


def encode(tokens, spans):
    tokens=list(tokens);spans=list(spans)
    if not tokens or any(not isinstance(t,str) or t.startswith('<extra_id_') for t in tokens):
        raise ValueError('Nonempty ordinary token sequence required')
    end=0
    for j,(a,b) in enumerate(spans):
        if not isinstance(a,int) or not isinstance(b,int) or not 0<=a<b<=len(tokens) or (j and a<=end):
            raise ValueError('Sorted disjoint nonadjacent spans required; merge adjacent spans')
        end=b
    source=[];target=[];previous=0
    for i,(a,b) in enumerate(spans):
        source.extend(tokens[previous:a]);source.append(sentinel(i))
        target.append(sentinel(i));target.extend(tokens[a:b]);previous=b
    source.extend(tokens[previous:]);target.append(sentinel(len(spans)))
    return source,target


def decode(source,target):
    source=list(source);target=list(target)
    markers=[t for t in source if t.startswith('<extra_id_')]
    if markers!=[sentinel(i) for i in range(len(markers))]:
        raise ValueError('Source sentinel order must be contiguous')
    k=len(markers)
    if not target or target[-1]!=sentinel(k):raise ValueError('Final target sentinel missing')
    parts={};cursor=0
    for i in range(k):
        if cursor>=len(target) or target[cursor]!=sentinel(i):raise ValueError('Target order mismatch')
        cursor+=1;start=cursor
        while cursor<len(target) and not target[cursor].startswith('<extra_id_'):cursor+=1
        if cursor==start:raise ValueError('Empty corrupted span')
        parts[sentinel(i)]=target[start:cursor]
    if cursor!=len(target)-1:raise ValueError('Unexpected target content')
    return [v for t in source for v in parts.get(t,[t])]


def length_budget(n,missing,spans):
    if not all(isinstance(x,int) for x in (n,missing,spans)) or not 0<=missing<=n or not 0<=spans<=missing:
        raise ValueError('Invalid lengths')
    if (missing==0)!=(spans==0) or n-missing<max(0,spans-1):raise ValueError('Impossible nonadjacent spans')
    return dict(source=n-missing+spans,target=missing+spans+1,total=n+2*spans+1)


def demo():
    original='a small robot carries two blue boxes home'.split()
    spans=[(1,3),(5,7)]
    source,target=encode(original,spans)
    return dict(original=original,source=source,target=target,recovered=decode(source,target),
                selected_positions=[1,2,5,6],lengths=length_budget(8,4,2),
                paper_example_lengths=length_budget(500,75,25),
                scope='Prescribed spans and final sentinel; lengths exclude EOS and padding; not the T5 random-span sampler')


if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
