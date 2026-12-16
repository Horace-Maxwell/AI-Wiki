import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('deployment-strategies')
np = ns['np']
RUNS = int(ns['RUNS'])
run_fn = ns['run']
names = list(ns['names'])

stats = {}
for i, name in enumerate(names):
    rng = np.random.default_rng(100 + i)
    res = [run_fn(name, 0.03, rng) for _ in range(RUNS)]
    caught = [r for r in res if r[0]]
    det = round(float(np.mean([r[1] for r in caught])), 1)
    harm = abs(round(float(np.mean([r[2] for r in res])), 1)) + 0.0
    drop = int(round(float(np.mean([r[3] for r in res]))))
    extra = int(res[0][5])
    stats[name] = (det, harm, drop, extra)

_, harm_rec, drop_rec, ext_rec = stats['recreate']       # 10.6, 4001, 0
_, harm_rol, _, ext_rol = stats['rolling']               # 18.4, 2
_, harm_bg, _, ext_bg = stats['blue-green']              # 13.9, 10
det_can, harm_can, _, ext_can = stats['canary']          # 15.5, 7.6, 3
_, harm_shd, _, ext_shd = stats['shadow']                # 0.0, 10
canary_first_pct = 1

OUT = R / 'public' / 'anim' / 'deployment-strategies'
dims = {}


