# AI search toy: retrieval stages, nDCG@10, citation checks and interleaving.
# Corpus, relevance labels, reranker and "generator" are all synthetic and scripted;
# no language model or network is used.
import math
import numpy as np

rng = np.random.default_rng(1906)

# A corpus where each concept has two surface words (synonyms), so word matching can miss.
N_TOPIC, C_PER, N_FILL, N_DOC, LEN = 300, 3, 300, 3000, 40
N_CON = N_TOPIC * C_PER
VOCAB = 2 * N_CON + N_FILL  # word w < 2*N_CON belongs to concept w // 2
doc_topic = rng.integers(0, N_TOPIC, N_DOC)
doc_style = rng.integers(0, 2, N_DOC)  # which synonym a document tends to use
docs, doc_concepts = [], []
for i in range(N_DOC):
    t = doc_topic[i]
    covered = [c for c in range(t * C_PER, t * C_PER + C_PER) if rng.random() < 0.6]
    words = list(rng.integers(2 * N_CON, VOCAB, LEN))
    for c in covered:
        for _ in range(rng.integers(1, 4)):
            form = doc_style[i] if rng.random() < 0.85 else 1 - doc_style[i]
            words[rng.integers(0, LEN)] = 2 * c + form
    for _ in range(3):  # stray mentions of other topics
        words[rng.integers(0, LEN)] = rng.integers(0, 2 * N_CON)
    docs.append(np.array(words))
    doc_concepts.append(set(covered))
tf = np.zeros((N_DOC, VOCAB))
for i, w in enumerate(docs):
    np.add.at(tf[i], w, 1)

N_Q = 60
q_topic = rng.integers(0, N_TOPIC, N_Q)
queries, q_concepts = [], []
for t in q_topic:
    cs = rng.choice(np.arange(t * C_PER, t * C_PER + C_PER), 2, replace=False)
    queries.append(np.array([2 * c + rng.integers(0, 2) for c in cs]))
    q_concepts.append(set(int(c) for c in cs))
# graded relevance 0..3 by construction: same topic plus concepts covered
grade = np.zeros((N_Q, N_DOC), int)
for q in range(N_Q):
    for i in range(N_DOC):
        if doc_topic[i] == q_topic[q]:
            grade[q, i] = 1 + len(q_concepts[q] & doc_concepts[i])


def bm25(qw, k1=1.2, b=0.75):
    dl = tf.sum(1)
    df = (tf > 0).sum(0)
    idf = np.log(1 + (N_DOC - df + 0.5) / (df + 0.5))
    s = np.zeros(N_DOC)
    for w in qw:
        s += idf[w] * tf[:, w] * (k1 + 1) / (tf[:, w] + k1 * (1 - b + b * dl / dl.mean()))
    return s


