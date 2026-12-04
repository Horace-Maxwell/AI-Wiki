# Synthetic mobile-inference calculator. Parts 2-4 use invented constants for
# teaching; none of them is a measurement of a real phone, chip or runtime.
import numpy as np

# 1. Multiply-adds and parameters: standard vs depthwise-separable convolution.
def conv_cost(dk, m, n, df):
    return dk * dk * m * n * df * df, dk * dk * m * n


def sep_cost(dk, m, n, df):
    return dk * dk * m * df * df + m * n * df * df, dk * dk * m + m * n


dk, m, n, df = 3, 512, 512, 14
rows = [("standard conv", conv_cost(dk, m, n, df)),
        ("depthwise separable", sep_cost(dk, m, n, df)),
        ("+ width 0.75", sep_cost(dk, int(0.75 * m), int(0.75 * n), df)),
        ("+ resolution 10/14", sep_cost(dk, int(0.75 * m), int(0.75 * n), 10))]
print("1) one 3x3 layer, 512->512 channels, 14x14 map")
for name, (madds, par) in rows:
    print(f"{name:<20} {madds / 1e6:7.1f} M mult-adds  {par / 1e6:5.2f} M params")
print(f"separable / standard = {rows[1][1][0] / rows[0][1][0]:.4f};"
      f" formula 1/N + 1/Dk^2 = {1 / n + 1 / dk**2:.4f}")

# 2. Delegate partitions: unsupported ops fall back to the CPU, and every
#    switch between accelerator and CPU costs a tensor copy.
OPS = 60
CPU_MS, ACC_MS, COPY_MS = 0.50, 0.08, 0.40   # invented per-op and per-switch costs


def delegated_latency(unsupported):
    on_acc = np.ones(OPS, dtype=bool)
    on_acc[list(unsupported)] = False
    t = np.where(on_acc, ACC_MS, CPU_MS).sum()
    switches = int(np.sum(on_acc[1:] != on_acc[:-1])) + int(on_acc[0]) + int(on_acc[-1])
    parts = int(np.sum(on_acc[1:] & ~on_acc[:-1])) + int(on_acc[0])
    return t + switches * COPY_MS, parts, switches


print(f"\n2) {OPS}-op graph: CPU {CPU_MS} ms/op, accelerator {ACC_MS} ms/op, copy {COPY_MS} ms per switch")
print(f"CPU only: {OPS * CPU_MS:.1f} ms")
cases = [("all ops supported", []),
         ("1 unsupported op in the middle", [30]),
         ("3 unsupported ops, clustered", [57, 58, 59]),
         ("3 unsupported ops, scattered", [15, 30, 45]),
         ("10 unsupported ops, scattered", list(range(3, 60, 6)))]
for name, bad in cases:
    t, parts, sw = delegated_latency(bad)
    print(f"{name:<32} {t:5.1f} ms  ({parts} delegate partition(s), {sw} switches)")

# 3. Sustained inference with thermal throttling (lumped thermal model).
T_AMB, T_LIMIT, T_RESUME = 25.0, 45.0, 42.0    # invented temperatures (C)
R_TH, C_TH = 6.0, 6.0                           # invented K/W and J/K
P_IDLE, P_DYN = 0.3, 4.5                        # invented watts; dynamic part ~ f^3
BASE_MS = 20.0                                  # invented latency at full clock
LEVELS = [1.0, 0.8, 0.6, 0.45]                  # allowed clock fractions


def run(seconds, max_fps=None, dt=0.05):
    temp, level, t = T_AMB, 0, 0.0
    log = []
    while t < seconds:
        f = LEVELS[level]
        lat = BASE_MS / f / 1000
        busy = 1.0 if max_fps is None else min(1.0, lat * max_fps)
        power = P_IDLE + P_DYN * f**3 * busy
        temp += dt * (power - (temp - T_AMB) / R_TH) / C_TH
        if temp > T_LIMIT and level < len(LEVELS) - 1:
            level += 1
        elif temp < T_RESUME and level > 0:
            level -= 1
        fps = busy / lat
        log.append((t, temp, f, lat, fps, power))
        t += dt
    return np.array(log)


print("\n3) sustained run, 600 s")
for label, cap in (("as fast as possible", None), ("capped at 15 fps", 15)):
    log = run(600, cap)
    first, last = log[log[:, 0] < 10], log[log[:, 0] >= 540]
    e_first = first[:, 5].mean() / first[:, 4].mean()
    e_last = last[:, 5].mean() / last[:, 4].mean()
    t_thr = log[log[:, 2] < 1.0, 0]
    print(f"{label}: first throttle at {t_thr[0]:.0f} s" if len(t_thr) else f"{label}: never throttles", end="; ")
    print(f"first 10 s {first[:, 4].mean():5.1f} fps at {1000 * first[:, 3].mean():4.1f} ms,"
          f" last 60 s {last[:, 4].mean():5.1f} fps at {1000 * last[:, 3].mean():4.1f} ms,"
          f" max temp {log[:, 1].max():.1f} C,"
          f" energy/inference {1000 * e_first:5.1f} -> {1000 * e_last:5.1f} mJ")
    battery_j = 15.0 * 3600                     # invented 15 Wh battery
    print(f"   one hour at the last-60-s rate: {last[:, 4].mean() * 3600:,.0f} inferences,"
          f" {100 * last[:, 5].mean() * 3600 / battery_j:.1f}% of a 15 Wh battery")

# 4. On-device LLM: weight memory and a memory-bandwidth bound on decode speed.
BW = 50e9    # invented sustained DRAM bandwidth, bytes/s
print(f"\n4) weight memory and decode bound at {BW / 1e9:.0f} GB/s (weights read once per token)")
for p in (1e9, 3e9, 7e9):
    out = []
    for name, bits in (("fp16", 16), ("int8", 8), ("int4+scale/32", 4 + 16 / 32)):
        gb = p * bits / 8 / 1e9
        out.append(f"{name} {gb:5.2f} GB <= {BW / (gb * 1e9):5.1f} tok/s")
    print(f"{p / 1e9:.0f}B params: " + "; ".join(out))
