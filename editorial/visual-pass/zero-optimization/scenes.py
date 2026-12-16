import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('zero-optimization')
per_dev = ns['per_device_bytes']
train_fn = ns['train']
K_bytes = int(ns['K'])

psi = 7.5e9
nd = 64
tot_bytes = 2 + 2 + K_bytes

# Per-GPU breakdown in GB for 7.5B on 64 GPUs across stages 0..3
w_gb = [2 * psi / 1e9, 2 * psi / 1e9, 2 * psi / 1e9, 2 * psi / nd / 1e9]
g_gb = [2 * psi / 1e9, 2 * psi / 1e9, 2 * psi / nd / 1e9, 2 * psi / nd / 1e9]
o_gb = [K_bytes * psi / 1e9, K_bytes * psi / nd / 1e9, K_bytes * psi / nd / 1e9, K_bytes * psi / nd / 1e9]
tot_gb = [per_dev(psi, nd, st) / 1e9 for st in range(4)]

# Exact communication ratios from simulated ring training
_, _, base_sent, _ = train_fn(0)
ratios = [train_fn(st)[2] / base_sent for st in range(4)]

# Max model size fitting in 32 GB across 64 GPUs
cap_gb = 32.0
max_b0 = (cap_gb * 1e9) / per_dev(1.0, nd, 0) / 1e9
max_b3 = (cap_gb * 1e9) / per_dev(1.0, nd, 3) / 1e9
psi_b = psi / 1e9

OUT = R / 'public' / 'anim' / 'zero-optimization'
dims = {}


