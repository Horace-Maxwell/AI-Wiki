# Two toy illustrations about defining and measuring general intelligence.
# Part A: skill versus skill-acquisition efficiency (after Chollet's argument).
# Part B: a Morris-style performance x generality table for invented systems.
# All tasks, learners, systems and scores are synthetic. No real AI system is rated.
import itertools
import numpy as np

rng = np.random.default_rng(11)

# Part A. Tasks map a list of 3 digits (0-4) to another such list.
INPUTS = np.array(list(itertools.product(range(5), repeat=3)))  # 125 inputs
CODE = np.array([25, 5, 1])
PRIMS = {
    "reverse": lambda x: x[:, ::-1],
    "rotate": lambda x: np.roll(x, -1, axis=1),
    "add1": lambda x: (x + 1) % 5,
    "times2": lambda x: (x * 2) % 5,
    "sort": lambda x: np.sort(x, axis=1),
    "swap12": lambda x: x[:, [1, 0, 2]],
}


def table(fs):
    y = INPUTS
    for f in fs:
        y = PRIMS[f](y)
    return y @ CODE  # output code for each of the 125 inputs


# Candidate programs: every primitive alone, then every ordered pair.
programs = [(p,) for p in PRIMS] + list(itertools.product(PRIMS, repeat=2))
tables, seen_keys = [], set()
for prog in programs:
    t = table(prog)
    if t.tobytes() not in seen_keys:  # keep functionally distinct programs only
        seen_keys.add(t.tobytes())
        tables.append(t)
tables = np.array(tables)
identity = INPUTS @ CODE
# tasks = distinct two-step programs that are not a single primitive or the identity
pairs = [i for i in range(6, len(tables)) if not np.array_equal(tables[i], identity)]
order = rng.permutation(pairs)
SEEN, NOVEL = order[: len(order) // 2], order[len(order) // 2:]


def lookup_learner(task, demo, preload):
    # Remembers demonstrated input->output pairs; knows nothing else.
    # With preload, the developer has stored the full table of every SEEN task.
    if preload and task in SEEN:
        return 1.0
    return len(set(demo)) / 125.0  # right exactly on the inputs it has seen


def program_search(task, demo):
    # Small prior: the six primitives and the rule "compose up to two of them".
    # Returns the first candidate (fixed order) that fits all demonstrations.
    target = tables[task]
    for cand in tables:
        if np.all(cand[demo] == target[demo]):
            return float(np.mean(cand == target))
    return 0.0


KS = [1, 3, 10, 100, 300]
REPS = 20
print(f"Part A. {len(tables)} distinct programs; {len(SEEN)} seen task families, "
      f"{len(NOVEL)} novel ones")
print("Mean accuracy on all 125 inputs after k random demonstrations")
print(f"{'learner':<30}{'tasks':<7}" + "".join(f"k={k:<6}" for k in KS))
results = {}
for name in ["lookup (no prior)", "lookup + preloaded tables", "program search (small prior)"]:
    for label, group in [("seen", SEEN), ("novel", NOVEL)]:
        row = []
        for k in KS:
            accs = []
            for task in group:
                for _ in range(REPS):
                    demo = rng.integers(0, 125, k)
                    if name.startswith("program"):
                        accs.append(program_search(task, demo))
                    else:
                        accs.append(lookup_learner(task, demo, name.endswith("tables")))
            row.append(float(np.mean(accs)))
        results[(name, label)] = row
        print(f"{name:<30}{label:<7}" + "".join(f"{a:<8.3f}" for a in row))

print("\nPrior knowledge each learner starts with (toy description sizes)")
print(f"  lookup (no prior):          0 stored outputs")
print(f"  lookup + preloaded tables:  {len(SEEN) * 125} stored outputs "
      f"({len(SEEN)} tasks x 125 inputs)")
print(f"  program search:             {len(PRIMS)} primitives + a two-step composition rule")
for name in ["lookup + preloaded tables", "program search (small prior)"]:
    change = results[(name, "novel")][1] - results[(name, "seen")][1]
    print(f"  {name}: accuracy change seen -> novel at k=3: {change:+.3f}")

# Part B. Invented systems scored on ten invented non-physical tasks.
# Level per task: 0 none, 1 emerging, 2 competent (>=50th pct of skilled adults),
# 3 expert (>=90th), 4 exceptional (>=99th), 5 superhuman.
NAMES = ["none", "Emerging", "Competent", "Expert", "Exceptional", "Superhuman"]
SYSTEMS = {
    "system P": [2, 2, 2, 1, 1, 2, 1, 1, 2, 1],
    "system Q": [3, 2, 2, 2, 2, 3, 2, 1, 2, 2],
    "system R": [3, 3, 3, 3, 2, 3, 3, 2, 3, 3],
    "system S": [5, 0, 0, 0, 0, 0, 0, 0, 0, 0],
}


def general_level(levels, most):
    # Highest level reached on at least the fraction `most` of the tasks.
    levels = np.array(levels)
    best = 0
    for lvl in range(1, 6):
        if np.mean(levels >= lvl) >= most:
            best = lvl
    return best


print("\nPart B. General rating = highest level reached on 'most' of 10 tasks")
print(f"{'system':<10}{'best single task':<18}" + "".join(f"most={m:<7}" for m in (0.5, 0.7, 0.9)))
for name, levels in SYSTEMS.items():
    cells = "".join(f"{NAMES[general_level(levels, m)]:<12}" for m in (0.5, 0.7, 0.9))
    print(f"{name:<10}{NAMES[max(levels)]:<18}{cells}")
