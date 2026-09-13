"""Given Chinese annotation policies: span scores and exact masking consequences.

No tokenizer, pinyin resolver, glyph encoder or pretrained model is trained.
All positions count Python Unicode code points, not UTF-16 units or graphemes.
"""
from itertools import product
import json
import math


def partition(text, words):
    if not isinstance(text, str) or not 1 <= len(text) <= 12:
        raise ValueError('Use 1–12 Unicode code points')
    if not isinstance(words, (list, tuple)) or not words or any(not isinstance(w, str) or not w for w in words):
        raise ValueError('Use nonempty words')
    if ''.join(words) != text:
        raise ValueError('Words must reproduce the exact source')
    ends=[];offset=0
    for word in words:
        ends.append((offset,offset+len(word)));offset+=len(word)
    return tuple(ends)


def compare(text, predicted, gold):
    p=set(partition(text,predicted));g=set(partition(text,gold));matched=len(p & g)
    def score(hits, npred, ngold):
        precision=hits/npred if npred else None;recall=hits/ngold if ngold else None
        f1=2*hits/(npred+ngold) if npred+ngold else None
        return dict(matches=hits,predicted=npred,gold=ngold,precision=precision,recall=recall,f1=f1)
    pb={end for _,end in p if end<len(text)};gb={end for _,end in g if end<len(text)}
    return dict(word=score(matched,len(p),len(g)),boundary=score(len(pb & gb),len(pb),len(gb)))


def expand(text, words, selected):
    spans=partition(text,words)
    if not isinstance(selected, (list,tuple,set,frozenset)) or any(type(i) is not int or not 0<=i<len(text) for i in selected):
        raise ValueError('Selected code-point indices must be in range')
    selected=set(selected)
    return sorted(i for start,end in spans if any(j in selected for j in range(start,end)) for i in range(start,end))


def masking(text, words, probability=.15):
    spans=partition(text,words)
    if isinstance(probability,bool) or not isinstance(probability,(int,float)) or not math.isfinite(probability) or not 0<=probability<=1:
        raise ValueError('A finite probability in [0,1] is required')
    n=len(text);p=probability;expected_chars=expected_expanded=expected_partial=mass=0.
    # Enumerate every independent character-selection mask, then expand its words.
    for bits in product((0,1),repeat=n):
        k=sum(bits);weight=p**k*(1-p)**(n-k);mass+=weight
        selected={i for i,b in enumerate(bits) if b};grown=expand(text,words,selected)
        partial=sum(0<sum(bits[start:end])<end-start for start,end in spans)
        expected_chars+=weight*k;expected_expanded+=weight*len(grown);expected_partial+=weight*partial
    lengths=[end-start for start,end in spans]
    return dict(states=2**n,mass=mass,expected_selected=expected_chars,expected_expanded=expected_expanded,
                expected_partial_words=expected_partial,closed_selected=n*p,
                closed_expanded=sum(length*(1-(1-p)**length) for length in lengths),
                closed_partial=sum(1-p**length-(1-p)**length for length in lengths),
                scope='Independent character selection followed by word closure, not the ChineseBERT sampling algorithm or BERT 80/10/10 replacement.')


def demo():
    text='南京市长江大桥';coarse=['南京市','长江大桥'];fine=['南京市','长江','大桥']
    return dict(text=text,policies=dict(coarse=coarse,fine=fine),scores=compare(text,fine,coarse),
                single_seed=dict(index=3,coarse=expand(text,coarse,[3]),fine=expand(text,fine,[3])),
                coarse=masking(text,coarse),fine=masking(text,fine),
                code_points=dict(text='𠮷野家',python_length=len('𠮷野家'),utf16_units=len('𠮷野家'.encode('utf-16-le'))//2))


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))
