import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ranking-metrics')
n_cat = int(ns['n'])
m_samp = int(ns['m'])
recs = ns['recommenders']
recall10 = ns['recall10']
expected_sampled = ns['expected_sampled']

r_steady = recs['steady']
r_hitmiss = recs['hit-or-miss']
steady_rank = int(r_steady[0])
top_k = 10

ex_st = sum(map(recall10, r_steady)) / len(r_steady)
ex_hm = sum(map(recall10, r_hitmiss)) / len(r_hitmiss)
sa_st = expected_sampled(r_steady, n_cat, m_samp, recall10)
sa_hm = expected_sampled(r_hitmiss, n_cat, m_samp, recall10)
co_st = expected_sampled(r_steady, n_cat, m_samp, recall10, corrected=True)

assert round(ex_st, 3) == 0.000 and round(ex_hm, 3) == 0.400
assert round(sa_st, 3) == 1.000 and round(sa_hm, 3) == 0.400
assert round(co_st, 3) == 0.679

OUT = R / 'public' / 'anim' / 'ranking-metrics'
dims = {}


def scene_sampled_ranking_reversal():
    sc = Scene(bi('How a 99-item shortcut flips the winner',
                  '抽 99 个候选项如何把胜者排反'), h=292)

    # Top: True ranks along the 10,000-item catalogue
    sc.rect('top10-z', 24, 28, 72, 36, fill='#173337', stroke=TEAL, sw=1.4, rx=5, o=0)
    sc.text('top10-t', 60, 51, bi('Top 10 ✓', '前 10 名 ✓'), size=13, color=TEAL, weight=700, o=0)

    sc.rect('mid-z', 106, 28, 128, 36, fill='#281c28', stroke=RED, sw=1.4, rx=5, o=0)
    sc.text('mid-t', 170, 51, bi(f'Steady: rank {steady_rank}', f'稳定型：第 {steady_rank} 名'),
            size=13, color=RED, weight=700, o=0)

    sc.rect('tail-z', 244, 28, 132, 36, fill='#162136', stroke=DIM, sw=1.2, rx=5, o=0)
    sc.text('tail-t', 310, 51, bi('Ranks 41..10000', '第 41..10000 名'),
            size=13, color=GREY, o=0)

    # Bottom slope comparison: Full 10,000 items (x=104) vs 99 random decoys (x=256)
    x_ax, x_full, x_samp, x_end = 54, 104, 256, 280
    y_top, y_bot = 92, 210

    def Y(v):
        return y_bot - v * (y_bot - y_top)

    sc.line('y-ax', x_ax, y_top, x_ax, y_bot, color=GREY, sw=1.4, o=0)
    sc.line('x-ax', x_ax, y_bot, x_end, y_bot, color=GREY, sw=1.4, o=0)
    for tv, lab in [(1.0, '1.0'), (0.5, '0.5'), (0.0, '0.0')]:
        sc.text(f'yt-{lab}', x_ax - 7, Y(tv) + 4, lab, size=13, color=GREY, anchor='end', o=0)

    sc.text('xl-full', x_full, 228, bi('All 10000', '全目录 10000'), size=13, color=GREY, weight=600, o=0)
    sc.text('xl-samp', x_samp, 228, bi('99 decoys', '仅抽 99 个'), size=13, color=GREY, weight=600, o=0)

    # Lines
    sc.line('ln-hm', x_full, Y(ex_hm), x_samp, Y(sa_hm), color=TEAL, sw=2.5, o=0)
    sc.line('ln-st', x_full, Y(ex_st), x_samp, Y(sa_st), color=RED, sw=2.5, o=0)

    # Dots
    sc.circle('p-hm-f', x_full, Y(ex_hm), 5.0, fill=TEAL, o=0)
    sc.circle('p-st-f', x_full, Y(ex_st), 5.0, fill=RED, o=0)
    sc.circle('p-hm-s', x_samp, Y(sa_hm), 5.0, fill=TEAL, o=0)
    sc.circle('p-st-s', x_samp, Y(sa_st), 5.0, fill=RED, o=0)
    sc.circle('p-co-s', x_samp, Y(co_st), 4.6, fill=PURPLE, o=0)

    # Labels away from lines and dots
    sc.text('lbl-hm-f', x_full, Y(ex_hm) - 11, f'{ex_hm:.2f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('lbl-st-f', x_full - 9, Y(ex_st) - 6, f'{ex_st:.2f}', size=13, color=RED, anchor='end', weight=700, o=0)

    sc.text('lbl-st-s', 270, Y(sa_st) + 5,
            bi(f'Steady {sa_st:.2f} ✗', f'稳定型 {sa_st:.2f} ✗'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('lbl-co-s', 270, Y(co_st) + 5,
            bi(f'Rescaled {co_st:.2f}', f'校正后 {co_st:.2f}'),
            size=13, color=PURPLE, anchor='start', weight=600, o=0)
    sc.text('lbl-hm-s', 270, Y(sa_hm) + 5,
            bi(f'Hit/miss {sa_hm:.2f} ✓', f'波动型 {sa_hm:.2f} ✓'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 18, 244, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 17 + 5,
            bi('Rank the full catalogue, not a tiny sample',
               '在完整目录上测头部排名，别只抽几十个凑数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Catalogue positions — Steady sits at rank 40 (outside Top 10)
    sc.change(bi(f'In this toy catalogue of {n_cat} items, the steady recommender puts every wanted item at rank {steady_rank}—never inside the top {top_k}.',
                 f'在这个玩具目录（{n_cat} 件物品）里，“稳定型”把目标物品都排在第 {steady_rank} 名——从未进过前 {top_k}。'), {
        'top10-z': {'o': 1}, 'top10-t': {'o': 1},
        'mid-z': {'o': 1, 'stroke': YELLOW}, 'mid-t': {'o': 1, 'fill': YELLOW},
        'tail-z': {'o': 1}, 'tail-t': {'o': 1},
    })

    # Step 2: Exact Top-10 hit rate on all 10,000 items (Hit-or-miss 0.40 beats Steady 0.00)
    sc.change(bi(f'On the full catalogue, hit-or-miss reaches the top {top_k} for two of five users ({ex_hm:.2f}), beating steady ({ex_st:.2f}).',
                 f'在完整目录上，“波动型”有五分之二进入前 {top_k}（{ex_hm:.2f}），胜过“稳定型”的 {ex_st:.2f}。'), {
        'mid-z': {'stroke': RED}, 'mid-t': {'fill': RED},
        'y-ax': {'o': 1}, 'x-ax': {'o': 1},
        'yt-1.0': {'o': 1}, 'yt-0.5': {'o': 1}, 'yt-0.0': {'o': 1},
        'xl-full': {'o': 1}, 'xl-samp': {'o': 1},
        'p-hm-f': {'o': 1, 'fill': YELLOW}, 'lbl-hm-f': {'o': 1, 'fill': YELLOW},
        'p-st-f': {'o': 1}, 'lbl-st-f': {'o': 1},
    })

    # Step 3: Shortcut with 99 random decoys flips the winner (Steady shoots to 1.00!)
    sc.change(bi(f'Against only {m_samp} random decoys, steady’s expected score jumps to {sa_st:.2f} and steals first place.',
                 f'若只和 {m_samp} 个随机陪跑项比，第 {steady_rank} 名几乎总能挤进前十，“稳定型”的期望得分虚高到 {sa_st:.2f}，反夺第一。'), {
        'p-hm-f': {'fill': TEAL}, 'lbl-hm-f': {'fill': TEAL},
        'ln-hm': {'o': 1}, 'p-hm-s': {'o': 1}, 'lbl-hm-s': {'o': 1},
        'ln-st': {'o': 1, 'stroke': YELLOW},
        'p-st-s': {'o': 1, 'fill': YELLOW},
        'lbl-st-s': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Even rank rescaling (0.68) still leaves Steady falsely ahead of 0.40
    sc.change(bi(f'Rescaling the sampled rank lowers steady to {co_st:.2f}, yet still leaves the two recommenders in the wrong order.',
                 f'就算按目录比例放大抽样名次，“稳定型”降到 {co_st:.2f}，两者的优劣顺序依然是反的。'), {
        'ln-st': {'stroke': RED}, 'p-st-s': {'fill': RED}, 'lbl-st-s': {'fill': RED},
        'p-co-s': {'o': 1, 'fill': YELLOW},
        'lbl-co-s': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy, scoring against a small random sample reversed the winner; use the full catalogue whenever you can.',
                 '在这个玩具例子里，只和小随机样本比会把胜负颠倒；只要算力允许，就用完整目录评测。'), {
        'p-co-s': {'fill': PURPLE}, 'lbl-co-s': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, make_sc in [('sampled-ranking-reversal', scene_sampled_ranking_reversal)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
