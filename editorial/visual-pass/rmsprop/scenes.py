import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('rmsprop')
gradients = ns['gradients']
plain = ns['plain']

gs = [int(round(g)) for g in gradients]
vs = [float(r[1]) for r in plain]
rate = 0.2
eps = 0.1
effs = [rate / (math.sqrt(v) + eps) for v in vs]
assert math.isclose(plain[-1][0], -sum(g * e for g, e in zip(gradients, effs)), rel_tol=1e-12)

v0, v1, v2, v3 = int(vs[0]), int(vs[1]), int(vs[2]), vs[3]
e0, e1, e2, e3 = effs

OUT = R / 'public' / 'anim' / 'rmsprop'


def scene_fading_spike_memory():
    sc = Scene(bi('Letting old slope spikes fade away',
                  '让过去的斜率尖峰慢慢淡出'), h=254)

    cxs = (118, 188, 258, 328)
    bw = 34
    top_base = 114.0
    bot_base = 208.0
    v_scale = 8.2      # v = 8 -> 65.6 px (top ~48)
    e_scale = 340.0    # e = 0.151 -> 51.3 px (top ~157)

    # Row labels on left
    sc.text('row-v', 16, 82, bi('memory', '近期尺度'),
            size=13, fill=PURPLE, anchor='start', weight=700, o=0)
    sc.text('row-e', 16, 184, bi('step scale', '步幅比例'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.text('row-g', 16, 236, bi('slope', '当前斜率'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)

    sc.line('base-v', 94, top_base, 362, top_base, stroke=DIM, width=1.4, o=0)
    sc.line('base-e', 94, bot_base, 362, bot_base, stroke=DIM, width=1.4, o=0)

    v_strs = (f'{v0}', f'{v1}', f'{v2}', f'{v3:.1f}')
    for k, (cx, g_val, v_val, v_str, e_val) in enumerate(zip(cxs, gs, vs, v_strs, effs)):
        sc.rect(f'vb-{k}', cx - bw / 2, top_base - 1, bw, 1, fill=PURPLE, rx=4, o=0)
        sc.text(f'vt-{k}', cx, top_base - v_scale * v_val - 7, v_str,
                size=13, fill=PURPLE, weight=700, o=0)

        sc.rect(f'eb-{k}', cx - bw / 2, bot_base - 1, bw, 1, fill=TEAL, rx=4, o=0)
        sc.text(f'et-{k}', cx, bot_base - e_scale * e_val - 7, f'{e_val:.2f}',
                size=13, fill=TEAL, weight=700, o=0)

        sc.text(f'gt-{k}', cx, 236, f'{g_val}', size=14, fill=BLUE, weight=700, o=0)

    # Step 1: Steep slope 4 -> memory 8, step scale 0.07
    hv0, he0 = v_scale * vs[0], e_scale * effs[0]
    sc.change(bi(f'A sudden steep slope of {gs[0]} pushes the moving squared-slope memory to {v0}, shrinking the step scale to {e0:.2f}.',
                 f'突然遇到陡斜率 {gs[0]}，近期斜率平方均值跳到 {v0}，把步幅比例压到 {e0:.2f}。'), {
        'row-v': {'o': 1}, 'row-e': {'o': 1}, 'row-g': {'o': 1},
        'base-v': {'o': 1}, 'base-e': {'o': 1},
        'gt-0': {'o': 1, 'fill': YELLOW},
        'vb-0': {'o': 1, 'y': top_base - hv0, 'height': hv0, 'fill': YELLOW},
        'vt-0': {'o': 1, 'fill': YELLOW},
        'eb-0': {'o': 1, 'y': bot_base - he0, 'height': he0, 'fill': YELLOW},
        'et-0': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: First quiet step (slope 0) halves memory to 4, step scale rises to 0.10
    hv1, he1 = v_scale * vs[1], e_scale * effs[1]
    sc.change(bi(f'Next comes slope {gs[1]}: the weight stays put, yet stored memory halves to {v1} and step scale rises to {e1:.2f}.',
                 f'接着斜率为 {gs[1]}：权重虽不动，存储尺度却减半到 {v1}，步幅比例回升到 {e1:.2f}。'), {
        'gt-0': {'fill': BLUE}, 'vb-0': {'fill': PURPLE}, 'vt-0': {'fill': PURPLE},
        'eb-0': {'fill': TEAL}, 'et-0': {'fill': TEAL},
        'gt-1': {'o': 1, 'fill': YELLOW},
        'vb-1': {'o': 1, 'y': top_base - hv1, 'height': hv1, 'fill': YELLOW},
        'vt-1': {'o': 1, 'fill': YELLOW},
        'eb-1': {'o': 1, 'y': bot_base - he1, 'height': he1, 'fill': YELLOW},
        'et-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Second quiet step (slope 0) halves memory to 2, step scale climbs to 0.13
    hv2, he2 = v_scale * vs[2], e_scale * effs[2]
    sc.change(bi(f'A second {gs[2]} slope halves that old spike again to {v2}, letting the step scale climb further to {e2:.2f}.',
                 f'又一次 {gs[2]} 斜率让旧尖峰再减半到 {v2}，步幅比例继续升到 {e2:.2f}。'), {
        'gt-1': {'fill': BLUE}, 'vb-1': {'fill': PURPLE}, 'vt-1': {'fill': PURPLE},
        'eb-1': {'fill': TEAL}, 'et-1': {'fill': TEAL},
        'gt-2': {'o': 1, 'fill': YELLOW},
        'vb-2': {'o': 1, 'y': top_base - hv2, 'height': hv2, 'fill': YELLOW},
        'vt-2': {'o': 1, 'fill': YELLOW},
        'eb-2': {'o': 1, 'y': bot_base - he2, 'height': he2, 'fill': YELLOW},
        'et-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Gentle slope 1 arrives -> memory 1.5, step recovers to 0.15
    hv3, he3 = v_scale * vs[3], e_scale * effs[3]
    sc.change(bi(f'When slope {gs[3]} arrives, memory settles at {v3:.1f} and the step recovers to {e3:.2f}, over double {e0:.2f}.',
                 f'等平缓斜率 {gs[3]} 到来时，尺度落在 {v3:.1f}，步幅恢复到 {e3:.2f}，超过 {e0:.2f} 的两倍。'), {
        'gt-2': {'fill': BLUE}, 'vb-2': {'fill': PURPLE}, 'vt-2': {'fill': PURPLE},
        'eb-2': {'fill': TEAL}, 'et-2': {'fill': TEAL},
        'gt-3': {'o': 1, 'fill': YELLOW},
        'vb-3': {'o': 1, 'y': top_base - hv3, 'height': hv3, 'fill': YELLOW},
        'vt-3': {'o': 1, 'fill': YELLOW},
        'eb-3': {'o': 1, 'y': bot_base - he3, 'height': he3, 'fill': YELLOW},
        'et-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('RMSProp fades old squared slopes with a moving average, so one early spike need not slow updates forever.',
                 'RMSProp 用移动平均淡化旧的斜率平方，避免一次早期尖峰永远拖慢更新。'), {
        'gt-3': {'fill': BLUE}, 'vb-3': {'fill': PURPLE}, 'vt-3': {'fill': PURPLE},
        'eb-3': {'fill': TEAL}, 'et-3': {'fill': TEAL},
    })

    return sc


dims = {'fading-spike-memory': scene_fading_spike_memory().write(OUT, 'fading-spike-memory')}
print(json.dumps(dims))
