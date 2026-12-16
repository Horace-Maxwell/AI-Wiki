import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('product-experimentation')
d_plain, se_plain = float(ns['d']), float(ns['se'])             # +0.067, 0.0464
d_cuped, se_cuped = float(ns['d2']), float(ns['se2'])           # +0.096, 0.0342
d_bad, se_bad = float(ns['d3']), float(ns['se3'])               # -0.005, 0.0140
true_delta = float(ns['delta'])                                 # +0.103
n_plain = round(float(ns['n_plain']))                           # 32406
n_cuped = round(float(ns['n_cuped']))                           # 17652
var_cut = round((1.0 - (se_cuped / se_plain) ** 2) * 100)       # 45 / 46
gt_pct = float(ns['g_t'].mean()) * 100.0                        # 2.31
gc_pct = float(ns['g_c'].mean()) * 100.0                        # 2.02

lo1, hi1 = d_plain - 1.96 * se_plain, d_plain + 1.96 * se_plain # -0.024, +0.158
lo2, hi2 = d_cuped - 1.96 * se_cuped, d_cuped + 1.96 * se_cuped # +0.029, +0.163
lo3, hi3 = d_bad - 1.96 * se_bad, d_bad + 1.96 * se_bad         # -0.032, +0.023

OUT = R / 'public' / 'anim' / 'product-experimentation'
dims = {}


def scene_cuped_and_guardrail():
    sc = Scene(bi('Cutting A/B noise without biasing the test',
                  '给 A/B 测试降噪，同时避免引入偏差'), h=298)

    # Horizontal axis for 95% confidence intervals of draft lift (-0.06 to +0.20)
    gx, gw, vmin, vmax = 148, 224, -0.06, 0.20

    def X(v):
        return gx + (v - vmin) / (vmax - vmin) * gw

    sc.line('zero-ln', X(0.0), 30, X(0.0), 156, color=GREY, width=1.5, dash='3 2', o=0)
    sc.text('zero-lbl', X(0.0), 21, '0', size=13, color=GREY, weight=700, o=0)

    sc.line('true-ln', X(true_delta), 30, X(true_delta), 156, color=TEAL, width=1.4, dash='4 3', o=0)
    sc.text('true-lbl', X(true_delta) + 4, 21, bi('True +0.103', '真值 +0.103'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    rows = [
        ('plain', bi('Plain A/B', '未调整差值'), lo1, d_plain, hi1, BLUE),
        ('cuped', bi('Pre-test adj.', '实验前数据调整'), lo2, d_cuped, hi2, TEAL),
        ('bad', bi('In-test adj.', '实验期数据调整'), lo3, d_bad, hi3, RED),
    ]
    for i, (key, lbl, lo, mid, hi, col) in enumerate(rows):
        ry = 52 + i * 42
        sc.text(f'rl-{key}', 18, ry + 5, lbl, size=13, color=WHITE, anchor='start', o=0)
        sc.rect(f'rb-{key}', X(lo), ry - 6, X(hi) - X(lo), 12, fill=col, rx=3, o=0)
        sc.circle(f'rc-{key}', X(mid), ry, 4.5, fill=WHITE, o=0)

    # Sample-size / guardrail status rows below
    sc.text('sz-txt', 18, 188,
            bi(f'Users/group for 80% power: {n_plain:,} → {n_cuped:,}',
               f'80% 把握所需每组人数：{n_plain:,} → {n_cuped:,}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    sc.text('gr-txt', 18, 216,
            bi(f'Guardrail (wrong suggestions): {gc_pct:.2f}% → {gt_pct:.2f}%',
               f'护栏指标（报错建议率）：{gc_pct:.2f}% → {gt_pct:.2f}%'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 244, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 17 + 5,
            bi('Adjust only with pre-test data; watch guardrails',
               '只用实验前数据降噪，并同时盯紧护栏指标'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Plain A/B interval [-0.024, +0.158] crosses 0
    sc.step(bi(f'In this made-up test, 20,000 users per group are too few: the range of likely gains includes zero, so the true +{true_delta:.3f} is not confirmed.',
               f'在这个虚构的测试里，每组 20,000 人不够：可能的提升范围包含 0，所以没能确认真实的 +{true_delta:.3f}。'),
            zero__ln={'o': 1}, zero__lbl={'o': 1},
            true__ln={'o': 1}, true__lbl={'o': 1},
            rl__plain={'o': 1, 'fill': YELLOW},
            rb__plain={'o': 1, 'fill': YELLOW},
            rc__plain={'o': 1})

    # Step 2: Pre-test adjustment (CUPED) shrinks interval to [+0.029, +0.163] & halves required sample
    sc.step(bi(f'Using the drafts each user wrote from before the test narrows the range above zero. Users needed per group fall from {n_plain:,} to {n_cuped:,}.',
               f'用每个人实验前写的草稿数来调整，范围收窄到 0 以上。每组需要的人数从 {n_plain:,} 降到 {n_cuped:,}。'),
            rl__plain={'fill': WHITE}, rb__plain={'fill': BLUE},
            rl__cuped={'o': 1, 'fill': YELLOW},
            rb__cuped={'o': 1, 'fill': YELLOW},
            rc__cuped={'o': 1},
            sz__txt={'o': 1, 'fill': YELLOW})

    # Step 3: Adjusting by an in-test metric ("drafts started") erases the effect (-0.005)
    sc.step(bi(f'Adjusting by drafts started during the test is a mistake: the feature also changes them, so the gain is subtracted away ({d_bad:+.3f}).',
               f'用测试期间开始的草稿数来调整是错的：新功能也会影响它，真实提升被一并减掉了（只剩 {d_bad:+.3f}）。'),
            rl__cuped={'fill': WHITE}, rb__cuped={'fill': TEAL},
            sz__txt={'fill': TEAL},
            rl__bad={'o': 1, 'fill': YELLOW},
            rb__bad={'o': 1, 'fill': YELLOW},
            rc__bad={'o': 1})

    # Step 4: Guardrail check (wrong-suggestion reports 2.02% -> 2.31%)
    sc.step(bi(f'A side check must not get worse: wrong-suggestion reports rose from {gc_pct:.2f}% to {gt_pct:.2f}% in this test, a cost of the gain.',
               f'有一项旁证指标不能变差：这次测试里，错误建议的比例从 {gc_pct:.2f}% 升到 {gt_pct:.2f}%，这是提升付出的代价。'),
            rl__bad={'fill': WHITE}, rb__bad={'fill': RED},
            gr__txt={'o': 1, 'fill': YELLOW})

    # Step 5: Takeaway
    sc.step(bi('In this made-up test, adjusting with pre-test data helped, adjusting with in-test data hurt, and a side check showed a cost.',
               '在这个虚构的测试里，用实验前的数据调整有帮助，用实验期间的数据调整有害，旁证指标还显示出一项代价。'),
            gr__txt={'fill': RED},
            bar={'o': 1}, bt={'o': 1})

    return sc


dims['cuped-and-guardrail'] = scene_cuped_and_guardrail().write(OUT, 'cuped-and-guardrail')
print(json.dumps(dims))
