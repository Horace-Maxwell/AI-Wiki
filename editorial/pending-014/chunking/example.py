"""Original character-preserving chunks; whitespace tokens, not model tokens."""
import json
import re

TEXT = 'The Orion exhibit opens on Tuesday at noon. The Lyra exhibit opens on Friday at dusk.'


def spans(text):
    return [(m.start(), m.end()) for m in re.finditer(r'\S+', text)]


def fixed(text, size, overlap=0):
    if not isinstance(size, int) or not isinstance(overlap, int) or not 0 <= overlap < size:
        raise ValueError('require 0 <= overlap < positive integer size')
    tokens = spans(text); result = []
    for start in range(0, len(tokens), size-overlap):
        end = min(start+size, len(tokens))
        a, b = tokens[start][0], tokens[end-1][1]
        result.append(dict(start=a, end=b, text=text[a:b], tokens=end-start))
        if end == len(tokens):
            break
    return result


def sentences(text):
    result = []
    for match in re.finditer(r'[^.!?]+[.!?]?', text):
        raw = match.group(); a = match.start()+len(raw)-len(raw.lstrip()); b = match.end()
        if a < b:
            result.append(dict(start=a, end=b, text=text[a:b], tokens=len(spans(text[a:b]))))
    return result


def evidence_coverage(chunks, intervals):
    return sum(any(c['start'] <= a and c['end'] >= b for c in chunks) for a, b in intervals)/len(intervals) if intervals else None


def packed(chunks, budget):
    if not isinstance(budget, int) or budget < 0:
        raise ValueError('nonnegative integer budget')
    result = []; cost = 0; seen = set()
    for c in chunks:
        key = (c['start'], c['end'])
        if key in seen:
            continue
        seen.add(key)
        if cost+c['tokens'] <= budget:
            result.append(c); cost += c['tokens']
    return result, cost


def parents(children, original):
    # Return whole sentences intersecting a hit, preserving exact source offsets.
    return [p for p in sentences(original) if any(c['start'] < p['end'] and p['start'] < c['end'] for c in children)]


def demo():
    labels = ['Orion exhibit opens on Tuesday', 'Lyra exhibit opens on Friday']
    evidence = [(TEXT.index(s), TEXT.index(s)+len(s)) for s in labels]
    methods = [fixed(TEXT, 5), fixed(TEXT, 5, 4), sentences(TEXT)]
    names = ['fixed', 'overlap', 'sentences']
    rows = []
    for name, cs in zip(names, methods):
        chosen, cost = packed(cs, 16)
        rows.append(dict(name=name, chunks=len(cs), stored_tokens=sum(c['tokens'] for c in cs),
                         coverage=evidence_coverage(cs, evidence), budget_coverage=evidence_coverage(chosen, evidence), used_tokens=cost))
    hit = fixed(TEXT, 5)[1]
    return dict(text=TEXT, evidence=evidence, methods=rows, parent_spans=parents([hit], TEXT), original_tokens=len(spans(TEXT)))


if __name__ == '__main__':
    print(json.dumps(demo(), allow_nan=False))
