import numpy as np

# Synthetic toy. The "warm" and "hot" shapes and breakpoints are the example author's choice.


def tri(x, a, b, c):
    return max(min((x - a) / (b - a), (c - x) / (c - b)), 0.0)


def trap(x, a, b, c, d):
    up = 1.0 if b == a else (x - a) / (b - a)
    down = 1.0 if d == c else (d - x) / (d - c)
    return max(min(up, 1.0, down), 0.0)


def warm(t):
    return tri(t, 15.0, 22.0, 29.0)


def hot(t):
    return trap(t, 25.0, 32.0, 50.0, 50.0)


print("1) Membership grades and hedges (very = square, more or less = square root, not = 1 - x)")
print("  temp_C  warm   hot    very_warm  more_or_less_warm  not_warm  not_very_warm")
for t in [18.0, 22.0, 26.0, 30.0]:
    w, h = warm(t), hot(t)
    print(f"  {t:6.0f}  {w:.3f}  {h:.3f}  {w ** 2:9.3f}  {w ** 0.5:17.3f}  {1 - w:8.3f}  {1 - w ** 2:13.3f}")

print()
print("2) 'warm AND hot' and 'warm OR hot' at 26 C under four t-norms and four t-conorms")
a, b = warm(26.0), hot(26.0)
print(f"  warm = {a:.3f}, hot = {b:.3f}")
tnorms = [("min (intersection)", min(a, b)),
          ("algebraic product", a * b),
          ("bounded product", max(0.0, a + b - 1.0)),
          ("drastic product", b if a == 1 else (a if b == 1 else 0.0))]
conorms = [("max (union)", max(a, b)),
           ("algebraic sum", a + b - a * b),
           ("bounded sum", min(1.0, a + b)),
           ("drastic sum", b if a == 0 else (a if b == 0 else 1.0))]
for name, v in tnorms:
    print(f"  AND {name:20s} {v:.3f}")
for name, v in conorms:
    print(f"  OR  {name:20s} {v:.3f}")

print()
print(f"3) Classical laws at 26 C, warm = {a:.3f}")
print(f"  excluded middle, max:        warm OR not warm  = {max(a, 1 - a):.3f}")
print(f"  excluded middle, bounded sum: warm OR not warm  = {min(1.0, a + 1 - a):.3f}")
print(f"  contradiction, min:          warm AND not warm = {min(a, 1 - a):.3f}")
print(f"  idempotence, min:            warm AND warm     = {min(a, a):.3f}")
print(f"  idempotence, bounded product: warm AND warm    = {max(0.0, 2 * a - 1):.3f}")

print()
print("4) Two classically equivalent sentences under min/max/1-x, t(A) = 0.2, t(B) = 0.3")
tA, tB = 0.2, 0.3
print(f"  t(not(A and not B))       = {1 - min(tA, 1 - tB):.3f}")
print(f"  t(B or (not A and not B)) = {max(tB, min(1 - tA, 1 - tB)):.3f}")

print()
print("5) Zadeh's memo example on U = 1..10 (only elements 3, 4, 5, 6 have nonzero grades)")
U = [3, 4, 5, 6]
A = np.array([0.8, 0.0, 1.0, 0.6])
B = np.array([0.7, 1.0, 0.0, 0.5])
rows = [("A or B (max)", np.maximum(A, B)),
        ("A and B (min)", np.minimum(A, B)),
        ("product AB", A * B),
        ("A^2", A ** 2),
        ("0.4A", 0.4 * A),
        ("CON(B) = B^2", B ** 2),
        ("DIL(B) = B^0.5", B ** 0.5)]
print("  element          " + "  ".join(f"{u:>4d}" for u in U))
for name, v in rows:
    print(f"  {name:16s} " + "  ".join(f"{x:4.2f}" for x in v))
small = np.array([1.0, 0.8, 0.6, 0.4, 0.2])
print("  small on 1..5:          " + " ".join(f"{x:.2f}" for x in small))
print("  very small:             " + " ".join(f"{x:.2f}" for x in small ** 2))
print("  not very small:         " + " ".join(f"{x:.2f}" for x in 1 - small ** 2))

print()
print("6) Degree versus probability with the same two numbers, 0.5 and 0.8")
p, q = 0.5, 0.8
print(f"  fuzzy AND (min) = {min(p, q):.3f}   fixed by the two grades")
print(f"  P(A and B) if independent = {p * q:.3f}")
lo, hi = max(0.0, p + q - 1.0), min(p, q)
print(f"  P(A and B) over every joint distribution with these marginals: {lo:.3f} to {hi:.3f}")
print(f"  P(A or B) over the same joint distributions: {max(p, q):.3f} to {min(1.0, p + q):.3f}")

print()
print("7) On crisp grades {0, 1}, min/max/1-x give the Boolean tables")
for x in (0, 1):
    for y in (0, 1):
        print(f"  x={x} y={y}: and={min(x, y)} or={max(x, y)} not_x={1 - x}")
