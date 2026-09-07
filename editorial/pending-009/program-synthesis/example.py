def expressions(max_nodes):
    if type(max_nodes) is not int or not 1 <= max_nodes <= 7:
        raise ValueError("teaching bound: 1..7 AST nodes")
    by_size = {1: [("x",), ("const", 0), ("const", 1)]}
    for size in range(2, max_nodes + 1):
        by_size[size] = []
        for op in ("+", "*"):
            for left_size in range(1, size - 1):
                right_size = size - 1 - left_size
                for left in by_size.get(left_size, []):
                    for right in by_size.get(right_size, []):
                        by_size[size].append((op, left, right))
    return [e for size in range(1, max_nodes + 1) for e in by_size[size]]

def run(expr, x):
    if expr[0] == "x":
        return x
    if expr[0] == "const":
        return expr[1]
    left, right = run(expr[1], x), run(expr[2], x)
    return left + right if expr[0] == "+" else left * right

def show(expr):
    if expr[0] == "x":
        return "x"
    if expr[0] == "const":
        return str(expr[1])
    return "(" + show(expr[1]) + " " + expr[0] + " " + show(expr[2]) + ")"

def first_counterexample(expr, reference, domain):
    # Verification sees the whole declared finite domain.
    for x in domain:
        if run(expr, x) != reference[x]:
            return x
    return None

def synthesise(target, domain, examples, max_nodes=5):
    domain = tuple(domain)
    if not 1 <= len(domain) <= 16 or any(type(x) is not int for x in domain):
        raise ValueError("domain must contain 1..16 integers")
    if len(set(domain)) != len(domain):
        raise ValueError("domain values must be distinct")
    reference = {x: target(x) for x in domain}
    if any(type(y) is not int for y in reference.values()):
        raise ValueError("reference outputs must be integers")
    examples = tuple(examples)
    samples = dict(examples)
    for x, y in examples:
        if type(x) is not int or type(y) is not int or x not in reference or y != reference[x]:
            raise ValueError("examples must agree with the reference on the domain")
    candidates = expressions(max_nodes)
    trace = []
    while True:
        # Search sees only the samples accumulated so far.
        candidate = next((e for e in candidates
                          if all(run(e, x) == y for x, y in samples.items())), None)
        if candidate is None:
            return None, trace
        counterexample = first_counterexample(candidate, reference, domain)
        trace.append((show(candidate), counterexample))
        if counterexample is None:
            return candidate, trace
        samples[counterexample] = reference[counterexample]

if __name__ == "__main__":
    domain = (-2, -1, 0, 1, 2)
    expression, trace = synthesise(lambda x: x*x + 1, domain, [(0, 1), (1, 2)])
    for candidate, counterexample in trace:
        print(candidate, "counterexample:", counterexample)
    print("verified on:", len(domain), "inputs")
    print("three-node bound:", synthesise(lambda x: x*x + 1, domain, [(0, 1)], 3)[0])
