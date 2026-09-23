"""Original ranked-retrieval example. Python 3.12+, standard library only."""
import json
import math


def validate(run, qrels, k):
    if type(k) is not int or k < 1:
        raise ValueError('k must be a positive integer')
    if any(not isinstance(d, str) or not d for d in run):
        raise ValueError('document IDs must be nonempty strings')
    if len(set(run)) != len(run):
        raise ValueError('duplicate document ID')
    for d, grade in qrels.items():
        if not isinstance(d, str) or not d or type(grade) is not int or not 0 <= grade <= 30:
            raise ValueError('grades must be integers in [0, 30] with string IDs')


def ranked(scores):
    if any(not isinstance(d, str) or not d for d in scores):
        raise ValueError('document IDs must be nonempty strings')
    if any(not math.isfinite(s) for s in scores.values()):
        raise ValueError('scores must be finite')
    return sorted(scores, key=lambda d: (-scores[d], d))


def evaluate(run, qrels, k, gain='exponential', unjudged='zero'):
    run = list(run)
    validate(run, qrels, k)
    if gain not in ('exponential', 'linear') or unjudged not in ('zero', 'error'):
        raise ValueError('unsupported gain or unjudged policy')
    missing = [d for d in run if d not in qrels]
    if missing and unjudged == 'error':
        raise ValueError('unjudged documents: ' + ', '.join(missing))
    grades = [qrels.get(d, 0) for d in run]
    relevant = sum(g > 0 for g in qrels.values())
    hits = sum(g > 0 for g in grades[:k])
    seen, ap_sum, rr = 0, 0.0, 0.0
    for position, grade in enumerate(grades, 1):
        if grade > 0:
            seen += 1
            ap_sum += seen / position
            if rr == 0:
                rr = 1 / position
    def dcg(values):
        return sum(((2**g - 1) if gain == 'exponential' else g) / math.log2(i + 1)
                   for i, g in enumerate(values[:k], 1))
    actual = dcg(grades)
    ideal = dcg(sorted(qrels.values(), reverse=True))
    n = min(k, len(run))
    return dict(precision=hits/k, recall=hits/relevant if relevant else None,
                ap=ap_sum/relevant if relevant else None, rr=rr,
                dcg=actual, idcg=ideal, ndcg=actual/ideal if ideal else None,
                relevant=relevant, hits=hits, returned_at_k=n,
                judged_at_k=sum(d in qrels for d in run[:k]),
                judged_fraction=sum(d in qrels for d in run[:k])/n if n else None,
                unjudged=missing)


def aggregate(runs, qrels, k):
    if set(runs) - set(qrels):
        raise ValueError('run contains a query outside the declared evaluation set')
    # Missing runs are empty; the declared query set is never silently reduced.
    rows = [evaluate(runs.get(q, []), labels, k) for q, labels in qrels.items()]
    eligible = [r for r in rows if r['relevant']]
    def mean(values):
        return sum(values)/len(values) if values else None
    total = sum(r['relevant'] for r in rows)
    return dict(queries=len(rows), queries_with_relevant=len(eligible),
                map=mean([r['ap'] for r in eligible]),
                macro_recall=mean([r['recall'] for r in eligible]),
                micro_recall=sum(r['hits'] for r in rows)/total if total else None,
                mrr=mean([r['rr'] for r in rows]))


def demo():
    a = {'a': 3, 'b': 1, 'c': 0}
    b = {'d': 1, 'e': 1, 'f': 1, 'g': 1, 'h': 1, 'z': 0}
    runs = {'A': ['a', 'u', 'b', 'c'], 'B': ['d', 'z']}
    return dict(query_a=evaluate(runs['A'], a, 2), query_b=evaluate(runs['B'], b, 2),
                aggregate=aggregate(runs, {'A': a, 'B': b}, 2),
                reversed_exponential=evaluate(['b', 'a'], a, 2),
                reversed_linear=evaluate(['b', 'a'], a, 2, gain='linear'),
                tie_order=ranked({'b': 1.0, 'a': 1.0, 'c': 0.0}),
                no_relevant=evaluate(['x'], {'x': 0}, 2))


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2, allow_nan=False))
