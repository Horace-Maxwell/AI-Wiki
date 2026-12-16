import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('gpu-memory')
GB = float(ns['GB'])
psi = float(ns['psi'])
model_states = ns['model_states']
activations = ns['activations']

st32 = model_states(psi, False)
st16 = model_states(psi, True)
w32_gb = st32['weights'] / GB
go32_gb = (st32['grads'] + st32['optimizer']) / GB
act32_gb = activations(4, False) / GB
tot32_gb = w32_gb + go32_gb + act32_gb

w16_gb = st16['weights'] / GB
go16_gb = (st16['grads'] + st16['optimizer']) / GB
st_tot_gb = w16_gb + go16_gb
act16_gb = activations(2, False) / GB
tot16_gb = st_tot_gb + act16_gb

act_ck_gb = activations(2, True) / GB
tot_ck_gb = st_tot_gb + act_ck_gb
recomp_pct = float(ns['fwd'] / (ns['fwd'] + ns['bwd'])) * 100.0

w13_gb = float(ns['weights13']) / GB
hbm_gb = float(ns['hbm']) / GB
left_gb = float(ns['left']) / GB
kv_req_gb = float(ns['per_token']) * 2048 / GB
n_reqs = int(ns['left'] // (ns['per_token'] * 2048))
kv_used_gb = n_reqs * kv_req_gb
psi_b = psi / 1e9
psi13_b = 13

OUT = R / 'public' / 'anim' / 'gpu-memory'
dims = {}


def scene_gpu_memory_bill():
    sc = Scene(bi('What fills a 40 GB GPU in practice',
                  '40 GB 显存账单：状态、激活与缓存'), h=296)

    x0 = 78.0
    max_w = 186.0
    scale = max_w / tot32_gb

    sc.text('lg-w', 72, 18, bi('weights', '权重'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('lg-s', 184, 18, bi('grads+Adam', '梯度+优化器'), size=13, fill=PURPLE, weight=700, o=0)
    sc.text('lg-a', 310, 18, bi('acts / KV', '激活 / 缓存'), size=13, fill=TEAL, weight=700, o=0)

    x_cap = x0 + hbm_gb * scale
    sc.line('cap-ln', x_cap, 42, x_cap, 212, stroke=DIM, width=1.4, dash='4 3', o=0)
    sc.text('cap-lb', x_cap, 38, bi(f'{hbm_gb:.0f} GB card', f'{hbm_gb:.0f} GB 上限'),
            size=13, fill=GREY, o=0)

    rows = [
        (bi('FP32', '全精度'), w32_gb, go32_gb, act32_gb,
         bi(f'{tot32_gb:.1f} GB ✗', f'{tot32_gb:.1f} GB ✗'), RED),
        (bi('Mixed', '混合精度'), w16_gb, go16_gb, act16_gb,
         bi(f'{tot16_gb:.1f} GB ✗', f'{tot16_gb:.1f} GB ✗'), RED),
        (bi('+ Ckpt', '+ 重计算'), w16_gb, go16_gb, act_ck_gb,
         bi(f'{tot_ck_gb:.1f} GB ✓', f'{tot_ck_gb:.1f} GB ✓'), TEAL),
        (bi('13B serve', '13B 推理'), w13_gb, 0.0, kv_used_gb,
         bi(f'{n_reqs} reqs ✓', f'装 {n_reqs} 请求 ✓'), TEAL),
    ]

    for r, (rname, wg, sg, ag, rtxt, rcol) in enumerate(rows):
        yr = 54.0 + r * 40.0
        bh = 20.0
        sc.text(f'rn-{r}', 40, yr + 15, rname, size=13, fill=GREY, weight=700, o=0)
        ww = wg * scale
        sw = sg * scale
        aw = ag * scale
        sc.rect(f'bw-{r}', x0, yr, ww, bh, fill=BLUE, stroke=BLUE, sw=0.8, rx=2, o=0)
        if sw > 0:
            sc.rect(f'bs-{r}', x0 + ww, yr, sw, bh, fill=PURPLE, stroke=PURPLE, sw=0.8, rx=2, o=0)
        sc.rect(f'ba-{r}', x0 + ww + sw, yr, aw, bh, fill=TEAL, stroke=TEAL, sw=0.8, rx=2, o=0)
        sc.text(f'rt-{r}', 332, yr + 15, rtxt, size=13, fill=rcol, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 22,
            bi('Shrink activations to train; page KV to serve',
               '训练靠混精与重算压激活；推理靠分页装缓存'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Single precision 1.5B training -> 24.0 GB states + 120.8 GB activations
    sc.change(bi(f'A simple estimate: training a {psi_b:.1f}B model in single precision needs {st_tot_gb:.1f} GB of states plus {act32_gb:.1f} GB of activations, far past {hbm_gb:.0f} GB.',
                 f'粗略估算，单精度训练 {psi_b:.1f}B 模型需 {st_tot_gb:.1f} GB 模型状态与 {act32_gb:.1f} GB 激活值，远超 {hbm_gb:.0f} GB 单卡显存。'),
              {'lg-w': {'o': 1}, 'lg-s': {'o': 1}, 'lg-a': {'o': 1},
               'cap-ln': {'o': 1}, 'cap-lb': {'o': 1},
               'rn-0': {'o': 1, 'fill': YELLOW},
               'bw-0': {'o': 1}, 'bs-0': {'o': 1},
               'ba-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'rt-0': {'o': 1, 'fill': YELLOW}})

    # Step 2: Mixed precision -> states stay 24.0 GB, activations halve to 60.4 GB
    sc.change(bi(f'Mixed precision keeps Adam states at {st_tot_gb:.1f} GB ({w16_gb:.1f} GB weights plus master copies), but halves activations to {act16_gb:.1f} GB ({tot16_gb:.1f} GB total).',
                 f'混合精度下模型状态仍占 {st_tot_gb:.1f} GB（含 {w16_gb:.1f} GB 权重与主副本），但激活减半至 {act16_gb:.1f} GB（共 {tot16_gb:.1f} GB）。'),
              {'rn-0': {'fill': GREY}, 'ba-0': {'fill': TEAL, 'stroke': TEAL}, 'rt-0': {'fill': RED},
               'rn-1': {'o': 1, 'fill': YELLOW},
               'bw-1': {'o': 1}, 'bs-1': {'o': 1},
               'ba-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'rt-1': {'o': 1, 'fill': YELLOW}})

    # Step 3: Layer activation checkpointing -> 6.29 GB activations, 30.3 GB fits in 40 GB!
    sc.change(bi(f'Keeping only layer inputs and recomputing internals drops activations to {act_ck_gb:.2f} GB, fitting the {tot_ck_gb:.1f} GB run inside {hbm_gb:.0f} GB at {recomp_pct:.0f}% extra math.',
                 f'只存层输入并在反向时重算，激活降至 {act_ck_gb:.2f} GB，总占 {tot_ck_gb:.1f} GB 装进 {hbm_gb:.0f} GB 卡（多算 {recomp_pct:.0f}%）。'),
              {'rn-1': {'fill': GREY}, 'ba-1': {'fill': TEAL, 'stroke': TEAL}, 'rt-1': {'fill': RED},
               'rn-2': {'o': 1, 'fill': YELLOW},
               'bw-2': {'o': 1}, 'bs-2': {'o': 1},
               'ba-2': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'rt-2': {'o': 1, 'fill': YELLOW}})

    # Step 4: Serving OPT-13B on 40 GB -> 26 GB weights + 14 GB for 8 full KV caches
    sc.change(bi(f'At inference on a {psi13_b}B model, weights take {w13_gb:.0f} GB and the remaining {left_gb:.0f} GB holds at most {n_reqs} full-context token caches.',
                 f'部署 {psi13_b}B 模型推理时，权重常驻 {w13_gb:.0f} GB，剩下的 {left_gb:.0f} GB 最多只能装下 {n_reqs} 个满长度请求的键值缓存。'),
              {'rn-2': {'fill': GREY}, 'ba-2': {'fill': TEAL, 'stroke': TEAL}, 'rt-2': {'fill': TEAL},
               'rn-3': {'o': 1, 'fill': YELLOW},
               'bw-3': {'o': 1},
               'ba-3': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'rt-3': {'o': 1, 'fill': YELLOW}})

    # Step 5: Takeaway
    sc.change(bi('Know which slice overflows: here mixed precision and recomputation shrank activations, and cached keys and values capped requests.',
                 '先看清哪一项超限：这里混合精度与重算压低了激活值，而缓存的键值数据限制了能同时装下的请求数。'),
              {'rn-3': {'fill': GREY}, 'ba-3': {'fill': TEAL, 'stroke': TEAL}, 'rt-3': {'fill': TEAL},
               'bar': {'o': 1}, 'bt': {'o': 1}})

    return sc


dims['gpu-memory-bill'] = scene_gpu_memory_bill().write(OUT, 'gpu-memory-bill')
print(json.dumps(dims))
