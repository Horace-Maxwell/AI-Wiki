# Machine learning across a toy drug-discovery pipeline: two molecular representations
# (hashed substructure fingerprints and message-passing graph features), random versus
# scaffold-style splits, and an enrichment factor. All molecules and labels are synthetic.
from zlib import crc32

import numpy as np

rng = np.random.default_rng(1904)
ATOMS = ("C", "N", "O", "S")  # four pretend atom types, indices 0-3
MOTIF = (1, 2)  # the toy pharmacophore: a nitrogen bonded to an oxygen
N_SCAFFOLDS = 24


def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


def make_scaffolds():
    # Each scaffold is a ring with a fixed atom pattern: a core shared by many molecules.
    cores = []
    for s in range(N_SCAFFOLDS):
        size = 5 + s % 4
        bonds = [(i, (i + 1) % size) for i in range(size)]
        if s % 2:
            bonds.append((0, size // 2))
        cores.append((rng.integers(0, len(ATOMS), size), bonds))
    return cores


def build_dataset(n, scaffolds, offset, base):
    which = rng.integers(0, N_SCAFFOLDS, n)
    n_sub = rng.integers(1, 5, n)
    sub_types = rng.integers(0, len(ATOMS), (n, 4))
    where = rng.random((n, 4))
    coin = rng.random(n)
    mols = []
    for k in range(n):
        core_types, core_bonds = scaffolds[which[k]]
        types, bonds = list(core_types), list(core_bonds)
        for j in range(n_sub[k]):
            parent = int(where[k, j] * len(types))
            types.append(int(sub_types[k, j]))
            bonds.append((parent, len(types) - 1))
        types = np.array(types)
        motif = sum(1 for a, b in bonds if (types[a], types[b]) in (MOTIF, MOTIF[::-1]))
        sulfur = int(np.sum(types == 3))
        logit = base + 2.2 * motif - 0.9 * sulfur + offset[which[k]]
        mols.append({"scaffold": int(which[k]), "types": types, "bonds": bonds,
                     "motif": motif, "y": float(coin[k] < sigmoid(logit))})
    return mols


def neighbours(mol):
    adj = [[] for _ in mol["types"]]
    for a, b in mol["bonds"]:
        adj[a].append(b)
        adj[b].append(a)
    return adj


def fingerprint(mol, bits=512):
    # Hashed substructure counts, in the spirit of an extended-connectivity fingerprint:
    # every atom environment is hashed into one bit, and environments grow for two rounds.
    adj = neighbours(mol)
    ident = [crc32(b"a%d" % int(t)) for t in mol["types"]]
    vec = np.zeros(bits)
    for _ in range(3):
        for i in range(len(ident)):
            vec[ident[i] % bits] += 1.0
        ident = [crc32(("%d|%s" % (ident[i], sorted(ident[j] for j in adj[i]))).encode())
                 for i in range(len(ident))]
    return vec


def graph_features(mol):
    # Two rounds of message passing with sum aggregation. The state of atom i holds its own
    # one-hot type x_i, the sum m_i of its neighbours' types, and the sum m2_i of their m.
    # The readout sums a fixed function of each atom state: x, m, m2 and outer(x, m).
    adj = neighbours(mol)
    X = np.zeros((len(mol["types"]), len(ATOMS)))
    for i, t in enumerate(mol["types"]):
        X[i, int(t)] = 1.0
    M = np.array([X[j].sum(axis=0) for j in adj])
    M2 = np.array([M[j].sum(axis=0) for j in adj])
    pairs = X.T @ M  # pairs[s, t] counts bonds from an atom of type s to one of type t
    return np.concatenate([X.sum(0), M.sum(0), M2.sum(0), pairs.ravel()])


def logistic_fit(F, y, steps=800, lr=0.4, lam=2e-3):
    F = np.column_stack([np.ones(len(F)), F])
    w = np.zeros(F.shape[1])
    for _ in range(steps):
        w -= lr * (F.T @ (sigmoid(F @ w) - y) / len(y) + lam * w)
    return w


def logistic_score(w, F):
    return np.column_stack([np.ones(len(F)), F]) @ w


def roc_auc(y, s):
    order = np.argsort(s, kind="stable")
    ranks = np.empty(len(s))
    ranks[order] = np.arange(1, len(s) + 1)
    pos, neg = int(np.sum(y == 1)), int(np.sum(y == 0))
    return (ranks[y == 1].sum() - pos * (pos + 1) / 2) / (pos * neg)


scaffolds = make_scaffolds()
# Activity depends partly on the core, not only on the motif: this is what a random split hides.
offset = rng.normal(0, 1.8, N_SCAFFOLDS)
data = build_dataset(2000, scaffolds, offset, base=-1.4)
labels = np.array([m["y"] for m in data])
groups = np.array([m["scaffold"] for m in data])
has_motif = np.array([m["motif"] > 0 for m in data])
print("synthetic set: %d molecules, %d scaffolds, active fraction %.3f"
      % (len(data), N_SCAFFOLDS, labels.mean()))
print("  mean atoms %.1f; share with the N-O motif %.3f; active %.3f with it, %.3f without"
      % (np.mean([len(m["types"]) for m in data]), has_motif.mean(),
         labels[has_motif].mean(), labels[~has_motif].mean()))

FP = np.array([fingerprint(m) for m in data])
GF = np.array([graph_features(m) for m in data])
print("  representation sizes: fingerprint %d bits, graph features %d numbers"
      % (FP.shape[1], GF.shape[1]))

# Two ways to hold molecules out: by row, and by scaffold (whole cores unseen in training).
perm = rng.permutation(len(data))
cut = int(0.75 * len(data))
test_cores = list(range(0, N_SCAFFOLDS, 4))
held = np.isin(groups, test_cores)
splits = (("random", perm[:cut], perm[cut:]),
          ("scaffold", np.where(~held)[0], np.where(held)[0]))
print()
print("split sizes: random %d train / %d test; scaffold %d / %d with %d held-out scaffolds"
      % (cut, len(data) - cut, int(np.sum(~held)), int(np.sum(held)), len(test_cores)))

fitted = {}
for name, tr, te in splits:
    row = []
    for F in (FP, GF):
        w = logistic_fit(F[tr], labels[tr])
        row.append((roc_auc(labels[te], logistic_score(w, F[te])),
                    roc_auc(labels[tr], logistic_score(w, F[tr])), w))
    fitted[name] = row
    print("  %-8s split: fingerprint train %.3f / test %.3f; graph train %.3f / test %.3f"
          % (name, row[0][1], row[0][0], row[1][1], row[1][0]))
print("  test ROC-AUC, random minus scaffold: fingerprint %+.3f; graph features %+.3f"
      % (fitted["random"][0][0] - fitted["scaffold"][0][0],
         fitted["random"][1][0] - fitted["scaffold"][1][0]))

# The graph model can be read: find the weight on counts of bonded nitrogen-oxygen pairs.
w_graph = fitted["scaffold"][1][2]
pair_block = w_graph[1 + 3 * len(ATOMS):]
motif_cells = (MOTIF[0] * len(ATOMS) + MOTIF[1], MOTIF[1] * len(ATOMS) + MOTIF[0])
print("  weight on bonded %s-%s counts: %+.3f and %+.3f; largest other pair weight %+.3f"
      % (ATOMS[MOTIF[0]], ATOMS[MOTIF[1]], pair_block[motif_cells[0]], pair_block[motif_cells[1]],
         max(pair_block[i] for i in range(len(ATOMS) ** 2) if i not in motif_cells)))

# Virtual screening: rank a large, mostly inactive library and measure early enrichment.
library = build_dataset(20000, scaffolds, offset, base=-11.0)
lib_y = np.array([m["y"] for m in library])
lib_GF = np.array([graph_features(m) for m in library])
scores = logistic_score(w_graph, lib_GF)
hit_rate = lib_y.mean()
k = int(0.01 * len(library))
top = np.argsort(-scores, kind="stable")[:k]
print()
print("virtual screening on %d molecules: hit rate %.4f (%d actives)"
      % (len(library), hit_rate, int(lib_y.sum())))
print("  top 1%%: %d molecules, %d actives, precision %.3f, enrichment factor %.1f"
      % (k, int(lib_y[top].sum()), lib_y[top].mean(), lib_y[top].mean() / hit_rate))
motif_counts = np.array([m["motif"] for m in library], dtype=float)
motif_top = np.argsort(-motif_counts, kind="stable")[:k]
print("  one-rule baseline (rank by motif count): %d actives, enrichment factor %.1f"
      % (int(lib_y[motif_top].sum()), lib_y[motif_top].mean() / hit_rate))
print("  to find %d actives you assay %d molecules by model rank, about %.0f at random"
      % (int(lib_y[top].sum()), k, lib_y[top].sum() / hit_rate))
