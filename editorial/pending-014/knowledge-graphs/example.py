"""Original finite graph/provenance example; Python 3.12 standard library.

Application identifiers and explicit negative assertions, not an RDF reasoner.
"""
import json


def ingest(rows):
    evidence = {}
    for s, p, o, source in rows:
        if not all(isinstance(x, str) and x for x in (s, p, o, source)):
            raise ValueError("Nonempty identifiers and source required")
        evidence.setdefault((s, p, o), set()).add(source)
    return {fact: frozenset(sources) for fact, sources in evidence.items()}


def answer(evidence, fact, negatives=frozenset()):
    if fact in evidence and fact in negatives:
        raise ValueError("Conflicting positive and negative assertions")
    return "supported" if fact in evidence else "refuted" if fact in negatives else "unknown"


def path_answers(evidence, start, first, second):
    """Join two observed edges; retain each witness and source combination."""
    index = {}
    for s, p, o in evidence:
        index.setdefault((s, p), []).append(o)
    result = []
    for middle in sorted(index.get((start, first), [])):
        for end in sorted(index.get((middle, second), [])):
            a, b = (start, first, middle), (middle, second, end)
            for source_a in sorted(evidence[a]):
                for source_b in sorted(evidence[b]):
                    result.append(dict(end=end, via=middle, sources=[source_a, source_b]))
    return result


def demo():
    rows = [("person:1", "worksAt", "lab:1", "roster-A"),
            ("person:1", "worksAt", "lab:1", "roster-B"),
            ("person:1", "worksAt", "lab:1", "roster-A"),
            ("lab:1", "locatedIn", "city:1", "directory"),
            ("person:2", "worksAt", "lab:2", "roster-C"),
            ("lab:2", "locatedIn", "city:2", "directory")]
    labels = {"person:1": "Lin", "person:2": "Lin"}
    evidence = ingest(rows)
    missing = ("person:1", "livesIn", "city:1")
    return dict(input_rows=len(rows), distinct_facts=len(evidence),
                distinct_assertions=sum(map(len, evidence.values())),
                same_label_ids=sorted(k for k, v in labels.items() if v == "Lin"),
                paths=path_answers(evidence, "person:1", "worksAt", "locatedIn"),
                residence=answer(evidence, missing),
                explicit_negative=answer(evidence, missing, {missing}))


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
