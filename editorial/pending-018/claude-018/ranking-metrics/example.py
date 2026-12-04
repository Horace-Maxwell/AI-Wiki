import math
import numpy as np


def kendall_tau(order_a, order_b):
    pos_b = {item: i for i, item in enumerate(order_b)}
    n = len(order_a)
    concordant = discordant = 0
    for i in range(n):
        for j in range(i + 1, n):
            if pos_b[order_a[i]] < pos_b[order_a[j]]:
                concordant += 1
            else:
                discordant += 1
    return (concordant - discordant) / (n * (n - 1) / 2), discordant


def spearman_rho(order_a, order_b):
    pos_b = {item: i for i, item in enumerate(order_b)}
    n = len(order_a)
    d2 = sum((i - pos_b[item]) ** 2 for i, item in enumerate(order_a))
    return 1 - 6 * d2 / (n * (n * n - 1))


def ap_correlation(order_a, order_true):
    pos_t = {item: i for i, item in enumerate(order_true)}
    n = len(order_a)
    total = 0.0
    for i in range(1, n):
        correct = sum(pos_t[order_a[j]] < pos_t[order_a[i]] for j in range(i))
        total += correct / i
    return 2 * total / (n - 1) - 1


def dcg(grades, k):
    return sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(grades[:k]))


def ndcg(grades, judged, k):
    return dcg(grades, k) / dcg(sorted(judged, reverse=True), k)


def sampled_rank_pmf(r, n, m):
    p = (r - 1) / (n - 1)
    return [math.comb(m, j) * p ** j * (1 - p) ** (m - j) for j in range(m + 1)]


def expected_sampled(ranks, n, m, metric, corrected=False):
    total = 0.0
    for r in ranks:
        for j, prob in enumerate(sampled_rank_pmf(r, n, m)):
            rank = 1 + j
            if corrected:
                rank = 1 + math.floor((n - 1) * (rank - 1) / m)
            total += prob * metric(rank)
    return total / len(ranks)


print("1) Two leaderboards of the same ten models")
offline = list("ABCDEFGHIJ")
online = list("CABDEFGHJI")
tau, flips = kendall_tau(offline, online)
print(f"  offline order: {' '.join(offline)}")
print(f"  online order:  {' '.join(online)}")
print(f"  discordant pairs {flips} of 45, Kendall tau {tau:.3f}, Spearman rho {spearman_rho(offline, online):.3f}")
print(f"  AP correlation (online judged against offline) {ap_correlation(online, offline):.3f}")
print(f"  winner offline {offline[0]}, winner online {online[0]}")

truth = [1, 2, 3, 4, 5, 6, 7, 8]
top_swapped = [4, 3, 1, 2, 5, 6, 7, 8]
bottom_swapped = [1, 2, 3, 4, 8, 7, 5, 6]
for name, order in (("errors at top   ", top_swapped), ("errors at bottom", bottom_swapped)):
    t, _ = kendall_tau(order, truth)
    print(f"  {name}: tau {t:.4f}  rho {spearman_rho(order, truth):.4f}  tau_ap {ap_correlation(order, truth):.4f}")

print("\n2) nDCG@k for two rankers on one query (exponential gain)")
judged = [3, 2, 2, 2, 2, 1, 1, 0, 0, 0, 0, 0]
ranker_a = [3, 0, 0, 0, 0, 0, 0, 0, 0, 0]
ranker_b = [2, 2, 2, 2, 1, 1, 0, 0, 0, 0]
for k in (1, 2, 3, 5, 10):
    a, b = ndcg(ranker_a, judged, k), ndcg(ranker_b, judged, k)
    print(f"  k={k:2d}: A {a:.3f}  B {b:.3f}  better: {'A' if a > b else 'B'}")

print("\n3) Sampled versus exact metrics (n=10000 items, one relevant item per user)")
n, m = 10000, 99
recommenders = {"steady": [40, 40, 40, 40, 40], "hit-or-miss": [1, 3, 6000, 7000, 8000]}
recall10 = lambda r: 1.0 if r <= 10 else 0.0
ndcg_one = lambda r: 1 / math.log2(r + 1)
for name, ranks in recommenders.items():
    exact_rec = sum(map(recall10, ranks)) / len(ranks)
    exact_ndcg = sum(map(ndcg_one, ranks)) / len(ranks)
    exact_auc = sum((n - r) / (n - 1) for r in ranks) / len(ranks)
    s_rec = expected_sampled(ranks, n, m, recall10)
    s_ndcg = expected_sampled(ranks, n, m, ndcg_one)
    s_auc = expected_sampled(ranks, n, m, lambda r: (m + 1 - r) / m)
    c_rec = expected_sampled(ranks, n, m, recall10, corrected=True)
    print(f"  {name:11s} exact: Recall@10 {exact_rec:.3f} nDCG {exact_ndcg:.3f} AUC {exact_auc:.3f}")
    print(f"  {'':11s} sampled (m={m}, expected): Recall@10 {s_rec:.3f} nDCG {s_ndcg:.3f} AUC {s_auc:.3f}  corrected Recall@10 {c_rec:.3f}")

print("\n4) Two recommenders with similar hit rate (synthetic catalogue)")
rng = np.random.default_rng(2018)
n_items, n_genres, n_users, history, beta = 200, 10, 2000, 20, 0.5
weights = 1.0 / np.arange(1, n_items + 1)
genre = np.arange(n_items) % n_genres
fav = rng.integers(0, n_genres, n_users)
global_p = weights / weights.sum()


def draw(u, size):
    in_genre = np.where(genre == fav[u], weights, 0.0)
    p = (1 - beta) * global_p + beta * in_genre / in_genre.sum()
    return rng.choice(n_items, size=size, p=p)


profiles = [draw(u, history) for u in range(n_users)]
held_out = np.array([draw(u, 1)[0] for u in range(n_users)])
counts = np.zeros(n_items)
for prof in profiles:
    counts[np.unique(prof)] += 1
phi = counts / n_users
popular = set(np.argsort(-counts, kind="stable")[: n_items // 5])
pop_list = np.argsort(-counts, kind="stable")[:10]
genre_lists = {}
for g in range(n_genres):
    idx = np.where(genre == g)[0]
    genre_lists[g] = idx[np.argsort(-counts[idx], kind="stable")[:10]]
gap_profile = np.mean([phi[np.unique(p)].mean() for p in profiles])
for name, lists in (("most-popular", [pop_list] * n_users),
                    ("genre-popular", [genre_lists[fav[u]] for u in range(n_users)])):
    hits = np.mean([held_out[u] in lists[u] for u in range(n_users)])
    coverage = len(set(np.concatenate(lists).tolist())) / n_items
    share_pop = np.mean([np.mean([i in popular for i in lst]) for lst in lists])
    gap_rec = np.mean([phi[lst].mean() for lst in lists])
    print(f"  {name:13s} hit rate@10 {hits:.3f}  catalogue coverage {coverage:.3f}  "
          f"popular share {share_pop:.3f}  GAP_r {gap_rec:.3f}  delta GAP {(gap_rec - gap_profile) / gap_profile:+.3f}")
print(f"  profile GAP_p {gap_profile:.3f}  (popular = top {n_items // 5} items by user count)")
