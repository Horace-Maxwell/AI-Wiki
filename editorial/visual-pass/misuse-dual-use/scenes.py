import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('misuse-dual-use')
N = int(ns['N'])
DEF = float(ns['DEF'])
harm = ns['harm']
with_uplift = ns['with_uplift']
access = ns['access']
cases = ns['cases']

g_no = float(access['no model'])
g_cl = float(access['closed model (API)'])
g_op = float(access['open weights'])

pk = [float(v) for v in cases['know-how is the bottleneck']]
pm = [float(v) for v in cases['means are the bottleneck']]

pk_cl = [float(with_uplift(pk[0], g_cl)), pk[1], pk[2]]
pk_op = [float(with_uplift(pk[0], g_op)), pk[1], pk[2]]
pm_cl = [float(with_uplift(pm[0], g_cl)), pm[1], pm[2]]
pm_op = [float(with_uplift(pm[0], g_op)), pm[1], pm[2]]

h_k0 = float(harm(N, np.array(pk), DEF))
h_kc = float(harm(N, np.array(pk_cl), DEF))
h_ko = float(harm(N, np.array(pk_op), DEF))

h_m0 = float(harm(N, np.array(pm), DEF))
h_mc = float(harm(N, np.array(pm_cl), DEF))
h_mo = float(harm(N, np.array(pm_op), DEF))

dk_no = h_ko - h_k0
dk_cl = h_ko - h_kc
dm_cl = h_mo - h_mc

assert round(h_ko, 2) == 31.40 and round(dk_cl, 2) == 14.70 and round(dm_cl, 2) == 0.36

OUT = R / 'public' / 'anim' / 'misuse-dual-use'
dims = {}


def gate_yh(yc, prob, max_h=46.0):
    h = max(3.0, max_h * float(prob))
    return yc - h / 2.0, h