def scene_rollout_tradeoffs():
    sc = Scene(bi('Trading user harm against spare machines',
                  '在用户受损与备用机器之间做取舍'), h=232)

    x_lbl = 84.0
    x_harm = 92.0
    w_harm_max = 96.0
    x_div = 246.0
    x_ext = 256.0
    w_ext_max = 84.0
    bh = 18.0
    ys = [44.0, 80.0, 116.0, 152.0, 188.0]

    sc.text('hdr-h', x_harm, 25,
            bi('Extra user failures', '多出的失败请求'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)
    sc.text('hdr-e', x_ext, 25,
            bi('Extra machines', '额外机器数'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)
    sc.line('div', x_div, 16, x_div, 214, color=DIM, sw=1.3, o=0)

    row_defs = [
        ('rec', bi('Recreate', '重建式'), harm_rec, ext_rec, RED),
        ('rol', bi('Rolling', '滚动更新'), harm_rol, ext_rol, RED),
        ('bg', bi('Blue-green', '蓝绿部署'), harm_bg, ext_bg, RED),
        ('can', bi('Canary', '金丝雀'), harm_can, ext_can, TEAL),
        ('shd', bi('Shadow', '影子流量'), harm_shd, ext_shd, TEAL),
    ]

    for (tag, lbl, hv, ev, hcol), y in zip(row_defs, ys):
        ym = y + bh / 2 + 5
        sc.text(f'l-{tag}', x_lbl, ym, lbl, size=13, color=WHITE, anchor='end', weight=600, o=0)
        wh = max(2.0, w_harm_max * (hv / harm_rol))
        sc.rect(f'bh-{tag}', x_harm, y, 0, bh, fill=hcol, rx=2, o=0)
        sc.text(f'vh-{tag}', x_harm + wh + 6, ym, f'{hv:.1f}',
                size=13, color=hcol, anchor='start', weight=700, o=0)

        we = max(2.0, w_ext_max * (ev / ext_bg))
        sc.rect(f'be-{tag}', x_ext, y, 0, bh, fill=PURPLE, rx=2, o=0)
        sc.text(f've-{tag}', x_ext + we + 6, ym, f'+{ev}',
                size=13, color=PURPLE, anchor='start', weight=700, o=0)

    def hw(v):
        return max(2.0, w_harm_max * (v / harm_rol))

    def ew(v):
        return max(2.0, w_ext_max * (v / ext_bg))

    # Step 1: Recreate (0 extra machines, 4001 dropped, 10.6 extra failures) & Rolling (18.4 extra failures, +2)
    sc.change(bi(f'On a bad release in the simulation, recreate uses {ext_rec} extra machines (dropping {drop_rec} requests), while rolling causes {harm_rol:.1f} extra failures.',
                 f'在坏版本模拟中，重建式用 {ext_rec} 台额外机器（但停机丢掉 {drop_rec} 次请求），滚动更新多出 {harm_rol:.1f} 次失败。'), {
        'hdr-h': {'o': 1}, 'hdr-e': {'o': 1}, 'div': {'o': 1},
        'l-rec': {'o': 1},
        'bh-rec': {'o': 1, 'width': hw(harm_rec), 'fill': YELLOW}, 'vh-rec': {'o': 1, 'fill': YELLOW},
        'be-rec': {'o': 1, 'width': ew(ext_rec), 'fill': PURPLE}, 've-rec': {'o': 1},
        'l-rol': {'o': 1},
        'bh-rol': {'o': 1, 'width': hw(harm_rol), 'fill': YELLOW}, 'vh-rol': {'o': 1, 'fill': YELLOW},
        'be-rol': {'o': 1, 'width': ew(ext_rol), 'fill': PURPLE}, 've-rol': {'o': 1},
    })

    # Step 2: Blue-green -> instant flip back, yet 13.9 extra failures and +10 extra machines
    sc.change(bi(f'Blue-green flips back at once, yet switching everyone together still causes {harm_bg:.1f} extra failures and needs {ext_bg} spare machines.',
                 f'蓝绿部署虽能秒级切回，但先把全部用户切过去仍造成 {harm_bg:.1f} 次额外失败，且需 {ext_bg} 台备用机器。'), {
        'bh-rec': {'fill': RED}, 'vh-rec': {'fill': RED},
        'bh-rol': {'fill': RED}, 'vh-rol': {'fill': RED},
        'l-bg': {'o': 1},
        'bh-bg': {'o': 1, 'width': hw(harm_bg), 'fill': YELLOW}, 'vh-bg': {'o': 1, 'fill': YELLOW},
        'be-bg': {'o': 1, 'width': ew(ext_bg), 'fill': YELLOW}, 've-bg': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Canary -> 1% first stage takes 15.5 min, cutting extra failures to 7.6 with +3 machines
    sc.change(bi(f'Starting a canary at {canary_first_pct}% takes {det_can:.1f} minutes to catch the bug, cutting extra failures to {harm_can:.1f} with at most {ext_can} spare machines.',
                 f'金丝雀先放 {canary_first_pct}% 流量，虽需 {det_can:.1f} 分钟抓出故障，但把额外失败压到 {harm_can:.1f} 次，最多用 {ext_can} 台备用机。'), {
        'bh-bg': {'fill': RED}, 'vh-bg': {'fill': RED},
        'be-bg': {'fill': PURPLE}, 've-bg': {'fill': PURPLE},
        'l-can': {'o': 1},
        'bh-can': {'o': 1, 'width': hw(harm_can), 'fill': YELLOW}, 'vh-can': {'o': 1, 'fill': YELLOW},
        'be-can': {'o': 1, 'width': ew(ext_can), 'fill': YELLOW}, 've-can': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Shadow -> 0.0 extra user failures, +10 extra machines
    sc.change(bi(f'Shadowing sends copies of live requests without showing users the new answers: {harm_shd:.1f} extra user failures, using {ext_shd} spare machines.',
                 f'影子流量只把请求复制一份给新模型、不把结果发给用户：额外用户失败为 {harm_shd:.1f}，但要 {ext_shd} 台备用机器。'), {
        'bh-can': {'fill': TEAL}, 'vh-can': {'fill': TEAL},
        'be-can': {'fill': PURPLE}, 've-can': {'fill': PURPLE},
        'l-shd': {'o': 1},
        'bh-shd': {'o': 1, 'width': hw(harm_shd), 'fill': YELLOW}, 'vh-shd': {'o': 1, 'fill': YELLOW},
        'be-shd': {'o': 1, 'width': ew(ext_shd), 'fill': YELLOW}, 've-shd': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this simulation no rollout was free: protecting users cost spare machines, a longer check, or dropped requests.',
                 '在这个模拟里没有零代价的发布：保护用户要付出备用机器、更长的观察期或丢掉请求的代价。'), {
        'bh-shd': {'fill': TEAL}, 'vh-shd': {'fill': TEAL},
        'be-shd': {'fill': PURPLE}, 've-shd': {'fill': PURPLE},
    })

    return sc


dims['rollout-tradeoffs'] = scene_rollout_tradeoffs().write(OUT, 'rollout-tradeoffs')
print(json.dumps(dims))
