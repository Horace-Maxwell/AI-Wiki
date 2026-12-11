# Synthetic toy: Pawlak-style rough set analysis of a 12-row decision table
# (machine-inspection records invented for illustration). Standard library only.
from fractions import Fraction
from itertools import combinations

ATTRS = ["Vibration", "Temp", "Noise", "Age"]
ROWS = [
    ("high", "hot", "loud", "old", "yes"),
    ("low", "normal", "quiet", "old", "no"),
    ("high", "hot", "quiet", "new", "no"),
    ("low", "normal", "loud", "new", "no"),
    ("high", "normal", "loud", "old", "yes"),
    ("high", "normal", "loud", "new", "yes"),
    ("high", "normal", "loud", "new", "yes"),
    ("low", "hot", "loud", "old", "no"),
    ("high", "normal", "loud", "old", "yes"),
    ("low", "hot", "loud", "new", "no"),
    ("low", "hot", "quiet", "new", "no"),
    ("high", "hot", "quiet", "new", "yes"),
]
U = list(range(1, len(ROWS) + 1))


def value(x, a):
    return ROWS[x - 1][ATTRS.index(a)] if a in ATTRS else ROWS[x - 1][4]


def partition(B):
    blocks = {}
    for x in U:
        blocks.setdefault(tuple(value(x, a) for a in B), []).append(x)
    return list(blocks.values())


def block_of(x, B):
    return next(b for b in partition(B) if x in b)


def lower(X, B):
    return sorted(x for b in partition(B) if set(b) <= X for x in b)


def upper(X, B):
    return sorted(x for b in partition(B) if set(b) & X for x in b)


def positive_region(B):
    classes = [set(b) for b in partition(["Fault"])]
    return sorted(x for X in classes for x in lower(X, B))


def gamma(B):
    return Fraction(len(positive_region(B)), len(U))


def fmt(s):
    return "{" + ", ".join(f"u{x}" for x in s) + "}"


print("Decision table (condition attributes -> Fault)")
for x in U:
    print(f"  u{x:<2d} " + " ".join(f"{v:<6s}" for v in ROWS[x - 1][:4]) + " -> " + ROWS[x - 1][4])

C = ATTRS
print("\nPart 1: indiscernibility classes U/C")
blocks = partition(C)
for b in blocks:
    print("  " + fmt(b) + "  " + "/".join(ROWS[b[0] - 1][:4]))
print(f"  number of classes: {len(blocks)}")

X = {x for x in U if value(x, "Fault") == "yes"}
lo, up = lower(X, C), upper(X, C)
bnd = sorted(set(up) - set(lo))
print("\nPart 2: approximations of X = {Fault = yes}")
print("  X        =", fmt(sorted(X)))
print("  lower    =", fmt(lo), f"({len(lo)} objects)")
print("  upper    =", fmt(up), f"({len(up)} objects)")
print("  boundary =", fmt(bnd), f"({len(bnd)} objects)")
print("  outside  =", fmt(sorted(set(U) - set(up))), f"({len(U) - len(up)} objects)")
acc = Fraction(len(lo), len(up))
print(f"  accuracy |lower|/|upper| = {acc} = {float(acc):.3f}")
atoms_lo = [b for b in blocks if set(b) <= X]
atoms_up = [b for b in blocks if set(b) & X]
acc_atoms = Fraction(len(atoms_lo), len(atoms_up))
print(f"  accuracy counted in classes (1982 form) = {len(atoms_lo)}/{len(atoms_up)} = {float(acc_atoms):.3f}")
print("  rough membership |C(x) & X|/|C(x)|:")
for x in [1, 3, 12, 4]:
    b = block_of(x, C)
    m = Fraction(len(set(b) & X), len(b))
    print(f"    u{x}: {m}")
Y = set(U) - X
print("  for Fault = no: lower =", fmt(lower(Y, C)), " upper =", fmt(upper(Y, C)))

print("\nPart 3: dependency gamma(B, Fault) = |POS_B| / |U| for every non-empty B")
results = {}
for k in range(1, len(C) + 1):
    for B in combinations(C, k):
        g = gamma(B)
        results[B] = g
        print(f"  {'+'.join(a[0] for a in B):<8s} {str(g):<6s} = {float(g):.3f}")
print("  POS_C =", fmt(positive_region(C)))

print("\nPart 4: reducts by brute force (minimal B with gamma(B) = gamma(C))")
full = results[tuple(C)]
reducts = []
for B, g in results.items():
    if g == full and not any(set(r) <= set(B) for r in reducts):
        reducts.append(B)
for r in reducts:
    print("  reduct:", "{" + ", ".join(r) + "}")
core = set(C)
for r in reducts:
    core &= set(r)
print("  core (intersection of reducts):", "{" + ", ".join(a for a in C if a in core) + "}")
for a in C:
    rest = tuple(b for b in C if b != a)
    print(f"  drop {a:<9s}: gamma = {results[rest]} ({float(results[rest]):.3f})")
print(f"  subsets checked: {len(results)}")