# "Embedding-like" retrieval: synonyms share a concept vector, so they land close together.
DIM = 32
con_vec = rng.normal(0, 1, (N_CON, DIM))
word_vec = np.vstack([con_vec[np.arange(2 * N_CON) // 2] + 0.3 * rng.normal(0, 1, (2 * N_CON, DIM)),
                      rng.normal(0, 1, (N_FILL, DIM))])
df_all = (tf > 0).sum(0)
idf_w = np.log(N_DOC / (1 + df_all))
doc_emb = (tf * idf_w) @ word_vec  # idf-weighted mean of word vectors
doc_emb /= np.linalg.norm(doc_emb, axis=1, keepdims=True)


def dense(qw):
    v = (word_vec[qw] * idf_w[qw, None]).sum(0)
    return doc_emb @ (v / np.linalg.norm(v))


def rrf(*score_lists, k=60):
    out = np.zeros(N_DOC)
    for s in score_lists:
        out[np.argsort(-s)] += 1.0 / (k + np.arange(1, N_DOC + 1))
    return out


def ndcg10(q, ranking):
    disc = 1 / np.log2(np.arange(2, 12))
    ideal = np.sort(grade[q])[::-1][:10]
    return float(np.sum(grade[q, ranking[:10]] * disc) / np.sum(ideal * disc))


rer_noise = rng.normal(0, 0.6, (N_Q, N_DOC))  # simulated cross-encoder: reads the pair, noisy
runs = {"BM25": [], "embedding": [], "hybrid (RRF)": [], "hybrid + rerank top 50": []}
depth = {10: [], 20: [], 50: [], 100: []}
for q in range(N_Q):
    sb, sd = bm25(queries[q]), dense(queries[q])
    hy = np.argsort(-rrf(sb, sd))
    runs["BM25"].append(np.argsort(-sb))
    runs["embedding"].append(np.argsort(-sd))
    runs["hybrid (RRF)"].append(hy)
    for k in depth:
        cand = hy[:k]
        depth[k].append(np.concatenate([cand[np.argsort(-(grade[q, cand] + rer_noise[q, cand]))], hy[k:]]))
    runs["hybrid + rerank top 50"].append(depth[50][-1])

print("1) mean nDCG@10 over %d queries (graded 0-3, %d documents)" % (N_Q, N_DOC))
for name, rk in runs.items():
    print("   %-24s %.3f" % (name, np.mean([ndcg10(q, r) for q, r in enumerate(rk)])))
print("   rerank depth vs quality and assumed reranker time (1.5 ms per candidate):")
for k, rk in depth.items():
    rec = np.mean([np.sum(grade[q, runs["hybrid (RRF)"][q][:k]] >= 2) / max(1, np.sum(grade[q] >= 2))
                   for q in range(N_Q)])
    print("     k=%3d  nDCG@10 %.3f  share of grade>=2 docs in candidates %.3f  ~%3.0f ms"
          % (k, np.mean([ndcg10(q, r) for q, r in enumerate(rk)]), rec, 1.5 * k))


# 2) A scripted "generator" writes one statement per query concept, sometimes an extra related
# claim, and one two-fact statement,
# citing the top 3 passages; we score citations as in Liu et al. (2023).
def answer_and_score(q, ranking, r):
    top = list(ranking[:3])
    facts = sorted(q_concepts[q])
    stmts = []  # each statement: (facts it asserts, cited passages)
    for f in facts:
        holders = [p for p in top if f in doc_concepts[p]]
        if holders:
            cite = holders[0] if r.random() < 0.85 else [p for p in top if p != holders[0]][0]
            stmts.append(({f}, [cite]))
        else:  # nothing retrieved supports it, but the generator writes it anyway
            stmts.append(({f}, [top[0]]))
    extra = (set(range(q_topic[q] * C_PER, q_topic[q] * C_PER + C_PER)) - q_concepts[q]).pop()
    if r.random() < 0.3:  # an extra related claim the query did not ask about
        stmts.append(({extra}, [top[0]]))
    a = [p for p in top if facts[0] in doc_concepts[p]]
    b_ = [p for p in top if facts[1] in doc_concepts[p]]
    pair = [a[0] if a else top[1], b_[0] if b_ else top[2]]
    stmts.append((set(facts), list(dict.fromkeys(pair))))  # drop a duplicate citation
    supported, good_cites, n_cites = 0, 0, 0
    for need, cites in stmts:
        union = set().union(*[doc_concepts[p] & need for p in cites])
        full = [need <= doc_concepts[p] for p in cites]
        part = [bool(need & doc_concepts[p]) and not need <= doc_concepts[p] for p in cites]
        ok = need <= union
        supported += ok
        n_cites += len(cites)
        good_cites += sum(full) + (sum(part) if ok and not any(full) else 0)
    return supported, len(stmts), good_cites, n_cites


print()
print("2) citation recall and precision of a scripted answer built from the top 3 passages")
for name in ("BM25", "hybrid + rerank top 50"):
    r = np.random.default_rng(7)
    tot = np.array([answer_and_score(q, runs[name][q], r) for q in range(N_Q)]).sum(0)
    rec, prec = tot[0] / tot[1], tot[2] / tot[3]
    print("   %-24s citation recall %.3f  precision %.3f  F1 %.3f" % (name, rec, prec, 2 * rec * prec / (rec + prec)))


# 3) Online comparison of A = reranked vs B = BM25 with a cascade click model.
def attract(g):
    return np.array([0.05, 0.2, 0.45, 0.7])[g]


def click_probs(gr):
    a = attract(gr)
    return a * np.concatenate([[1.0], np.cumprod(1 - a)[:-1]])


def team_draft(A, B, r, n=10):
    out, team, used = [], [], set()
    ia = ib = 0
    while len(out) < n:
        order = ("A", "B") if r.random() < 0.5 else ("B", "A")
        for who in order:
            src = A if who == "A" else B
            idx = ia if who == "A" else ib
            while src[idx] in used:
                idx += 1
            out.append(src[idx])
            team.append(who)
            used.add(src[idx])
            if who == "A":
                ia = idx + 1
            else:
                ib = idx + 1
            if len(out) == n:
                break
    return out, team


r = np.random.default_rng(11)
pA1 = np.mean([click_probs(grade[q, runs["hybrid + rerank top 50"][q][:10]])[0] for q in range(N_Q)])
pB1 = np.mean([click_probs(grade[q, runs["BM25"][q][:10]])[0] for q in range(N_Q)])
win = np.zeros(3)  # A wins, B wins, no click
for q in range(N_Q):
    for _ in range(200):
        lst, team = team_draft(runs["hybrid + rerank top 50"][q], runs["BM25"][q], r)
        p = click_probs(grade[q, lst])
        pa = sum(pi for pi, t in zip(p, team) if t == "A")
        pb = sum(pi for pi, t in zip(p, team) if t == "B")
        win += [pa, pb, 1 - pa - pb]
win /= win.sum()
delta = pA1 - pB1
n_ab = 16 * pA1 * (1 - pA1) / delta ** 2  # per arm, Kohavi et al. (2009) rule of thumb
mu = win[0] - win[1]
var = win[0] + win[1] - mu ** 2
n_il = 8 * var / mu ** 2  # paired one-sample analogue of the same rule
print()
print("3) A/B test on Clicks@1 vs team-draft interleaving (single-click cascade users)")
print("   Clicks@1: A %.3f, B %.3f -> about %.0f users per arm, %.0f in total" % (pA1, pB1, n_ab, 2 * n_ab))
print("   interleaving: A wins %.3f, B wins %.3f, no click %.3f -> about %.0f queries" % (win[0], win[1], win[2], n_il))
print("   ratio A/B total / interleaving: %.1f" % (2 * n_ab / n_il))
# check both sizes give roughly 80% power by simulation
reps = 2000
x_a = r.binomial(int(n_ab), pA1, reps)
x_b = r.binomial(int(n_ab), pB1, reps)
pool = (x_a + x_b) / (2 * int(n_ab))
z_ab = (x_a - x_b) / int(n_ab) / np.sqrt(pool * (1 - pool) * 2 / int(n_ab))
m = r.multinomial(int(n_il), win, reps)
s_mean = (m[:, 0] - m[:, 1]) / int(n_il)
s_var = (m[:, 0] + m[:, 1]) / int(n_il) - s_mean ** 2
z_il = s_mean / np.sqrt(s_var / int(n_il))
print("   simulated power at those sizes: A/B %.2f, interleaving %.2f" % (np.mean(np.abs(z_ab) > 1.96), np.mean(np.abs(z_il) > 1.96)))
