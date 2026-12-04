# Activation patching on a tiny hand-built two-layer model (original toy, not a real LLM).
# Residual stream: 8 numbers; dims 0-3 hold the subject, dims 4-7 one direction per city.
# The model "recalls" city k for subject k. Vocabulary: 4 cities + 4 filler tokens.
import numpy as np

rng = np.random.default_rng(17)
SUBJ, CITY = slice(0, 4), slice(4, 8)


def embed(s):
    r = np.zeros(8)
    r[s] = 1.0
    return r


def centred_city(r):
    out = np.zeros(8)
    out[CITY] = r[CITY] - r[CITY].mean()
    return out


def run(r0, patch=None, path=None):
    # patch: component -> output vector used everywhere downstream
    # path: (component, reader) -> output vector seen only by that reader
    patch, path = patch or {}, path or {}
    out = {}
    hidden = np.maximum(r0[SUBJ], 0)                     # M1: fact-recall MLP
    out["M1"] = np.concatenate([np.zeros(4), 2.0 * hidden])
    out["M2"] = np.zeros(8)                              # M2: "a city comes next"
    out["M2"][CITY] = 1.5 * min(1.0, max(0.0, r0[SUBJ].sum()))
    out.update({k: v for k, v in patch.items() if k in ("M1", "M2")})

    def seen(comp, reader):
        return path.get((comp, reader), out[comp])

    out["H"] = 1.5 * centred_city(r0 + seen("M1", "H") + seen("M2", "H"))     # mover
    out["N"] = -0.5 * centred_city(r0 + seen("M1", "N") + seen("M2", "N"))    # negative head
    out.update({k: v for k, v in patch.items() if k in ("H", "N")})
    final = r0 + sum(seen(c, "logits") for c in ("M1", "M2", "H", "N"))
    logits = np.concatenate([final[CITY], np.zeros(4)])
    return logits, out


def metrics(logits):
    p = np.exp(logits - logits.max())
    p /= p.sum()
    return logits[0] - logits[1], p[0]


def report(label, ld, pr, base_c, base_x):
    nld = round((ld - base_x[0]) / (base_c[0] - base_x[0]), 3) + 0.0
    npr = (pr - base_x[1]) / (base_c[1] - base_x[1])
    print(f"  {label:<26} logit-diff effect {nld:6.3f} | probability effect {npr:6.3f}")


clean_r0 = embed(0)
lc, clean = run(clean_r0)
base_c = metrics(lc)
print(f"clean run (subject 0): logit diff city0-city1 {base_c[0]:.3f}, P(city0) {base_c[1]:.3f}")

print("\nPart 1: corruption by symmetric replacement (subject 0 -> subject 1)")
corr_r0 = embed(1)
base_x = metrics(run(corr_r0)[0])
print(f"corrupted run: logit diff {base_x[0]:.3f}, P(city0) {base_x[1]:.3f}")
print("denoising: copy one clean activation into the corrupted run")
for comp in ("M1", "M2", "H", "N"):
    report(f"patch {comp} output", *metrics(run(corr_r0, patch={comp: clean[comp]})[0]), base_c, base_x)
print("path patching: clean M1 output reaches only one reader")
for reader in ("logits", "H", "N"):
    report(f"M1 -> {reader}", *metrics(run(corr_r0, path={("M1", reader): clean["M1"]})[0]),
           base_c, base_x)

print("\nPart 2: corruption by Gaussian noise on the embedding (500 draws)")
nu = 3 * np.std([embed(s) for s in range(4)])
noise = rng.normal(scale=nu, size=(500, 8))
print(f"noise scale nu = 3 x embedding std = {nu:.3f}")
gn = np.array([metrics(run(clean_r0 + z)[0]) for z in noise])
base_g = gn.mean(0)
print(f"corrupted run (mean): logit diff {base_g[0]:.3f}, P(city0) {base_g[1]:.3f}")
for comp in ("M1", "M2", "H", "N"):
    vals = np.array([metrics(run(clean_r0 + z, patch={comp: clean[comp]})[0]) for z in noise])
    report(f"patch {comp} output", *vals.mean(0), base_c, base_g)

print("\nPart 3: denoising vs noising on two-input gates (A, B -> C -> output)")
print("  clean inputs give A = B = C = 1, corrupted inputs give A = B = C = 0")
for gate, f in (("AND", lambda a, b: a * b), ("OR", lambda a, b: max(a, b))):
    for comp in ("A", "B", "C"):
        a, b = int(comp == "A"), int(comp == "B")            # corrupted run, one node clean
        den = 1 if comp == "C" else f(a, b)
        a, b = int(comp != "A"), int(comp != "B")            # clean run, one node corrupted
        noi = 0 if comp == "C" else f(a, b)
        print(f"  {gate:<3} patch {comp}: denoised output {den} | noised output {noi}")
