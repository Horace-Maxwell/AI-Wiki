import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('embodied-evaluation')
wilson = ns['wilson']
spl_fn = ns['spl']
n_runs = int(ns['n'])
agents_spec = ns['agents']

OUT = R / 'public' / 'anim' / 'embodied-evaluation'


def compute_two_agents():
    rng = np.random.default_rng(16)
    shortest = rng.uniform(1.0, 30.0, n_runs)
    results = []
    for name, (p_succ, detour_mean, detour_sd) in agents_spec.items():
        s = (rng.random(n_runs) < p_succ).astype(float)
        ratio = 1.0 + np.abs(rng.normal(detour_mean, detour_sd, n_runs))
        taken = shortest * ratio
        k = int(s.sum())
        lo, hi = wilson(k, n_runs)
        est = spl_fn(s, shortest, taken)
        boot = []
        for _ in range(2000):
            idx = rng.integers(0, n_runs, n_runs)
            boot.append(spl_fn(s[idx], shortest[idx], taken[idx]))
        blo, bhi = np.percentile(boot, [2.5, 97.5])
        results.append({
            'rate': k / n_runs, 'wlo': float(lo), 'whi': float(hi),
            'spl': float(est), 'blo': float(blo), 'bhi': float(bhi),
        })
    assert abs(results[1]['spl'] - float(ns['est'])) < 1e-12
    return results[0], results[1]


