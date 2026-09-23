"""Original RDF-term/BGP core. No Turtle/SPARQL parser or entailment engine.

Named nodes, scoped blank nodes, exact literal terms, joins and projection only.
"""
import json


def iri(value):
    if not isinstance(value, str) or ":" not in value or any(c.isspace() for c in value):
        raise ValueError("Example requires an absolute, whitespace-free identifier")
    return ("iri", value, "")


def literal(value, datatype="http://www.w3.org/2001/XMLSchema#string", lang=None):
    if not isinstance(value, str):
        raise ValueError("Lexical form must be text")
    if lang is not None:
        if not isinstance(lang, str) or not lang:
            raise ValueError("Nonempty language tag required")
        # The example stores normalized tags, not a complete BCP47 validator.
        return ("lang", value, lang.lower())
    return ("literal", value, iri(datatype)[1])


def blank(scope, label):
    if not scope or not label:
        raise ValueError("Explicit nonempty blank-node scope and label required")
    return ("blank", scope, label)


def term(x):
    return isinstance(x, tuple) and len(x) == 3 and x[0] in {"iri", "literal", "lang", "blank"}


def variable(x):
    return isinstance(x, str) and x.startswith("?") and len(x) > 1


def graph(triples):
    result = set()
    for t in triples:
        if len(t) != 3 or not all(term(x) for x in t):
            raise ValueError("Expected three constructed RDF terms")
        s, p, _ = t
        if s[0] not in {"iri", "blank"} or p[0] != "iri":
            raise ValueError("Invalid subject/predicate term kind")
        result.add(tuple(t))
    return result


def match(g, patterns):
    """Nested-loop basic graph pattern evaluation, with bag results."""
    g = graph(g)
    rows = [{}]
    for pattern in patterns:
        if len(pattern) != 3 or not all(variable(x) or term(x) for x in pattern):
            raise ValueError("Expected three variables or constructed terms")
        out = []
        for row in rows:
            for triple in sorted(g):
                candidate = dict(row)
                for pattern_term, value in zip(pattern, triple):
                    if variable(pattern_term):
                        if pattern_term in candidate and candidate[pattern_term] != value:
                            break
                        candidate[pattern_term] = value
                    elif pattern_term != value:
                        break
                else:
                    out.append(candidate)
        rows = out
    return rows


def project(rows, names, distinct=False):
    if len(set(names)) != len(names) or not all(variable(x) for x in names):
        raise ValueError("Projection requires unique variables")
    values = [tuple(row.get(name) for name in names) for row in rows]
    return list(dict.fromkeys(values)) if distinct else values


def demo():
    a, b, lab = map(iri, ["urn:person:a", "urn:person:b", "urn:lab:x"])
    name, works, city = map(iri, ["urn:name", "urn:worksAt", "urn:city"])
    g = graph([(a, name, literal("Lin")), (b, name, literal("Lin")),
               (a, works, lab), (b, works, lab), (lab, city, literal("Harbor")),
               (a, name, literal("Lin"))])
    rows = match(g, [("?p", name, "?name"), ("?p", works, "?lab"), ("?lab", city, "?city")])
    integer = "http://www.w3.org/2001/XMLSchema#integer"
    return dict(graph_size=len(g), joined_rows=len(rows),
                projected_rows=len(project(rows, ["?name", "?city"])),
                distinct_rows=len(project(rows, ["?name", "?city"], True)),
                same_integer_term=literal("1", integer) == literal("01", integer),
                same_integer_value=int("1") == int("01"),
                blank_scope_equal=blank("file1", "b0") == blank("file2", "b0"),
                empty_pattern_rows=len(match(set(), [])))


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
