import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('alphazero')
res = ns['train'](0)
v0 = res['before']['values']
v20 = res['checkpoints'][0]['values']
v40 = res['checkpoints'][1]['values']
v60 = res['after']['values']
w0_raw = len(res['before']['raw_wrong'])
w0_sea = len(res['before']['search_wrong'])
w60_raw = len(res['after']['raw_wrong'])
assert w60_raw == 0 and len(res['after']['search_wrong']) == 0

OUT = R / 'public' / 'anim' / 'alphazero'
dims = {}


def scene_selfplay_value_wave():
    sc = Scene(bi('How self-play learns winning vs losing states',
                  '自博弈如何学出胜负局面的规律'), h=308)

    # 12 bars for stones 1..12, value in [-1, 1]
    ax = Axes(sc, 'ax', x=44, y=44, w=336, h=154,
              xlim=(0.3, 12.7), ylim=(-1.1, 1.1),
              xticks=[], yticks=[-1, 0, 1],
              ylabel=bi('value v', '价值 v'), shown=False)

    y0 = ax.Y(0)
    sc.line('zero', ax.X(0.3), y0, ax.X(12.7), y0, color=GREY, sw=1.2, dash='3 2', o=0)

    # Header badge on top-right
    sc.text('iter-lbl', 376, 30, bi('Iteration 0 (untrained)', '第 0 轮（未训练）'),
            size=13, color=YELLOW, anchor='end', weight=700, o=0)

    bw = 18
    def bar_geom(v):
        yv = ax.Y(v)
        if v >= 0:
            return yv, max(2.0, y0 - yv)
        return y0, max(2.0, yv - y0)

    for s in range(1, 13):
        cx = ax.X(s)
        by, bh = bar_geom(v0[s - 1])
        sc.rect(f'b-{s}', cx - bw / 2, by, bw, bh, fill=BLUE, rx=2, o=0)
        sc.text(f'xl-{s}', cx, ax.Y(-1.1) + 18, str(s),
                size=13, color=RED if s % 3 == 0 else GREY,
                weight=700 if s % 3 == 0 else None, o=0)

    sc.text('x-cap', 212, ax.Y(-1.1) + 36, bi('stones remaining (multiples of 3 lose)', '剩余石子数（3 的倍数必败）'),
            size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 19 + 5,
            bi('Outcomes propagate from small states to larger ones',
               '胜负信号从小局面逐步传递到更大局面'),
            size=13, color=YELLOW, weight=700, o=0)

    def set_bars(vals, hl_set=None):
        s = {}
        for idx, v in enumerate(vals, 1):
            by, bh = bar_geom(v)
            if hl_set and idx in hl_set:
                col = YELLOW
            else:
                col = TEAL if v >= 0 else RED
            s[f'b-{idx}'] = {'o': 1, 'y': by, 'height': bh, 'fill': col}
        return s

    # Step 1: Iteration 0 — random near-zero values, 4 raw wrong moves
    s1 = ax.show(1)
    s1.update({'zero': {'o': 1}, 'iter-lbl': {'o': 1}, 'x-cap': {'o': 1}})
    for s in range(1, 13):
        s1[f'xl-{s}'] = {'o': 1}
        by, bh = bar_geom(v0[s - 1])
        s1[f'b-{s}'] = {'o': 1, 'y': by, 'height': bh, 'fill': YELLOW}
    sc.change(bi(f'Before training (seed 0), value estimates sit near zero and the raw policy gets {w0_raw} states wrong ({w0_sea} with search).',
                 f'训练前（种子 0），12 个局面的估值都在零附近，直接策略错选 {w0_raw} 处（加搜索错 {w0_sea} 处）。'), s1)

    # Step 2: Iteration 20 — 1..11 separate cleanly, 12 still positive (+0.16)
    s2 = set_bars(v20, hl_set={3, 6, 9, 12})
    s2['iter-lbl'] = {'text': bi('Iteration 20', '第 20 轮'), 'fill': YELLOW}
    sc.change(bi(f'By iteration 20, the smaller multiples of 3 have dropped below zero as losing states, but state 12 is still positive ({v20[11]:.2f}).',
                 f'到第 20 轮，较小的几个 3 的倍数已降为负值（必败），但较远的 12 颗仍停在正值（{v20[11]:.2f}）。'), s2)

    # Step 3: Iteration 40 — state 12 flips negative (-0.37)
    s3 = set_bars(v40, hl_set={12})
    s3['iter-lbl'] = {'text': bi('Iteration 40', '第 40 轮'), 'fill': YELLOW}
    sc.change(bi(f'By iteration 40, self-play backs up outcomes to state 12, flipping its value negative ({v40[11]:.2f}).',
                 f'到第 40 轮，自博弈把后继胜负回传到 12 颗，其估值翻负为 {v40[11]:.2f}。'), s3)

    # Step 4: Iteration 60 — all 4 multiples of 3 negative, 0 wrong choices
    s4 = set_bars(v60, hl_set={3, 6, 9, 12})
    s4['iter-lbl'] = {'text': bi('Iteration 60 (0 wrong)', '第 60 轮（0 错选）'), 'fill': YELLOW}
    sc.change(bi(f'By iteration 60, every multiple of 3 is negative (state 12 reaches {v60[11]:.2f}), and both policies make no wrong moves.',
                 f'到第 60 轮，所有 3 的倍数都为负值（12 颗达 {v60[11]:.2f}），直接策略与搜索都不再错选。'), s4)

    # Step 5: Takeaway
    s5 = set_bars(v60)
    s5.update({'iter-lbl': {'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1}})
    sc.change(bi('In this small stone game, repeated search and self-play turn noisy guesses into a clear winning-versus-losing pattern.',
                 '在这个小取石子游戏里，搜索与自博弈反复迭代，把噪声估值变成了清晰的胜负规律。'), s5)

    return sc


for name, fn in [('selfplay-value-wave', scene_selfplay_value_wave)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
