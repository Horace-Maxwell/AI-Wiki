# Synthetic edge-AI planner. Every hardware constant below is invented for
# teaching; nothing here is a measurement of a real device or network.
import numpy as np

KB = 1024
SRAM_BUDGET = 128 * KB          # invented microcontroller SRAM for activations
FLASH_BUDGET = 1024 * KB        # invented flash for int8 weights

# A small MobileNetV2-like CNN on a 160x160 RGB image, int8 (1 byte per value).
# (name, kind, kernel, stride, c_in, c_out)
LAYERS = [
    ("conv0", "conv", 3, 2, 3, 8),
    ("dw1", "dw", 3, 1, 8, 8),
    ("pw2", "pw", 1, 1, 8, 16),
    ("dw3", "dw", 3, 2, 16, 16),
    ("pw4", "pw", 1, 1, 16, 48),
    ("dw5", "dw", 3, 1, 48, 48),
    ("pw6", "pw", 1, 1, 48, 24),
    ("dw7", "dw", 3, 2, 24, 24),
    ("pw8", "pw", 1, 1, 24, 64),
    ("dw9", "dw", 3, 2, 64, 64),
    ("pw10", "pw", 1, 1, 64, 256),
    ("pool", "pool", 10, 10, 256, 256),
    ("fc", "fc", 1, 1, 256, 10),
]
H0 = 160


def shapes():
    h, out = H0, []
    for name, kind, k, s, cin, cout in LAYERS:
        h_out = 1 if kind in ("pool", "fc") else h // s
        out.append((h, h_out))
        h = h_out
    return out


def macs_per_out_pixel(kind, k, cin, cout):
    if kind == "conv":
        return k * k * cin * cout
    if kind == "dw":
        return k * k * cout
    if kind in ("pw", "fc"):
        return cin * cout
    return k * k * cout  # pooling: count adds as MACs


def params(kind, k, cin, cout):
    if kind == "conv":
        return k * k * cin * cout + cout
    if kind == "dw":
        return k * k * cout + cout
    if kind in ("pw", "fc"):
        return cin * cout + cout
    return 0


SH = shapes()
in_bytes = [hi * hi * L[4] for L, (hi, ho) in zip(LAYERS, SH)]
out_bytes = [ho * ho * L[5] for L, (hi, ho) in zip(LAYERS, SH)]
macs = [ho * ho * macs_per_out_pixel(L[1], L[2], L[4], L[5]) for L, (hi, ho) in zip(LAYERS, SH)]

print("check: MobileNetV2 first layer at 224x224, int8:",
      f"{(3 * 224 * 224 + 32 * 112 * 112) / KB:.1f} kB")

# 1. Layer-by-layer schedule: each layer holds its whole input and output.
print("\n1) layer-by-layer peak activation memory (int8)")
peak_naive = []
peak_inplace = []
for i, (L, (hi, ho)) in enumerate(zip(LAYERS, SH)):
    naive = in_bytes[i] + out_bytes[i]
    if L[1] == "dw" and L[3] == 1:
        inplace = in_bytes[i] + ho * ho      # overwrite channel by channel, one spare channel
    else:
        inplace = naive
    peak_naive.append(naive)
    peak_inplace.append(inplace)
    print(f"{L[0]:>5} {hi:>3}->{ho:<3} c{L[4]:>3}->{L[5]:<3}  in {in_bytes[i] / KB:6.1f} kB"
          f"  out {out_bytes[i] / KB:6.1f} kB  sum {naive / KB:6.1f} kB  in-place {inplace / KB:6.1f} kB")
total_params = sum(params(L[1], L[2], L[4], L[5]) for L in LAYERS)
print(f"peak, layer-by-layer: {max(peak_naive) / KB:.1f} kB at {LAYERS[int(np.argmax(peak_naive))][0]}"
      f" (budget {SRAM_BUDGET / KB:.0f} kB)")
print(f"peak with in-place depthwise: {max(peak_inplace) / KB:.1f} kB at {LAYERS[int(np.argmax(peak_inplace))][0]}")
print(f"weights: {total_params} int8 parameters = {total_params / KB:.1f} kB of {FLASH_BUDGET / KB:.0f} kB flash")
print(f"total MACs: {sum(macs) / 1e6:.2f} M")


