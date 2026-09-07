def normalise(clauses):
    result = []
    atoms = set()
    for clause in clauses:
        values = list(clause)
        if any(type(x) is not int or x == 0 for x in values):
            raise ValueError("literals must be nonzero integers")
        result.append(frozenset(values))
        atoms.update(abs(x) for x in values)
    if len(atoms) > 6:
        raise ValueError("teaching limit: at most six propositional atoms")
    return result

def prove_unsat(clauses):
    known = normalise(clauses)
    seen = set(known)
    steps = []
    if frozenset() in seen:
        return True, steps
    i = 0
    while i < len(known):
        for j in range(i):
            for pivot in sorted(known[i]):
                if -pivot not in known[j]:
                    continue
                resolvent = (known[i] - {pivot}) | (known[j] - {-pivot})
                if any(-x in resolvent for x in resolvent) or resolvent in seen:
                    continue
                steps.append((i, j, pivot, tuple(sorted(resolvent))))
                known.append(resolvent)
                seen.add(resolvent)
                if not resolvent:
                    return True, steps
        i += 1
    return False, steps

def verify(clauses, steps):
    # This checker does not call the search procedure.
    try:
        known = normalise(clauses)
        for row in steps:
            if len(row) != 4:
                return False
            i, j, pivot, claimed = row
            if type(i) is not int or type(j) is not int or type(pivot) is not int:
                return False
            if not (0 <= i < len(known) and 0 <= j < len(known)):
                return False
            left, right = known[i], known[j]
            if pivot not in left or -pivot not in right:
                return False
            expected = frozenset(x for x in left if x != pivot)
            expected = expected.union(x for x in right if x != -pivot)
            derived = normalise([claimed])[0]
            if derived != expected:
                return False
            known.append(derived)
        return any(not clause for clause in known)
    except (TypeError, ValueError):
        return False

if __name__ == "__main__":
    # 1: rain; 2: wet. Last clause negates the proposed goal.
    clauses = [{1}, {-1, 2}, {-2}]
    unsat, proof = prove_unsat(clauses)
    print("refuted:", unsat, "steps:", len(proof))
    print("certificate accepted:", verify(clauses, proof))
    forged = [(0, 1, 1, ())]
    print("forged empty clause:", verify([{1, 2}, {-1, -2}], forged))
    print("satisfiable input:", not prove_unsat([{1, 2}, {-1, 2}])[0])
