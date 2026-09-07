from itertools import product, combinations_with_replacement

def pairs(rows):
    result = set()
    for row in rows:
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise ValueError("facts and examples must be pairs")
        if any(not isinstance(v, str) or not v for v in row):
            raise ValueError("entities must be nonempty strings")
        result.add(tuple(row))
    return frozenset(result)

def hypotheses():
    atoms = list(product(("X", "Y", "Z"), repeat=2))
    result = []
    for length in (1, 2):
        for body in combinations_with_replacement(atoms, length):
            variables = {v for atom in body for v in atom}
            if {"X", "Z"} <= variables:
                result.append(body)
    return result

def consequences(body, edges, entities):
    # Bodies come from hypotheses(); facts have been validated by pairs().
    variables = sorted({v for atom in body for v in atom})
    result = set()
    for values in product(entities, repeat=len(variables)):
        env = dict(zip(variables, values))
        if all((env[a], env[b]) in edges for a, b in body):
            result.add((env["X"], env["Z"]))
    return frozenset(result)

def learn(edge_rows, positive_rows, negative_rows):
    edges, positive, negative = map(pairs, (edge_rows, positive_rows, negative_rows))
    if positive & negative:
        raise ValueError("the same example cannot have opposite labels")
    entities = sorted({v for pair in edges | positive | negative for v in pair})
    if len(entities) > 8:
        raise ValueError("teaching limit: eight entities")
    accepted = []
    for body in hypotheses():
        predicted = consequences(body, edges, entities)
        if positive <= predicted and not (negative & predicted):
            accepted.append(body)
    return accepted

def show(body):
    return "route2(X,Z) :- " + ", ".join("edge("+a+","+b+")" for a,b in body)

if __name__ == "__main__":
    edges = [("a","b"), ("b","c"), ("c","d"), ("x","y")]
    positive = [("a","c"), ("b","d")]
    negative = [("a","b"), ("c","a"), ("a","d")]
    learned = learn(edges, positive, negative)
    print("hypotheses:", len(hypotheses()), "accepted:", len(learned))
    print(show(learned[0]))
    held_out = pairs([("p","q"), ("q","r"), ("r","s")])
    print("new graph:", sorted(consequences(learned[0], held_out, ("p","q","r","s"))))
    print("without labels:", len(learn(edges, [], [])))