def scene_success_versus_path_quality():
    ag_a, ag_b = compute_two_agents()
    runs = n_runs
    sr_a, sr_b = ag_a['rate'], ag_b['rate']      # 0.740, 0.680
    sp_a, sp_b = ag_a['spl'], ag_b['spl']        # 0.409, 0.623

    sc = Scene(bi('Why raw success rate hides clumsy detours',
                  '为什么单一成功率会掩盖绕远路'), h=256)

    # Top panel: Start -> Goal routes for Robot A (wanders) vs Robot B (direct)
    x_st, x_gl = 66.0, 344.0
    y_route = 60.0
    sc.circle('pt-st', x_st, y_route, 5.0, fill=GREY, o=0)
    sc.text('lbl-st', x_st, y_route + 22, bi('start', '起点'), size=13, color=GREY, o=0)
    sc.circle('pt-gl', x_gl, y_route, 5.5, fill=TEAL, o=0)
    sc.text('lbl-gl', x_gl, y_route + 22, bi('goal', '终点'), size=13, color=TEAL, o=0)

    # Wandering curve A (arch above & dip) and direct route B
    d_route_a = (f'M {x_st:.1f} {y_route:.1f} '
                 f'C 118 12, 168 104, 218 24 '
                 f'S 296 96, {x_gl:.1f} {y_route:.1f}')
    d_route_b = f'M {x_st:.1f} {y_route:.1f} L {x_gl:.1f} {y_route:.1f}'
    sc.path('rt-a', d_route_a, color=BLUE, sw=2.3, o=0)
    sc.path('rt-b', d_route_b, color=TEAL, sw=2.5, o=0)

    sc.text('tag-rt-a', 206, 18, bi('Robot A: long detour', '机器人 A：常绕远路'),
            size=13, color=BLUE, weight=600, o=0)
    sc.text('tag-rt-b', 206, 98, bi('Robot B: direct path', '机器人 B：走直线'),
            size=13, color=TEAL, weight=600, o=0)

    # Bottom panel: horizontal score bars on [0, 1.0]
    bx0, bx1 = 92.0, 332.0
    bw_max = bx1 - bx0

    def Xv(v):
        return bx0 + float(v) * bw_max

    y_a, y_b = 144.0, 188.0
    bh = 22.0

    # Axis baseline & ticks 0, 0.5, 1.0
    sc.line('b-axis', bx0, 222, bx1, 222, color=GREY, sw=1.3, o=0)
    for ti, tv in enumerate((0.0, 0.5, 1.0)):
        tx = Xv(tv)
        sc.line(f'btk-{ti}', tx, 222, tx, 227, color=GREY, sw=1.3, o=0)
        sc.text(f'btl-{ti}', tx, 243, f'{tv:.1f}' if tv in (0.5,) else f'{int(tv)}',
                size=13, color=GREY, o=0)

    sc.text('row-a', bx0 - 10, y_a + 15, bi('Robot A', '机器人 A'),
            size=13, color=BLUE, weight=700, anchor='end', o=0)
    sc.text('row-b', bx0 - 10, y_b + 15, bi('Robot B', '机器人 B'),
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Ghost raw-success outlines (remain visible after SPL shrink)
    sc.rect('gh-a', bx0, y_a, sr_a * bw_max, bh, fill='none', stroke=DIM, sw=1.3, dash='3 3', rx=4, o=0)
    sc.rect('gh-b', bx0, y_b, sr_b * bw_max, bh, fill='none', stroke=DIM, sw=1.3, dash='3 3', rx=4, o=0)

    # Active score bars + 95% interval whiskers + numeric labels on far right
    sc.rect('bar-a', bx0, y_a, sr_a * bw_max, bh, fill=BLUE, rx=4, o=0)
    sc.rect('bar-b', bx0, y_b, sr_b * bw_max, bh, fill=TEAL, rx=4, o=0)

    sc.line('ci-a', Xv(ag_a['wlo']), y_a + bh / 2, Xv(ag_a['whi']), y_a + bh / 2,
            color=WHITE, sw=2.0, o=0)
    sc.line('ci-b', Xv(ag_b['wlo']), y_b + bh / 2, Xv(ag_b['whi']), y_b + bh / 2,
            color=WHITE, sw=2.0, o=0)

    sc.text('val-a', 342, y_a + 15, f'{sr_a:.2f}', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('val-b', 342, y_b + 15, f'{sr_b:.2f}', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Step 1: Contrast wandering vs direct paths
    sc.change(bi(f'In the synthetic {runs}-run test, Robot A often takes long detours while Robot B walks nearly straight.',
                 f'在 {runs} 次合成测试中，机器人 A 经常绕远路，而机器人 B 几乎走直线。'), {
        'pt-st': {'o': 1}, 'lbl-st': {'o': 1}, 'pt-gl': {'o': 1}, 'lbl-gl': {'o': 1},
        'rt-a': {'o': 1, 'stroke': YELLOW}, 'tag-rt-a': {'o': 1, 'fill': YELLOW},
        'rt-b': {'o': 1, 'stroke': YELLOW}, 'tag-rt-b': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Raw success rates (A leads 0.74 vs 0.68, intervals overlap)
    sc.change(bi(f'On raw success rate alone, Robot A leads ({sr_a:.2f} vs {sr_b:.2f}), though their uncertainty ranges overlap.',
                 f'只看原始成功率，A 排在前面（{sr_a:.2f} 对 {sr_b:.2f}），但两者的不确定区间相互重叠。'), {
        'rt-a': {'stroke': BLUE}, 'tag-rt-a': {'fill': BLUE},
        'rt-b': {'stroke': TEAL}, 'tag-rt-b': {'fill': TEAL},
        'b-axis': {'o': 1}, 'btk-0': {'o': 1}, 'btk-1': {'o': 1}, 'btk-2': {'o': 1},
        'btl-0': {'o': 1}, 'btl-1': {'o': 1}, 'btl-2': {'o': 1},
        'row-a': {'o': 1}, 'row-b': {'o': 1},
        'gh-a': {'o': 1}, 'gh-b': {'o': 1},
        'bar-a': {'o': 0.88, 'fill': YELLOW}, 'bar-b': {'o': 0.88},
        'ci-a': {'o': 1}, 'ci-b': {'o': 1},
        'val-a': {'o': 1, 'fill': YELLOW}, 'val-b': {'o': 1},
    })

    # Step 3: Discounting detours shrinks Robot A from 0.74 down to 0.41
    sc.change(bi(f'Weighting each arrival by path directness shrinks wandering Robot A from {sr_a:.2f} down to {sp_a:.2f}.',
                 f'按路线直接程度给每次到达打折后，爱绕路的 A 得分从 {sr_a:.2f} 缩水到 {sp_a:.2f}。'), {
        'bar-a': {'width': sp_a * bw_max, 'fill': YELLOW},
        'ci-a': {'x1': Xv(ag_a['blo']), 'x2': Xv(ag_a['bhi']), 'stroke': YELLOW},
        'val-a': {'text': f'{sp_a:.2f}', 'fill': YELLOW},
    })

    # Step 4: Direct Robot B barely shrinks (0.68 -> 0.62) and wins cleanly
    sc.change(bi(f'Direct Robot B barely drops, from {sr_b:.2f} to {sp_b:.2f}, overtaking Robot A with separated ranges.',
                 f'走直线的 B 仅从 {sr_b:.2f} 微降到 {sp_b:.2f}，反超 A 且两个区间不再重叠。'), {
        'bar-a': {'fill': BLUE}, 'ci-a': {'stroke': WHITE}, 'val-a': {'fill': BLUE},
        'bar-b': {'width': sp_b * bw_max, 'fill': YELLOW},
        'ci-b': {'x1': Xv(ag_b['blo']), 'x2': Xv(ag_b['bhi']), 'stroke': YELLOW},
        'val-b': {'text': f'✓ {sp_b:.2f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('One success rate hides how a robot got there; counting path efficiency and uncertainty can flip the winner.',
                 '单一成功率掩盖了机器人怎样到达；计入路线效率与不确定区间可能彻底改写赢家。'), {
        'bar-b': {'fill': TEAL}, 'ci-b': {'stroke': WHITE}, 'val-b': {'fill': TEAL},
    })

    return sc


dims = {'success-versus-path-quality': scene_success_versus_path_quality().write(OUT, 'success-versus-path-quality')}
print(json.dumps(dims))
