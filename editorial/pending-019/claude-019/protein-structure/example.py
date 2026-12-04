# How predicted protein structures are scored, and where the coevolution signal comes from.
# Part 1: a synthetic two-domain backbone, optimal superposition (Kabsch), RMSD, a
# GDT_TS-style score, a distance map and a per-residue confidence score.
# Part 2: a synthetic alignment whose correlated columns reveal contacting residue pairs.
# Every coordinate, sequence and confidence value here is invented, not measured.
import numpy as np

rng = np.random.default_rng(2102)
L = 64  # residues; one point per residue, standing in for a C-alpha atom
SEG1, SEG2 = np.arange(0, 26), np.arange(30, 56)  # two helices packed against each other
CORE = np.arange(0, 56)  # the folded part: both helices and the turn between them
TAIL = np.arange(56, L)  # a floppy tail, the stand-in for a disordered region


def helix(n, start, axis, phase=0.0, radius=2.3, rise=1.5):
    # A regular helix of n points along a unit axis, with an arbitrary perpendicular frame.
    axis = axis / np.linalg.norm(axis)
    u = np.cross(axis, [0.0, 0.0, 1.0] if abs(axis[2]) < 0.9 else [1.0, 0.0, 0.0])
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    t = np.arange(n) * 1.75 + phase
    return (np.array(start) + np.outer(np.arange(n) * rise, axis)
            + radius * (np.outer(np.cos(t), u) + np.outer(np.sin(t), v)))


def true_structure():
    # Two antiparallel helices 9.5 A apart, joined by a turn, plus a wandering tail.
    a = helix(len(SEG1), [0.0, 0.0, 0.0], [0.0, 0.0, 1.0])
    turn = a[-1] + np.outer(np.arange(1, 5), [2.4, 0.3, 0.8])
    b = helix(len(SEG2), [9.5, 1.0, a[-1, 2] + 1.0], [0.0, 0.0, -1.0], phase=0.4)
    tail = b[-1] + np.cumsum(rng.normal(0, 2.6, (len(TAIL), 3)) + np.array([1.4, 2.0, -0.6]), 0)
    return np.vstack([a, turn, b, tail])


def rotation(angle, axis):
    axis = np.asarray(axis, dtype=float)
    axis /= np.linalg.norm(axis)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * (K @ K)


def kabsch(P, Q):
    # Rotation and translation that best map P onto Q in the least-squares sense.
    pc, qc = P.mean(0), Q.mean(0)
    U, _, Vt = np.linalg.svd((P - pc).T @ (Q - qc))
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1.0, 1.0, d]) @ U.T  # the sign fix keeps this a rotation, not a mirror
    return R, qc - R @ pc


def apply(R, t, P):
    return P @ R.T + t


def rmsd(P, Q):
    return float(np.sqrt(np.mean(np.sum((P - Q) ** 2, axis=1))))


def gdt_ts(P, Q, cutoffs=(1.0, 2.0, 4.0, 8.0)):
    # A GDT_TS-style score: the mean share of residues within each cutoff after one global
    # superposition. The CASP measure refits the superposition per cutoff, so this is simpler.
    d = np.linalg.norm(P - Q, axis=1)
    return float(np.mean([np.mean(d <= c) for c in cutoffs]) * 100)


def distance_map(P):
    return np.linalg.norm(P[:, None, :] - P[None, :, :], axis=2)


truth = true_structure()
# A prediction: small local error in the core, a 7-degree hinge error at the linker,
# a badly placed tail, then an arbitrary rigid motion of the whole chain.
pred = truth.copy()
pred += rng.normal(0, 0.45, pred.shape)
hinge, pivot = rotation(np.deg2rad(7.0), [0.3, 0.8, 0.5]), truth[29]
moving = np.arange(30, L)
pred[moving] = (pred[moving] - pivot) @ hinge.T + pivot
pred[TAIL] += rng.normal(0, 6.0, (len(TAIL), 3))
pred = apply(rotation(1.1, [0.2, -0.7, 0.6]), np.array([18.0, -9.0, 40.0]), pred)

print("toy structure: %d residues, %d in the folded part, %d in the tail" % (L, len(CORE), len(TAIL)))
print("  RMSD before superposition: %.2f A (it measures the rigid motion, not the prediction)"
      % rmsd(pred, truth))

R, t = kabsch(pred, truth)
fit_all = apply(R, t, pred)
print()
print("after optimal superposition on all residues:")
print("  RMSD all residues %.2f A; GDT_TS-style score %.1f" % (rmsd(fit_all, truth), gdt_ts(fit_all, truth)))
Rc, tc = kabsch(pred[CORE], truth[CORE])
fit_core = apply(Rc, tc, pred)
print("after superposition on the folded part only:")
print("  RMSD on those residues %.2f A; on the tail %.2f A; GDT_TS-style score on them %.1f"
      % (rmsd(fit_core[CORE], truth[CORE]), rmsd(fit_core[TAIL], truth[TAIL]),
         gdt_ts(fit_core[CORE], truth[CORE])))
R1, t1 = kabsch(pred[SEG1], truth[SEG1])
fit_seg1 = apply(R1, t1, pred)
print("after superposition on the first helix only:")
print("  RMSD on helix 1 %.2f A; on helix 2 %.2f A (the turn is modelled at a wrong angle)"
      % (rmsd(fit_seg1[SEG1], truth[SEG1]), rmsd(fit_seg1[SEG2], truth[SEG2])))