# 2. Patch-based schedule for the first STAGE layers (MCUNetV2 idea).
def patch_stage(n_patch, stage):
    """Run layers [0, stage) patch by patch; return peak bytes and stage MACs."""
    h_end = SH[stage - 1][1]
    edges = np.linspace(0, h_end, n_patch + 1).astype(int)
    stage_out = h_end * h_end * LAYERS[stage - 1][5]   # full output buffer of the stage
    peak, total = 0, 0
    for r in range(n_patch):
        for c in range(n_patch):
            rows, cols = (edges[r], edges[r + 1]), (edges[c], edges[c + 1])
            need = []
            for i in range(stage - 1, -1, -1):   # walk backwards to find input regions
                _, kind, k, s, cin, cout = LAYERS[i]
                hi = SH[i][0]
                pad = (k - 1) // 2
                ins = []
                for a, b in (rows, cols):
                    ins.append((max(0, a * s - pad), min(hi, (b - 1) * s - pad + k)))
                need.append((i, rows, cols, ins[0], ins[1]))
                rows, cols = ins
            for i, ro, co, ri, ci in need:
                _, kind, k, s, cin, cout = LAYERS[i]
                o = (ro[1] - ro[0]) * (co[1] - co[0])
                n_in = (ri[1] - ri[0]) * (ci[1] - ci[0])
                total += o * macs_per_out_pixel(kind, k, cin, cout)
                live = n_in * cin + o * cout
                if i == stage - 1:
                    live = n_in * cin          # output goes straight into the stage buffer
                peak = max(peak, live + stage_out)
    return peak, total, stage_out


STAGE = 4   # conv0, dw1, pw2, dw3: the high-resolution part
rest_peak = max(peak_naive[STAGE:])
rest_inplace = max(peak_inplace[STAGE:])
base_macs = sum(macs[:STAGE])
print(f"\n2) patch-based inference for the first {STAGE} layers (output {SH[STAGE - 1][1]}x{SH[STAGE - 1][1]}x{LAYERS[STAGE - 1][5]})")
print(f"peak of the remaining layers: {rest_peak / KB:.1f} kB layer-by-layer, {rest_inplace / KB:.1f} kB with in-place depthwise")
for n in (2, 4, 8):
    p, m, so = patch_stage(n, STAGE)
    both = max(p, rest_inplace)
    print(f"{n}x{n} patches: patch-stage peak {p / KB:5.1f} kB (incl. {so / KB:.1f} kB stage output),"
          f" network peak {max(p, rest_peak) / KB:5.1f} kB, with in-place too {both / KB:5.1f} kB"
          f" ({'fits' if both <= SRAM_BUDGET else 'over'}), stage MACs +{100 * (m / base_macs - 1):4.1f}%,"
          f" network MACs +{100 * (m - base_macs) / sum(macs):4.1f}%")

# 3. Device-cloud split point (Neurosurgeon-style exhaustive search).
DEV_MACS_PER_S = 50e6       # invented device throughput
CLOUD_MACS_PER_S = 20e9     # invented server throughput
CLOUD_QUEUE_S = 0.010       # invented server-side fixed delay, paid once if any layer runs there
DEV_POWER_W = 0.10          # invented power while computing
RADIO_POWER_W = 0.80        # invented power while transmitting

t_dev = np.array(macs) / DEV_MACS_PER_S
t_cloud = np.array(macs) / CLOUD_MACS_PER_S
data = [in_bytes[0]] + out_bytes            # D_0 = raw input, D_j = output of layer j
N = len(LAYERS)
names = ["input"] + [L[0] for L in LAYERS]


def split_costs(mbit_s):
    B = mbit_s * 1e6 / 8
    lat, eng = [], []
    for j in range(N + 1):
        tu = data[j] / B
        cloud = t_cloud[j:].sum() + (CLOUD_QUEUE_S if j < N else 0.0)
        lat.append(t_dev[:j].sum() + tu + cloud)
        eng.append(t_dev[:j].sum() * DEV_POWER_W + tu * RADIO_POWER_W)
    return np.array(lat), np.array(eng)


print(f"\n3) split point: device {DEV_MACS_PER_S / 1e6:.0f} MMAC/s, cloud {CLOUD_MACS_PER_S / 1e9:.0f} GMAC/s")
print("split after:", " ".join(f"{n}({d / KB:.1f}kB)" for n, d in zip(names, data)))
for mbit in (0.25, 1, 4, 16, 64):
    lat, eng = split_costs(mbit)
    jl, je = int(np.argmin(lat)), int(np.argmin(eng))
    print(f"{mbit:>5} Mbit/s: cloud-only {1000 * lat[0]:7.1f} ms, device-only {1000 * lat[N]:6.1f} ms,"
          f" best latency after {names[jl]:<5} {1000 * lat[jl]:6.1f} ms;"
          f" best energy after {names[je]:<5} {1000 * eng[je]:6.2f} mJ")

# 4. Why not just stream the camera? Uplink needed for raw frames vs labels.
fps = 10
raw = 160 * 160 * 3 * fps * 8 / 1e6
print(f"\n4) streaming raw 160x160 RGB at {fps} fps needs {raw:.2f} Mbit/s;"
      f" sending one 1-byte label per frame needs {fps * 8 / 1e3:.2f} kbit/s")