def scene_zero_state_sharding():
    sc = Scene(bi('Sharding the 16-byte training state',
                  '把每参数 16 字节状态分摊到各卡'), h=296)

    x0 = 78.0
    max_w = 186.0
    scale = max_w / tot_gb[0]  # 1.55 px per GB

    # Legend at top
    sc.text('lg-w', 88, 18, bi('weights 2B', '权重 2B'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('lg-g', 194, 18, bi('grads 2B', '梯度 2B'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('lg-o', 306, 18, bi(f'Adam {K_bytes}B', f'优化器 {K_bytes}B'), size=13, fill=PURPLE, weight=700, o=0)

    # 32 GB single-GPU memory cap guide
    x_cap = x0 + cap_gb * scale
    sc.line('cap-ln', x_cap, 42, x_cap, 210, stroke=DIM, width=1.4, dash='4 3', o=0)
    sc.text('cap-lb', x_cap, 38, bi(f'{cap_gb:.0f} GB cap', f'{cap_gb:.0f} GB 上限'),
            size=13, fill=GREY, o=0)

    row_names = [
        bi('Plain DP', '普通复制'),
        bi('Stage 1', '第 1 阶段'),
        bi('Stage 2', '第 2 阶段'),
        bi('Stage 3', '第 3 阶段'),
    ]

    for r in range(4):
        yr = 54.0 + r * 40.0
        bh = 20.0
        sc.text(f'rn-{r}', 40, yr + 15, row_names[r], size=13, fill=GREY, weight=700, o=0)
        ww = max(w_gb[r] * scale, 1.5)
        gw = max(g_gb[r] * scale, 1.5)
        ow = max(o_gb[r] * scale, 2.2)
        sc.rect(f'bw-{r}', x0, yr, ww, bh, fill=BLUE, stroke=BLUE, sw=0.8, rx=2, o=0)
        sc.rect(f'bg-{r}', x0 + ww, yr, gw, bh, fill=TEAL, stroke=TEAL, sw=0.8, rx=2, o=0)
        sc.rect(f'bo-{r}', x0 + ww + gw, yr, ow, bh, fill=PURPLE, stroke=PURPLE, sw=0.8, rx=2, o=0)

        mark = '✗' if tot_gb[r] > cap_gb else '✓'
        col = RED if tot_gb[r] > cap_gb else TEAL
        fmt_gb = f'{tot_gb[r]:.2f}' if r == 3 else f'{tot_gb[r]:.1f}'
        sc.text(f'rt-{r}', 332, yr + 15,
                bi(f'{fmt_gb} GB · {ratios[r]:.1f}× {mark}',
                   f'{fmt_gb} GB · {ratios[r]:.1f}× {mark}'),
                size=13, fill=col, weight=700, o=0)

    sc.text('fit-lbl', 200, 232,
            bi(f'largest model in {cap_gb:.0f} GB: {max_b0:.0f}B → {max_b3:.0f}B',
               f'{cap_gb:.0f} GB 单卡可装最大模型: {max_b0:.0f}B → {max_b3:.0f}B'),
            size=13, fill=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 22,
            bi('Stages 1–2 save memory free; Stage 3 pays 1.5×',
               '前两阶段零额外通信省显存；第三阶段通信 1.5 倍'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Plain DP copies 120 GB everywhere
    sc.change(bi(f'With mixed-precision Adam ({tot_bytes} bytes per weight), a {psi_b:.1f}B model copies {tot_gb[0]:.1f} GB onto every card—far past a {cap_gb:.0f} GB card.',
                 f'混合精度 Adam 每参数占 {tot_bytes} 字节，{psi_b:.1f}B 模型在每张卡都复制 {tot_gb[0]:.1f} GB，远超 {cap_gb:.0f} GB 单卡上限。'),
              {'lg-w': {'o': 1}, 'lg-g': {'o': 1}, 'lg-o': {'o': 1},
               'cap-ln': {'o': 1}, 'cap-lb': {'o': 1},
               'rn-0': {'o': 1, 'fill': YELLOW},
               'bw-0': {'o': 1}, 'bg-0': {'o': 1},
               'bo-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'rt-0': {'o': 1, 'fill': YELLOW}})

    # Step 2: Stage 1 splits optimizer state -> 31.4 GB, 1.0x comm
    sc.change(bi(f'Stage 1 splits the bulky optimizer bookkeeping across {nd} cards, cutting memory to {tot_gb[1]:.1f} GB at {ratios[1]:.1f}× traffic.',
                 f'第 1 阶段把占大头的优化器状态均摊到 {nd} 张卡，显存降至 {tot_gb[1]:.1f} GB，通信仍为 {ratios[1]:.1f} 倍。'),
              {'rn-0': {'fill': GREY},
               'bo-0': {'fill': PURPLE, 'stroke': PURPLE},
               'rt-0': {'fill': RED},
               'rn-1': {'o': 1, 'fill': YELLOW},
               'bw-1': {'o': 1}, 'bg-1': {'o': 1},
               'bo-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'rt-1': {'o': 1, 'fill': YELLOW}})

    # Step 3: Stage 2 splits gradients too -> 16.6 GB, still 1.0x comm
    sc.change(bi(f'Stage 2 splits gradients too, dropping per-card state to {tot_gb[2]:.1f} GB while still sending the exact same {ratios[2]:.1f}× traffic.',
                 f'第 2 阶段连梯度也拆开分摊，单卡状态再降到 {tot_gb[2]:.1f} GB，而每步通信量依然保持 {ratios[2]:.1f} 倍。'),
              {'rn-1': {'fill': GREY},
               'bo-1': {'fill': PURPLE, 'stroke': PURPLE},
               'rt-1': {'fill': TEAL},
               'rn-2': {'o': 1, 'fill': YELLOW},
               'bw-2': {'o': 1},
               'bg-2': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'bo-2': {'o': 1},
               'rt-2': {'o': 1, 'fill': YELLOW}})

    # Step 4: Stage 3 splits weights too -> 1.88 GB, 1.5x comm, 2B -> 128B fit
    sc.change(bi(f'Stage three splits weights too—down to {tot_gb[3]:.2f} GB at {ratios[3]:.1f}× traffic—lifting the cluster model cap from {max_b0:.0f}B to {max_b3:.0f}B.',
                 f'第三阶段把权重也拆开（仅占 {tot_gb[3]:.2f} GB，通信 {ratios[3]:.1f} 倍），使集群可装模型从 {max_b0:.0f}B 跃升至 {max_b3:.0f}B。'),
              {'rn-2': {'fill': GREY},
               'bg-2': {'fill': TEAL, 'stroke': TEAL},
               'rt-2': {'fill': TEAL},
               'rn-3': {'o': 1, 'fill': YELLOW},
               'bw-3': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'bg-3': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'bo-3': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'rt-3': {'o': 1, 'fill': YELLOW},
               'fit-lbl': {'o': 1, 'fill': YELLOW}})

    # Step 5: Takeaway
    sc.change(bi('Eliminating duplicate copies across data-parallel cards slashes memory; in the article’s simulation the trained weights stay identical.',
                 '去掉多卡间的重复状态副本即可大幅省下显存，文中的模拟里训练出的权重与普通并行完全相同。'),
              {'rn-3': {'fill': GREY},
               'bw-3': {'fill': BLUE, 'stroke': BLUE},
               'bg-3': {'fill': TEAL, 'stroke': TEAL},
               'bo-3': {'fill': PURPLE, 'stroke': PURPLE},
               'rt-3': {'fill': TEAL},
               'fit-lbl': {'fill': TEAL},
               'bar': {'o': 1}, 'bt': {'o': 1}})

    return sc


dims['zero-state-sharding'] = scene_zero_state_sharding().write(OUT, 'zero-state-sharding')
print(json.dumps(dims))