# Distance maps need no superposition at all.
dm_true, dm_pred = distance_map(truth), distance_map(pred)
block1, block2 = np.ix_(SEG1, SEG1), np.ix_(SEG2, SEG2)
cross = np.ix_(SEG1, SEG2)
print()
print("mean absolute distance-map error, which no superposition can change:")
print("  within helix 1 %.2f A; within helix 2 %.2f A; between the helices %.2f A; tail rows %.2f A"
      % (np.abs(dm_true[block1] - dm_pred[block1]).mean(),
         np.abs(dm_true[block2] - dm_pred[block2]).mean(),
         np.abs(dm_true[cross] - dm_pred[cross]).mean(),
         np.abs(dm_true[TAIL] - dm_pred[TAIL]).mean()))

# A synthetic per-residue confidence score, in the spirit of pLDDT: it is predicted here,
# not measured, and it only knows about local error, not about domain placement.
local = np.array([np.abs(dm_true[i] - dm_pred[i])[max(0, i - 8):i + 9].mean() for i in range(L)])
confidence = np.clip(97.0 - 11.0 * local + rng.normal(0, 2.0, L), 10.0, 99.0)
keep = confidence >= 70.0
print()
print("confidence score (synthetic, standing in for pLDDT):")
print("  mean %.1f in the folded part, %.1f in the tail; correlation with local error %.2f"
      % (confidence[CORE].mean(), confidence[TAIL].mean(),
         float(np.corrcoef(confidence, local)[0, 1])))
print("  keeping the %d residues scored at least 70: RMSD %.2f A instead of %.2f A"
      % (int(keep.sum()), rmsd(fit_core[keep], truth[keep]), rmsd(fit_core, truth)))

# Part 2: where the evolutionary signal comes from. Contacts are read off the toy structure.
SEP, CUTOFF, N_SEQ, Q = 6, 8.0, 1500, 4
pairs = [(i, j) for i in range(L) for j in range(i + SEP, L)]
pairs_set = set(pairs)
contact = {p for p in pairs if dm_true[p] < CUTOFF}
# Couple residues along a spanning tree of the contact graph: a child column copies its
# parent's letter with probability 0.75. Correlation then also leaks to pairs two steps apart.
adj = {i: [] for i in range(L)}
for i, j in sorted(contact):
    adj[i].append(j)
    adj[j].append(i)
tree, seen = [], set()
for root in range(L):
    if root in seen:
        continue
    seen.add(root)
    order = [root]
    while order:
        i = order.pop(0)
        for j in adj[i]:
            if j not in seen:
                seen.add(j)
                tree.append((min(i, j), max(i, j)))
                order.append(j)
msa = rng.integers(0, Q, (N_SEQ, L))
copy = rng.random((N_SEQ, len(tree))) < 0.75
for k, (i, j) in enumerate(tree):
    msa[:, j] = np.where(copy[:, k], msa[:, i], msa[:, j])

Z = np.zeros((N_SEQ, L * Q))
Z[np.arange(N_SEQ)[:, None], np.arange(L) * Q + msa] = 1.0
Z -= Z.mean(0)
C = Z.T @ Z / N_SEQ + 0.02 * np.eye(L * Q)
J = np.linalg.inv(C)


def pair_scores(matrix):
    blocks = matrix.reshape(L, Q, L, Q)
    S = np.sqrt(np.sum(blocks ** 2, axis=(1, 3)))
    np.fill_diagonal(S, 0.0)
    row, total = S.mean(1), S.mean()  # average product correction, as used for coevolution scores
    return S - np.outer(row, row) / total


def precision_at(scores, top):
    ranked = sorted(pairs, key=lambda p: -scores[p])[:top]
    return np.mean([p in contact for p in ranked]), ranked


direct = set(tree)
tree_adj = {i: set() for i in range(L)}
for i, j in tree:
    tree_adj[i].add(j)
    tree_adj[j].add(i)
indirect = {(min(a, c), max(a, c)) for b in range(L) for a in tree_adj[b] for c in tree_adj[b]
            if a != c}
indirect = {p for p in indirect if p in pairs_set} - direct - contact
top_k = L // 5
print()
print("synthetic alignment: %d sequences, %d columns, %d letters; %d contacts at least %d apart"
      % (N_SEQ, L, Q, len(contact), SEP))
print("  directly coupled column pairs: %d (a spanning tree of the contact graph)" % len(direct))
print("  pairs two coupling steps apart that are not contacts: %d" % len(indirect))
print("  for scale: %d candidate pairs, %.3f of them are contacts, which is what random ranking gets"
      % (len(pairs), len(contact) / len(pairs)))
for name, matrix in (("covariance", C), ("inverse covariance", J)):
    S = pair_scores(matrix)
    prec, _ = precision_at(S, top_k)
    deep, deep_ranked = precision_at(S, 3 * top_k)
    print("  %-18s precision at top %d: %.3f; at top %d: %.3f, including %d of the %d indirect pairs"
          % (name, top_k, prec, 3 * top_k, deep, sum(1 for p in deep_ranked if p in indirect),
             len(indirect)))
