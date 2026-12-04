import math
import random

import numpy as np

# Teaching implementation of masked secure aggregation. NOT secure for real use:
# tiny Diffie-Hellman group, non-cryptographic PRG, no encryption or signatures.
P = 2**31 - 1          # field for masked vectors
Q = 2**61 - 1          # field for Shamir shares
G, DH = 7, 2**61 - 1   # toy Diffie-Hellman group
SCALE = 2**16
N, K, T = 8, 6, 5      # clients, vector length, threshold (T > N/2)
rnd = random.Random(0)


def prg(seed):
    return np.random.default_rng(seed).integers(0, P, K, dtype=np.int64)


def encode(x):
    return np.round(x * SCALE).astype(np.int64) % P


def decode(v):
    v = np.where(v > P // 2, v - P, v)
    return v / SCALE


def share(secret, n, t):
    coef = [secret] + [rnd.randrange(Q) for _ in range(t - 1)]
    return {i: sum(c * pow(i, j, Q) for j, c in enumerate(coef)) % Q for i in range(1, n + 1)}


def reconstruct(shares):
    total = 0
    for i, yi in shares.items():
        num, den = 1, 1
        for j in shares:
            if j != i:
                num = num * (-j) % Q
                den = den * (i - j) % Q
        total = (total + yi * num * pow(den, Q - 2, Q)) % Q
    return total


def pair_mask(u, v, seed):
    m = prg(seed)
    return m if u < v else (P - m) % P


data_rng = np.random.default_rng(1)
x = {u: data_rng.uniform(-1, 1, K) for u in range(1, N + 1)}

# Round 0: each client publishes two public keys.
sk_s = {u: rnd.randrange(2, DH - 1) for u in x}
pk_s = {u: pow(G, sk_s[u], DH) for u in x}
b_seed = {u: rnd.randrange(Q) for u in x}


def agree(u, v):
    return pow(pk_s[v], sk_s[u], DH)


# Round 1: each client secret-shares its key and its self-mask seed.
sk_shares = {u: share(sk_s[u], N, T) for u in x}
b_shares = {u: share(b_seed[u], N, T) for u in x}


def masked_input(u, alive):
    y = (encode(x[u]) + prg(b_seed[u])) % P
    for v in alive:
        if v != u:
            y = (y + pair_mask(u, v, agree(u, v))) % P
    return y


print("Clients %d, vector length %d, threshold %d, field size %d" % (N, K, T, P))
print()
print("1) Everyone stays")
alive = list(x)
ys = {u: masked_input(u, alive) for u in alive}
total = sum(ys.values()) % P
for u in alive:
    total = (total - prg(reconstruct({v: b_shares[u][v] for v in alive[:T]}))) % P
plain = sum(encode(x[u]) for u in alive) % P
print("   client 1 true update  ", np.round(x[1], 3))
print("   client 1 masked update", ys[1])
print("   recovered sum ", np.round(decode(total), 4))
print("   plaintext sum ", np.round(sum(x.values()), 4))
print("   exact match with the sum of encoded inputs:", bool(np.all(total == plain)))
print("   largest rounding error vs real sum: %.1e (bound N/(2*SCALE) = %.1e)"
      % (np.max(np.abs(decode(total) - sum(x.values()))), N / (2 * SCALE)))

print()
print("2) What one masked value looks like (client 1, first coordinate, 4000 fresh mask draws)")
for label, value, base in [("input -1.0", -1.0, 10_000), ("input +1.0", 1.0, 20_000)]:
    vals = []
    for trial in range(4000):
        r = np.random.default_rng(base + trial)
        masks = r.integers(0, P, N)
        vals.append((int(encode(np.array([value]))[0]) + int(masks.sum())) % P)
    counts = np.bincount(np.array(vals) * 10 // P, minlength=10)
    chi2 = np.sum((counts - 400) ** 2 / 400)
    print("   %s: counts in 10 equal bins %s, chi-square %.1f (5%% critical value 16.9)"
          % (label, counts.tolist(), chi2))

print()
print("3) Client 4 drops after sharing keys but before sending its masked update")
u1 = list(x)
u2 = [u for u in u1 if u != 4]
ys = {u: masked_input(u, u1) for u in u2}
naive = sum(ys.values()) % P
for u in u2:
    naive = (naive - prg(reconstruct({v: b_shares[u][v] for v in u2[:T]}))) % P
print("   without repair, decoded sum is garbage:", np.round(decode(naive), 1))
sk4 = reconstruct({v: sk_shares[4][v] for v in u2[:T]})
print("   client 4 key rebuilt from %d shares: %s" % (T, sk4 == sk_s[4]))
fixed = naive
for v in u2:
    seed = pow(pk_s[v], sk4, DH)
    fixed = (fixed - pair_mask(v, 4, seed)) % P
plain = sum(encode(x[u]) for u in u2) % P
print("   repaired sum  ", np.round(decode(fixed), 4))
print("   plaintext sum ", np.round(sum(x[u] for u in u2), 4))
print("   exact match:", bool(np.all(fixed == plain)))
wrong = reconstruct({v: sk_shares[4][v] for v in u2[:T - 1]})
print("   with only %d shares the rebuilt key is wrong: %s" % (T - 1, wrong != sk_s[4]))

print()
print("4) Cost as the number of clients n grows (k = 100000 values, 10% drop out)")
print("%7s %14s %16s %18s %14s" % ("n", "seeds/client", "shares relayed", "server PRG vectors", "PRG values"))
for n in [10, 100, 1000, 10000]:
    d = n // 10
    relayed = 2 * n * (n - 1)
    vectors = (n - d) + d * (n - d)
    print("%7d %14d %16d %18d %14.2e" % (n, n - 1, relayed, vectors, vectors * 1e5))

print()
print("5) Upload expansion from the cost formula in Bonawitz et al. (2016), 16-bit inputs")
for n, k in [(2**10, 2**20), (2**14, 2**24), (100, 10**3), (100, 10**6)]:
    ru = 2**16
    bits = math.ceil(math.log2(n * (ru - 1) + 1))
    ratio = (256 * (7 * n - 4) + k * bits + n) / (k * math.ceil(math.log2(ru)))
    print("   n=%6d, k=%9d: %.2fx" % (n, k, ratio))
