# Back-of-envelope cost models for training and serving.
# Model sizes and token counts come from the cited papers.
# Every price, and the "example accelerator", is an invented round number, not a market quote.
import numpy as np

print("1. Training compute, C = 6 N D")
runs = [("GPT-3", 175e9, 300e9), ("Gopher", 280e9, 300e9),
        ("Chinchilla", 70e9, 1.4e12), ("PaLM 540B", 540e9, 780e9)]
for name, n, d in runs:
    print("  %-10s N = %5.0fB  D = %6.0fB tokens  6ND = %.2e FLOPs" % (name, n / 1e9, d / 1e9, 6 * n * d))
print("  Hoffmann Table 3 rows (N, D, listed FLOPs) against 6ND:")
for n, d, listed in [(1e9, 20.2e9, 1.21e20), (10e9, 205.1e9, 1.23e22), (67e9, 1.5e12, 5.76e23)]:
    print("    N = %4.0fB  D/N = %4.1f  listed %.2e  6ND %.2e" % (n / 1e9, d / n, listed, 6 * n * d))

print()
print("2. Model FLOPs utilization (MFU), PaLM 540B on 6144 TPU v4 chips")
peak = 275e12  # peak matmul FLOP/s per TPU v4 chip, as stated in the PaLM paper
tokens_per_s = 238.3e3
mfu = tokens_per_s * 6 * 540e9 / (peak * 6144)
print("  MFU without attention = %.3f" % mfu)
c_palm = 6 * 540e9 * 780e9
ideal = c_palm / (peak * mfu * 3600)
reported = 6144 * 1200 + 3072 * 336  # chip-hours, including downtime and repeated steps
print("  chip-hours at that MFU: %.2e; chip-hours reported: %.2e; implied end-to-end utilization %.3f"
      % (ideal, reported, c_palm / (peak * reported * 3600)))

print()
print("3. A 7B model on 140B tokens, on an example accelerator")
PEAK_X, PRICE_X = 400e12, 2.50  # invented: 400 TFLOP/s peak, $2.50 per accelerator-hour
c = 6 * 7e9 * 140e9
print("  compute %.2e FLOPs; invented rental price $%.2f per accelerator-hour" % (c, PRICE_X))
for u in [0.2, 0.35, 0.5]:
    hours = c / (PEAK_X * u * 3600)
    print("  MFU %.2f: %8.0f accelerator-hours, %5.1f days on 256 accelerators, $%9.0f"
          % (u, hours, hours / 256 / 24, hours * PRICE_X))

print()
print("4. Compute-optimal split from the Chinchilla parametric fit (Hoffmann eq. 4 and D.2)")
E, A, B, al, be = 1.69, 406.4, 410.7, 0.34, 0.28
G = (al * A / (be * B)) ** (1 / (al + be))
a, b = be / (al + be), al / (al + be)


def loss(n, d):
    return E + A / n ** al + B / d ** be


print("  exponents a = %.3f, b = %.3f" % (a, b))
for c in [1e21, 1e23, 5.76e23]:
    n = G * (c / 6) ** a
    d = (c / 6) / n
    print("  C = %.2e: N_opt = %6.2fB, D_opt = %7.1fB, D/N = %5.1f, fitted loss %.3f"
          % (c, n / 1e9, d / 1e9, d / n, loss(n, d)))
c = 5.76e23
n = G * (c / 6) ** a
for k in [0.25, 4.0]:
    print("  same C with N x %-4s: N = %6.1fB, fitted loss %.3f" % (k, k * n / 1e9, loss(k * n, c / 6 / (k * n))))
spread = []
for x in np.linspace(0.335, 0.345, 21):  # every alpha that rounds to 0.34
    for y in np.linspace(0.275, 0.285, 21):  # every beta that rounds to 0.28
        g = (x * A / (y * B)) ** (1 / (x + y))
        spread.append((y / (x + y), g * (c / 6) ** (y / (x + y)) / 1e9))
ex, sz = [s[0] for s in spread], [s[1] for s in spread]
print("  alpha, beta anywhere in their rounding intervals: a = %.3f to %.3f, N_opt = %.0fB to %.0fB at C = %.2e"
      % (min(ex), max(ex), min(sz), max(sz), c))

print()
print("5. Serving a 13B model, memory-bound decoding on the example accelerator")
MEM, BW = 80e9, 2.0e12  # invented: 80 GB memory, 2.0 TB/s bandwidth
n_params, w_bytes = 13e9, 13e9 * 2  # FP16 weights
kv_token = 2 * 5120 * 40 * 2  # bytes per token: key and value, hidden 5120, 40 layers, FP16 (OPT-13B)
print("  KV cache %.0f KB per token; weights %.0f GB" % (kv_token / 1e3, w_bytes / 1e9))
for ctx in [1024, 2048]:
    print("  context %d tokens: %.2f GB per sequence, at most %d sequences fit"
          % (ctx, ctx * kv_token / 1e9, int((MEM - w_bytes) // (ctx * kv_token))))


def tokens_per_second(batch, ctx):
    t_mem = (w_bytes + batch * ctx * kv_token) / BW
    t_compute = 2 * n_params * batch / PEAK_X
    return batch / max(t_mem, t_compute)


print("  batch  tokens/s   $ per 1M tokens at 100%% / 40%% busy (context 1024, $%.2f/hour)" % PRICE_X)
for batch in [1, 8, 32, 64]:
    tps = tokens_per_second(batch, 1024)
    cost = PRICE_X / (tps * 3600) * 1e6
    print("  %5d  %8.0f   %6.2f / %6.2f" % (batch, tps, cost, cost / 0.4))

print()
print("6. Buy or rent one 8-accelerator server (all prices invented)")
capex, years, rate = 250_000, 4, 0.08
own_month = capex / (12 * years) + capex * rate / 12 + 0.05 * capex / 12 + 3_000
rent_hour = 8 * PRICE_X
print("  owned: $%.0f per month whether busy or idle; rented: $%.2f per server-hour" % (own_month, rent_hour))
breakeven = own_month / (rent_hour * 730)
print("  break-even: renting is cheaper below %.1f%% of hours used" % (100 * breakeven))
for used in [0.3, 0.6, 0.9]:
    print("  %3.0f%% used: owned costs $%5.2f per used server-hour vs $%.2f rented"
          % (100 * used, own_month / (730 * used), rent_hour))
months = np.arange(1, 49)
gap = np.cumsum(np.full(48, rent_hour * 730 * 0.9)) - own_month * months
print("  at 90%% use, owning is ahead by $%.0f after 48 months" % gap[-1])
