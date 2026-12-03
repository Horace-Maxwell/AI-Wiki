# Synthetic planar grasp analysis: friction cones, force closure and a ball-radius quality.
# Wrenches are planar (m_z / r, f_x, f_y); the object and every number are made up.
import numpy as np

r = 0.04        # characteristic length (m) used to turn moments into forces
f_max = 1.0     # bound on each friction-cone-edge force (N)


def edge_wrenches(points, normals, mu):
    """Two friction-cone edge wrenches per contact, (m_z / r, f_x, f_y)."""
    cols = []
    for p, n in zip(points, normals):
        n = np.asarray(n, float) / np.linalg.norm(n)
        t = np.array([-n[1], n[0]])
        for s in (+1.0, -1.0):
            f = n + s * mu * t
            m = p[0] * f[1] - p[1] * f[0]
            cols.append([m / r, f[0], f[1]])
    return np.array(cols).T


def normal_wrenches(points, normals):
    cols = []
    for p, n in zip(points, normals):
        n = np.asarray(n, float) / np.linalg.norm(n)
        cols.append([(p[0] * n[1] - p[1] * n[0]) / r, n[0], n[1]])
    return np.array(cols).T


def candidate_normals(W):
    out = []
    k = W.shape[1]
    for i in range(k):
        for j in range(i + 1, k):
            v = np.cross(W[:, i], W[:, j])
            if np.linalg.norm(v) > 1e-12:
                out.append(v / np.linalg.norm(v))
    return out


def closure_by_separation(W):
    """Force closure iff rank 3 and no v != 0 has v.w >= 0 for every column."""
    if np.linalg.matrix_rank(W) < 3:
        return False
    for v in candidate_normals(W):
        d = v @ W
        if np.all(d >= -1e-12) or np.all(d <= 1e-12):
            return False
    return True


def ball_quality(W):
    """Radius of the largest origin-centred ball inside {sum c_k w_k, 0 <= c_k <= f_max}."""
    G = f_max * W
    best = np.inf
    for v in candidate_normals(G):
        for u in (v, -v):
            best = min(best, np.clip(u @ G, 0, None).sum())
    return 0.0 if best == np.inf else best


def antipodal(points, normals, mu):
    """Planar two-contact test: the line between contacts lies inside both cones."""
    half = np.arctan(mu)
    ok = True
    for a, b in ((0, 1), (1, 0)):
        d = np.asarray(points[b], float) - np.asarray(points[a], float)
        n = np.asarray(normals[a], float)
        ang = np.arccos(d @ n / (np.linalg.norm(d) * np.linalg.norm(n)))
        ok = ok and ang < half - 1e-12
    return ok


def line_angle(points, normals):
    d = np.asarray(points[1], float) - np.asarray(points[0], float)
    n = np.asarray(normals[0], float)
    return np.degrees(np.arccos(d @ n / np.linalg.norm(d)))


print("1) Example 12.7-style frictionless form-closure check (columns m_z, f_x, f_y)")
F = np.array([[0, 0, -1, 2], [-1, 0, 1, 0], [0, -1, 0, 1]], float)
k = np.array([2.0, 1.0, 2.0, 1.0])
print("   rank F =", np.linalg.matrix_rank(F), " F @ k for k = (2,1,2,1):", F @ k)
print("   separation test says form closure:", closure_by_separation(F))
F_moved = np.array([[0, 0, 0, -2], [-1, 0, 1, 0], [0, -1, 0, -1]], float)
print("   moved finger: rank =", np.linalg.matrix_rank(F_moved),
      " form closure:", closure_by_separation(F_moved))

print("\n2) Two fingers on an 80 mm square (centre at origin), friction mu = 0.3")
a = 0.04
grasps = {
    "A centred":      ([(-a, 0.0), (a, 0.0)], [(1, 0), (-1, 0)]),
    "B offset 20 mm": ([(-a, 0.0), (a, 0.02)], [(1, 0), (-1, 0)]),
    "C offset 30 mm": ([(-a, 0.0), (a, 0.03)], [(1, 0), (-1, 0)]),
}
mu = 0.3
print("   grasp            line angle  mu needed  antipodal  closure  quality Q (N)")
for name, (P, N) in grasps.items():
    W = edge_wrenches(P, N, mu)
    ang = line_angle(P, N)
    print(f"   {name:15s}  {ang:8.2f} deg  {np.tan(np.radians(ang)):8.3f}"
          f"  {str(antipodal(P, N, mu)):>9s}  {str(closure_by_separation(W)):>7s}"
          f"  {ball_quality(W):10.4f}")

print("\n3) Quality of grasp A as friction grows")
P, N = grasps["A centred"]
for m_ in (0.0, 0.1, 0.3, 0.5, 1.0):
    W = edge_wrenches(P, N, m_)
    print(f"   mu = {m_:.1f}: rank = {np.linalg.matrix_rank(W)}, closure = "
          f"{closure_by_separation(W)}, Q = {ball_quality(W):.4f}")

print("\n4) Independent check of Q for grasp A, mu = 0.3 (200000 random directions)")
W = f_max * edge_wrenches(P, N, 0.3)
rng = np.random.default_rng(0)
U = rng.normal(size=(200000, 3))
U /= np.linalg.norm(U, axis=1, keepdims=True)
h = np.clip(U @ W, 0, None).sum(axis=1)
print(f"   min support over sampled directions = {h.min():.4f} (>= Q, close to it)")

print("\n5) Frictionless contacts on a disk of radius 0.04 m (an exceptional object)")
ang = np.radians([0, 70, 150, 230, 300])
P = [(a * np.cos(t), a * np.sin(t)) for t in ang]
N = [(-np.cos(t), -np.sin(t)) for t in ang]
Wd = normal_wrenches(P, N)
print("   moments m_z / r of the five normals:", np.round(Wd[0], 12) + 0.0)
print("   rank =", np.linalg.matrix_rank(Wd), " form closure:", closure_by_separation(Wd))

print("\n6) Four frictionless fingers on the square: two per vertical face")
P = [(-a, 0.02), (-a, -0.02), (a, 0.02), (a, -0.02)]
N = [(1, 0), (1, 0), (-1, 0), (-1, 0)]
print("   vertical faces only: closure =", closure_by_separation(normal_wrenches(P, N)))
P = [(-a, 0.02), (a, -0.02), (0.02, -a), (-0.02, a)]
N = [(1, 0), (-1, 0), (0, 1), (0, -1)]
Wf = normal_wrenches(P, N)
print("   one finger per face, offset pinwheel: closure =", closure_by_separation(Wf),
      f" Q = {ball_quality(Wf):.4f}")
