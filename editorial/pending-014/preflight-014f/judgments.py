"""Original pooling/annotation experiment; synthetic labels, no external data."""
import json


def check_run(run):
    if any(not isinstance(d, str) or not d for d in run) or len(set(run)) != len(run):
        raise ValueError('rankings need unique nonempty string IDs')


def check_labels(labels):
    if any(not isinstance(d, str) or not d or type(g) is not int or g not in (0, 1, 2)
           for d, g in labels.items()):
        raise ValueError('labels must be integer grades 0, 1 or 2')


def pool(runs, depth):
    if type(depth) is not int or depth < 1:
        raise ValueError('depth must be a positive integer')
    documents = set()
    for run in runs.values():
        check_run(run)
        documents.update(run[:depth])
    return sorted(documents)


def assess(documents, assessor):
    # A callback models paid judgment acquisition, not labels available to search.
    check_run(documents)
    labels = {d: assessor(d) for d in documents}
    check_labels(labels)
    return labels


def agreement(left, right):
    check_labels(left)
    check_labels(right)
    shared = sorted(left.keys() & right.keys())
    n = len(shared)
    return dict(compared=n,
                exact=sum(left[d] == right[d] for d in shared)/n if n else None,
                binary=sum((left[d] > 0) == (right[d] > 0) for d in shared)/n if n else None,
                disagreements=[d for d in shared if left[d] != right[d]])


def adjudicate(left, right, resolutions):
    check_labels(left)
    check_labels(right)
    if set(left) != set(right):
        raise ValueError('adjudication requires paired judgments on the same documents')
    disputed = {d for d in left if left[d] != right[d]}
    if set(resolutions) != disputed:
        raise ValueError('one explicit resolution is required per disagreement')
    result, audit = {}, []
    for d in sorted(left):
        if d in disputed:
            grade, reason = resolutions[d]
            check_labels({d: grade})
            if not isinstance(reason, str) or not reason.strip():
                raise ValueError('adjudication needs a reason')
            result[d] = grade
            audit.append(dict(document=d, left=left[d], right=right[d], grade=grade, reason=reason))
        else:
            result[d] = left[d]
    return result, audit


def precision_view(run, labels, k, policy='zero'):
    check_run(run)
    check_labels(labels)
    if type(k) is not int or k < 1 or policy not in ('zero', 'condensed'):
        raise ValueError('positive k and a declared policy are required')
    original = run[:k]
    evaluated = [d for d in run if d in labels] if policy == 'condensed' else run
    selected = evaluated[:k]
    n = len(original)
    return dict(precision=sum(labels.get(d, 0) > 0 for d in selected)/k,
                selected=selected, original_top_k=original,
                judged_fraction=sum(d in labels for d in original)/n if n else None,
                unjudged=[d for d in original if d not in labels])


def demo():
    runs = {'A': ['a', 'b', 'c', 'd'], 'B': ['b', 'c', 'a', 'd']}
    newcomer = ['e', 'f', 'a', 'c']
    # Complete table exists only because this is an authored thought experiment.
    oracle = {'a': 2, 'b': 0, 'c': 1, 'd': 0, 'e': 2, 'f': 0}
    shallow = assess(pool(runs, 1), oracle.__getitem__)
    deeper = assess(pool(runs, 2), oracle.__getitem__)
    expanded = assess(pool({**runs, 'C': newcomer}, 2), oracle.__getitem__)
    left = {'a': 2, 'b': 0, 'c': 1}
    right = {'a': 2, 'b': 0, 'c': 0}
    final, audit = adjudicate(left, right, {'c': (1, 'Explains the mechanism, but lacks the requested procedure.')})
    return dict(pools=dict(shallow=shallow, deeper=deeper, expanded=expanded),
                agreement=agreement(left, right), final_labels=final, audit=audit,
                newcomer_zero=precision_view(newcomer, deeper, 2),
                newcomer_condensed=precision_view(newcomer, deeper, 2, 'condensed'),
                newcomer_expanded=precision_view(newcomer, expanded, 2),
                newcomer_oracle=precision_view(newcomer, oracle, 2),
                established_a=precision_view(runs['A'], deeper, 2))


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2, allow_nan=False))