def scene_bottlenecks_and_marginal_risk():
    sc = Scene(bi('Why bottlenecks shape extra misuse risk',
                  '为什么瓶颈位置决定边际滥用风险'), h=296)

    # Column headers (y = 18)
    gxs = [34, 84, 134]
    sc.text('hd-g0', 42, 18, bi('Know', '知识'), size=13, fill=GREY, weight=600, o=0)
    sc.text('hd-g1', 92, 18, bi('Means', '手段'), size=13, fill=GREY, weight=600, o=0)
    sc.text('hd-g2', 142, 18, bi('Act', '行动'), size=13, fill=GREY, weight=600, o=0)
    sc.text('hd-hm', 252, 18, bi('Yearly harm', '年期望危害'), size=13, fill=GREY, weight=600, o=0)

    bx0, bw = 176.0, 152.0
    scale = bw / 35.0

    # Row 1: Know-how is the bottleneck (yc = 80)
    yc1 = 80.0
    sc.text('r1-hd', 18, 44, bi('1. Know-how tight', '1. 知识是瓶颈'),
            size=13, fill=WHITE, anchor='start', weight=700, o=0)
    for k, pval in enumerate(pk):
        sc.rect(f'g1-bg-{k}', gxs[k], yc1 - 23, 16, 46, fill='#172136', stroke=DIM, sw=1.1, rx=3, o=0)
        gy, gh = gate_yh(yc1, pval)
        sc.rect(f'g1-op-{k}', gxs[k], gy, 16, gh, fill=BLUE if k > 0 else RED, rx=2, o=0)

    sc.rect('b1-bg', bx0, yc1 - 10, bw, 20, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('b1-base', bx0, yc1 - 10, scale * h_k0, 20, fill=BLUE, rx=3, o=0)
    sc.rect('b1-ext', bx0 + scale * h_kc, yc1 - 10, 0, 20, fill=RED, rx=3, o=0)
    sc.text('b1-val', bx0 + bw + 8, yc1 + 5, f'{h_k0:.2f}',
            size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.text('b1-del', bx0 + scale * (h_kc + h_ko) / 2, yc1 - 16,
            f'+{dk_cl:.2f}', size=13, fill=YELLOW, weight=700, o=0)

    # Row 2: Means are the bottleneck (yc = 182)
    yc2 = 182.0
    sc.text('r2-hd', 18, 146, bi('2. Means tight', '2. 手段是瓶颈'),
            size=13, fill=WHITE, anchor='start', weight=700, o=0)
    for k, pval in enumerate(pm):
        sc.rect(f'g2-bg-{k}', gxs[k], yc2 - 23, 16, 46, fill='#172136', stroke=DIM, sw=1.1, rx=3, o=0)
        gy, gh = gate_yh(yc2, pval)
        sc.rect(f'g2-op-{k}', gxs[k], gy, 16, gh, fill=RED if k == 1 else BLUE, rx=2, o=0)

    sc.rect('b2-bg', bx0, yc2 - 10, bw, 20, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('b2-base', bx0, yc2 - 10, scale * h_m0, 20, fill=BLUE, rx=3, o=0)
    sc.rect('b2-ext', bx0 + scale * h_mc, yc2 - 10, 0, 20, fill=RED, rx=3, o=0)
    sc.text('b2-val', bx0 + bw + 8, yc2 + 5, f'{h_m0:.2f}',
            size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.text('b2-del', bx0 + 36, yc2 - 16,
            f'+{dm_cl:.2f}', size=13, fill=YELLOW, weight=700, o=0)

    # Bottom takeaway banner
    sc.rect('take-bg', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 250 + 17 + 5,
            bi('Measure extra harm beyond existing tools',
               '对照既有工具算新增风险，并看清瓶颈位置'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Baseline without a model (2.00 vs 1.60)
    s1 = {
        'hd-g0': {'o': 1}, 'hd-g1': {'o': 1}, 'hd-g2': {'o': 1}, 'hd-hm': {'o': 1},
        'r1-hd': {'o': 1}, 'r2-hd': {'o': 1},
        'b1-bg': {'o': 1}, 'b1-base': {'o': 1, 'fill': YELLOW}, 'b1-val': {'o': 1, 'fill': YELLOW},
        'b2-bg': {'o': 1}, 'b2-base': {'o': 1, 'fill': YELLOW}, 'b2-val': {'o': 1, 'fill': YELLOW},
    }
    for k in range(3):
        s1[f'g1-bg-{k}'] = {'o': 1}
        s1[f'g1-op-{k}'] = {'o': 1}
        s1[f'g2-bg-{k}'] = {'o': 1}
        s1[f'g2-op-{k}'] = {'o': 1}
    sc.change(bi(f'In this synthetic toy pathway, harm needs know-how, means and action. Without a model, yearly harm is {h_k0:.2f} or {h_m0:.2f}.',
                 f'在这个合成玩具路径例子中，危害需跨过知识、手段和行动三关。无模型时年危害为 {h_k0:.2f} 或 {h_m0:.2f}。'), s1)

    # Step 2: Closed API boosts know-how by 0.15 -> 16.70 vs 1.96
    gy1_c, gh1_c = gate_yh(yc1, pk_cl[0])
    gy2_c, gh2_c = gate_yh(yc2, pm_cl[0])
    sc.change(bi(f'A closed model boosts know-how by {g_cl:.2f}: harm jumps to {h_kc:.2f} where know-how was tight, but only {h_mc:.2f} where means block it.',
                 f'封闭模型把知识关提升 {g_cl:.2f}：知识受限时危害升至 {h_kc:.2f}，手段受限时仅升至 {h_mc:.2f}。'), {
        'g1-op-0': {'y': gy1_c, 'height': gh1_c, 'fill': YELLOW},
        'g2-op-0': {'y': gy2_c, 'height': gh2_c, 'fill': YELLOW},
        'b1-base': {'width': scale * h_kc, 'fill': YELLOW},
        'b1-val': {'text': f'{h_kc:.2f}', 'fill': YELLOW},
        'b2-base': {'width': scale * h_mc, 'fill': YELLOW},
        'b2-val': {'text': f'{h_mc:.2f}', 'fill': YELLOW},
    })

    # Step 3: Open weights boost know-how by 0.30 -> 31.40 vs 2.32
    gy1_o, gh1_o = gate_yh(yc1, pk_op[0])
    gy2_o, gh2_o = gate_yh(yc2, pm_op[0])
    sc.change(bi(f'Open weights boost know-how by {g_op:.2f}, pushing harm to {h_ko:.2f} in the top pathway while the bottom one stays at {h_mo:.2f}.',
                 f'开放权重把知识关提升 {g_op:.2f}，上方路径危害升至 {h_ko:.2f}，下方仍被手段卡在 {h_mo:.2f}。'), {
        'g1-op-0': {'y': gy1_o, 'height': gh1_o, 'fill': YELLOW},
        'g2-op-0': {'y': gy2_o, 'height': gh2_o, 'fill': YELLOW},
        'b1-base': {'fill': BLUE},
        'b2-base': {'fill': BLUE},
        'b1-ext': {'o': 1, 'width': scale * dk_cl, 'fill': YELLOW},
        'b2-ext': {'o': 1, 'width': max(2.0, scale * dm_cl), 'fill': YELLOW},
        'b1-val': {'text': f'{h_ko:.2f}', 'fill': YELLOW},
        'b2-val': {'text': f'{h_mo:.2f}', 'fill': YELLOW},
    })

    # Step 4: Marginal risk relative to closed model (+14.70 vs +0.36)
    sc.change(bi(f'Compared with the closed model rather than no model, open weights add +{dk_cl:.2f} extra harm on top (instead of +{dk_no:.2f}) and +{dm_cl:.2f} below.',
                 f'若以封闭模型而非无模型为参照，开放权重在上方只多增 +{dk_cl:.2f}（而非 +{dk_no:.2f}），下方仅 +{dm_cl:.2f}。'), {
        'g1-op-0': {'fill': TEAL},
        'g2-op-0': {'fill': TEAL},
        'b1-val': {'fill': WHITE},
        'b2-val': {'fill': WHITE},
        'b1-del': {'o': 1, 'fill': YELLOW},
        'b2-del': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Misuse risk is not just what a model knows: measure the extra harm beyond existing tools and check where real-world bottlenecks sit.',
                 '评估滥用风险不能只看模型懂什么：要对比既有工具算新增风险，并看清现实瓶颈在哪一步。'), {
        'b1-ext': {'fill': RED},
        'b2-ext': {'fill': RED},
        'b1-del': {'fill': RED},
        'b2-del': {'fill': TEAL},
        'take-bg': {'o': 1},
        'take-txt': {'o': 1},
    })

    return sc


dims['bottlenecks-and-marginal-risk'] = scene_bottlenecks_and_marginal_risk().write(OUT, 'bottlenecks-and-marginal-risk')
print(json.dumps(dims))
