import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('kv-cache')
x, w = ns['setup']()
dense = ns['full'](x, w)
cached, stores = ns['incremental'](x, w)
L = len(w)
T = len(x)
recomp_cum = [L * t * (t + 1) // 2 for t in range(1, T + 1)]
cache_cum = [L * t for t in range(1, T + 1)]
max_err = float(abs(dense - cached).max())

OUT = R / 'public' / 'anim' / 'kv-cache'
dims = {}


def scene_projections_recompute_vs_cache():
    sc = Scene(bi('How caching cuts repeated projections',
                  '缓存如何省去重复的前缀投影'), h=306)

    # Left panel: Recompute full prefix (triangular grid of tokens 1..6)
    # Right panel: KV cache (reused teal prefix + 1 new yellow/blue cell per step)
    sc.text('hdr-l', 105, 24, bi('Recompute prefix', '每次重算前缀'), size=13, color=RED, weight=700, o=0)
    sc.text('hdr-r', 298, 24, bi('With KV cache', '使用 KV 缓存'), size=13, color=TEAL, weight=700, o=0)

    # Row labels: step 1..6
    cell_w, cell_h = 22, 18
    gap_x, gap_y = 4, 6
    x0_l, x0_r = 38, 224
    y0 = 42

    for t in range(T):
        ry = y0 + t * (cell_h + gap_y)
        sc.text(f'row-{t}', 18, ry + 13, f't={t + 1}', size=13, color=GREY, anchor='start', o=0)
        for j in range(t + 1):
            # Left: every cell in row t is newly projected (recomputed)
            sc.rect(f'lc-{t}-{j}', x0_l + j * (cell_w + gap_x), ry, cell_w, cell_h,
                    fill=RED, rx=3, o=0)
            # Right: j < t is cached (reused), j == t is newly projected
            sc.rect(f'rc-{t}-{j}', x0_r + j * (cell_w + gap_x), ry, cell_w, cell_h,
                    fill=BLUE if j == t else TEAL, fill_opacity=1.0 if j == t else 0.45,
                    stroke=TEAL if j < t else 'none', sw=1.0, rx=3, o=0)

    # Totals below each panel
    sc.text('tot-l', 105, 210, bi(f'total: {recomp_cum[0]}', f'累计：{recomp_cum[0]}'), size=13, color=RED, weight=700, o=0)
    sc.text('tot-r', 298, 210, bi(f'total: {cache_cum[0]}', f'累计：{cache_cum[0]}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 244, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 19 + 5,
            bi(f'2 layers, 6 tokens: {recomp_cum[-1]} projections vs {cache_cum[-1]}',
               f'2 层 6 词元：重算 {recomp_cum[-1]} 次投影，缓存仅 {cache_cum[-1]} 次'),
            size=13, color=YELLOW, weight=700, o=0)

    def reveal_rows(start_t, end_t, highlight_t):
        s = {}
        for t in range(start_t, end_t + 1):
            s[f'row-{t}'] = {'o': 1}
            for j in range(t + 1):
                is_hl = (t == highlight_t)
                s[f'lc-{t}-{j}'] = {'o': 1, 'fill': YELLOW if is_hl else RED}
                if j == t:
                    s[f'rc-{t}-{j}'] = {'o': 1, 'fill': YELLOW if is_hl else BLUE}
                else:
                    s[f'rc-{t}-{j}'] = {'o': 1, 'fill': TEAL, 'fill_opacity': 0.45}
        return s

    # Step 1: Token 1 arrives
    s1 = {'hdr-l': {'o': 1}, 'hdr-r': {'o': 1},
          'tot-l': {'o': 1, 'fill': YELLOW}, 'tot-r': {'o': 1, 'fill': YELLOW}}
    s1.update(reveal_rows(0, 0, 0))
    sc.change(bi(f'In our {L}-layer example, token 1 needs {recomp_cum[0]} projections either way.',
                 f'在本篇这个 {L} 层例子里，第 1 个词元到达时，两种做法都要做 {recomp_cum[0]} 次投影。'), s1)

    # Step 2: Token 2 arrives
    s2 = {'lc-0-0': {'fill': RED}, 'rc-0-0': {'fill': BLUE},
          'tot-l': {'text': bi(f'total: {recomp_cum[1]}', f'累计：{recomp_cum[1]}'), 'fill': YELLOW},
          'tot-r': {'text': bi(f'total: {cache_cum[1]}', f'累计：{cache_cum[1]}'), 'fill': YELLOW}}
    s2.update(reveal_rows(1, 1, 1))
    sc.change(bi(f'At step 2, recomputing redoes earlier tokens (total {recomp_cum[1]}); caching reuses them and projects only the new one (total {cache_cum[1]}).',
                 f'第 2 步时，重算会把旧词元再算一遍（累计 {recomp_cum[1]}）；缓存直接复用旧键值（累计 {cache_cum[1]}）。'), s2)

    # Step 3: Tokens 3 and 4 arrive
    s3 = {'lc-1-0': {'fill': RED}, 'lc-1-1': {'fill': RED}, 'rc-1-1': {'fill': BLUE},
          'tot-l': {'text': bi(f'total: {recomp_cum[3]}', f'累计：{recomp_cum[3]}'), 'fill': YELLOW},
          'tot-r': {'text': bi(f'total: {cache_cum[3]}', f'累计：{cache_cum[3]}'), 'fill': YELLOW}}
    s3.update(reveal_rows(2, 3, 3))
    sc.change(bi(f'By token 4, recomputing piles up {recomp_cum[3]} projected pairs, while caching has done {cache_cum[3]} (one new token per step).',
                 f'到第 4 个词元时，重算已累积 {recomp_cum[3]} 次投影，缓存只需 {cache_cum[3]} 次，每步只算新词元。'), s3)

    # Step 4: Tokens 5 and 6 arrive -> 42 vs 12
    s4 = {f'lc-3-{j}': {'fill': RED} for j in range(4)}
    s4['rc-3-3'] = {'fill': BLUE}
    s4.update(reveal_rows(4, 5, 5))
    s4['tot-l'] = {'text': bi(f'total: {recomp_cum[5]}', f'累计：{recomp_cum[5]}'), 'fill': YELLOW}
    s4['tot-r'] = {'text': bi(f'total: {cache_cum[5]}', f'累计：{cache_cum[5]}'), 'fill': YELLOW}
    sc.change(bi(f'At token {T}, recomputing reaches {recomp_cum[5]} pairs versus {cache_cum[5]} cached, with outputs matching within floating-point rounding.',
                 f'到第 {T} 个词元时，重算达 {recomp_cum[5]} 次而缓存仅 {cache_cum[5]} 次，且输出在浮点误差内一致。'), s4)

    # Step 5: Takeaway
    s5 = {f'lc-5-{j}': {'fill': RED} for j in range(6)}
    s5.update({'rc-5-5': {'fill': BLUE}, 'tot-l': {'fill': RED}, 'tot-r': {'fill': TEAL},
               'bar': {'o': 1}, 'bt': {'o': 1}})
    sc.change(bi('In this small example, caching avoids redoing old projections, though each new query still attends to all stored keys.',
                 '在这个小例子里，缓存省去重复投影，但每个新查询仍要与全部已存键比较。'), s5)

    return sc


for name, fn in [('projections-recompute-vs-cache', scene_projections_recompute_vs_cache)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
