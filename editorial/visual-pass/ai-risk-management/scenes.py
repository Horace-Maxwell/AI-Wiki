import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ai-risk-management')
RISKS = ns['RISKS']
YEARS = ns['YEARS']
eal = ns['eal']

# Replay the exact Monte Carlo draws with the article's seed (19)
rng_sim = np.random.default_rng(19)


def sim_losses(after_treatment):
    total = np.zeros(YEARS)
    for r in RISKS:
        lam = r[8] if after_treatment else r[7]
        med = r[10] if after_treatment else r[9]
        lam_year = rng_sim.gamma(4.0, lam / 4.0, YEARS)
        n = rng_sim.poisson(lam_year)
        losses = rng_sim.lognormal(np.log(med), r[11], n.sum())
        year_of = np.repeat(np.arange(YEARS), n)
        np.add.at(total, year_of, losses)
    return total


t_bef = sim_losses(False)
t_aft = sim_losses(True)

r2 = RISKS[1]   # Data leak: L=2, I=5, score=10, EAL=92.4
r9 = RISKS[8]   # Minor formatting: L=5, I=2, score=10, EAL=9.1

L_r2, I_r2 = r2[2], r2[3]
L_r9, I_r9 = r9[2], r9[3]
sc_r2 = L_r2 * I_r2                                     # 10
sc_r9 = L_r9 * I_r9                                     # 10
eal_r2 = float(eal(r2[7], r2[9], r2[11]))               # 92.4
eal_r9 = float(eal(r9[7], r9[9], r9[11]))               # 9.1

sum_bef = sum(r[2] * r[3] for r in RISKS)               # 84
sum_aft = sum(r[5] * r[6] for r in RISKS)               # 53

mean_bef = float(t_bef.mean())                          # 331.2
p99_bef = float(np.percentile(t_bef, 99))               # 1744.4
mean_aft = float(t_aft.mean())                          # 134.2
p99_aft = float(np.percentile(t_aft, 99))               # 848.5

mean_bef_r = round(mean_bef)
p99_bef_r = round(p99_bef)
mean_aft_r = round(mean_aft)
p99_aft_r = round(p99_aft)

OUT = R / 'public' / 'anim' / 'ai-risk-management'
dims = {}


def scene_ordinal_scores_vs_expected_loss():
    sc = Scene(bi('Why equal risk scores hide unequal losses',
                  '为什么相同的风险评分会掩盖损失差距'), h=304)

    _nums = (L_r2, I_r2, L_r9, I_r9, sc_r2, sc_r9, eal_r2, eal_r9,
             sum_bef, sum_aft, mean_bef, p99_bef, mean_aft, p99_aft,
             mean_bef_r, p99_bef_r, mean_aft_r, p99_aft_r, YEARS)

    bx = 18
    bw1 = 244
    w_sc10 = bw1 * (sc_r2 / 25.0)
    w_eal2 = bw1 * (eal_r2 / 100.0)
    w_eal9 = bw1 * (eal_r9 / 100.0)

    # Panel 1: Equal score (10) vs expected annual loss (k USD/yr)
    sc.text('p1-h', 18, 22,
            bi(f'Tied at score {sc_r2}, opposite expected losses',
               f'同得 {sc_r2} 分，年期望损失相差十倍'),
            size=13, color=GREY, anchor='start', weight=700, o=0)

    # Row R2: Data leak (2 x 5 = 10)
    sc.text('r2-lbl', 18, 44,
            bi(f'Data leak ({L_r2}×{I_r2} = {sc_r2})',
               f'数据泄露（{L_r2}×{I_r2} = {sc_r2} 分）'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)
    sc.rect('r2-trk', bx, 51, bw1, 16, fill='#172033', rx=3, o=0)
    sc.rect('r2-bar', bx, 51, w_sc10, 16, fill=YELLOW, rx=3, o=0)
    sc.text('r2-val', bx + bw1 + 8, 64,
            bi(f'Score {sc_r2}', f'评分 {sc_r2}'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Row R9: Minor formatting errors (5 x 2 = 10)
    sc.text('r9-lbl', 18, 88,
            bi(f'Format errors ({L_r9}×{I_r9} = {sc_r9})',
               f'格式小错（{L_r9}×{I_r9} = {sc_r9} 分）'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)
    sc.rect('r9-trk', bx, 95, bw1, 16, fill='#172033', rx=3, o=0)
    sc.rect('r9-bar', bx, 95, w_sc10, 16, fill=YELLOW, rx=3, o=0)
    sc.text('r9-val', bx + bw1 + 8, 108,
            bi(f'Score {sc_r9}', f'评分 {sc_r9}'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    sc.line('sep', 18, 126, 382, 126, color=DIM, sw=1, o=0)

    # Panel 2: All 9 chatbot risks — mean annual loss (solid) vs 99th-percentile bad year (outline)
    bw2 = 212
    scale_max = 1800.0
    w_m_bef = bw2 * (mean_bef / scale_max)
    w_p_bef = bw2 * (p99_bef / scale_max)
    w_m_aft = bw2 * (mean_aft / scale_max)
    w_p_aft = bw2 * (p99_aft / scale_max)

    sc.text('p2-h', 18, 146,
            bi('All risks: average year vs very bad year',
               '全部风险：平均年份（实心）与极坏年份（外框）'),
            size=13, color=GREY, anchor='start', weight=700, o=0)

    # Before treatment
    sc.text('bef-lbl', 18, 168,
            bi(f'Before treatment (score sum {sum_bef})',
               f'处置前（评分总和 {sum_bef}）'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)
    sc.rect('bef-tail', bx, 175, w_p_bef, 16,
            fill='#2b1d28', stroke=YELLOW, sw=1.4, rx=3, o=0)
    sc.rect('bef-mean', bx, 175, w_m_bef, 16, fill=RED, rx=3, o=0)
    sc.text('bef-val', bx + bw2 + 8, 188,
            bi(f'avg {mean_bef_r}k / bad {p99_bef_r:,}k',
               f'平均 {mean_bef_r}k / 极坏 {p99_bef_r:,}k'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # After treatment
    sc.text('aft-lbl', 18, 214,
            bi(f'After treatment (score sum {sum_aft})',
               f'处置后（评分总和 {sum_aft}）'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)
    sc.rect('aft-tail', bx, 221, w_p_aft, 16,
            fill='#132a28', stroke=YELLOW, sw=1.4, rx=3, o=0)
    sc.rect('aft-mean', bx, 221, w_m_aft, 16, fill=TEAL, rx=3, o=0)
    sc.text('aft-val', bx + bw2 + 8, 234,
            bi(f'avg {mean_aft_r}k / bad {p99_aft_r}k',
               f'平均 {mean_aft_r}k / 极坏 {p99_aft_r}k'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 258, 368, 32, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 258 + 16 + 5,
            bi('Sort with scores, decide with likely cost',
               '用评分排序，用可能的损失做决定'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Equal ordinal scores (10 and 10)
    sc.step(bi(f'In this synthetic example, a rare data leak and frequent format errors both get the same score, {sc_r2}.',
               f'在这个合成例子里，罕见的数据泄露和常见的格式小错得分一样，都是 {sc_r2} 分。'),
            p1__h={'o': 1},
            r2__lbl={'o': 1}, r2__trk={'o': 1}, r2__bar={'o': 1, 'fill': YELLOW}, r2__val={'o': 1, 'fill': YELLOW},
            r9__lbl={'o': 1}, r9__trk={'o': 1}, r9__bar={'o': 1, 'fill': YELLOW}, r9__val={'o': 1, 'fill': YELLOW})

    # Step 2: Morph bars to expected annual loss (92.4k vs 9.1k USD)
    sc.step(bi(f'Now look at the average cost per year: about {eal_r2:.1f}k dollars for the leak, only {eal_r9:.1f}k for the format errors.',
               f'改看每年平均损失：数据泄露约 {eal_r2:.1f} 千美元，格式小错只有 {eal_r9:.1f} 千美元。'),
            r2__bar={'width': w_eal2, 'fill': YELLOW},
            r2__val={'text': bi(f'{eal_r2:.1f}k USD', f'{eal_r2:.1f} 千美元'), 'fill': YELLOW},
            r9__bar={'width': w_eal9, 'fill': BLUE},
            r9__val={'text': bi(f'{eal_r9:.1f}k USD', f'{eal_r9:.1f} 千美元'), 'fill': BLUE})

    # Step 3: Before treatment portfolio mean vs 99th-percentile bad year
    sc.step(bi(f'Over all the risks, an average year costs {mean_bef:.1f}k dollars, but a rare very bad year costs {p99_bef:,.1f}k.',
               f'把所有风险加在一起，平均一年损失 {mean_bef:.1f} 千美元，而罕见的极坏年份高达 {p99_bef:,.1f} 千美元。'),
            r2__bar={'fill': RED}, r2__val={'fill': RED},
            sep={'o': 1}, p2__h={'o': 1},
            bef__lbl={'o': 1}, bef__tail={'o': 1, 'stroke': YELLOW},
            bef__mean={'o': 1}, bef__val={'o': 1, 'fill': YELLOW})

    # Step 4: After treatment portfolio mean & tail drop sharply
    sc.step(bi(f'After the risks are treated, the average year falls to {mean_aft:.1f}k dollars and the very bad year to {p99_aft:.1f}k.',
               f'处理这些风险之后，平均一年降到 {mean_aft:.1f} 千美元，极坏年份降到 {p99_aft:.1f} 千美元。'),
            bef__tail={'stroke': RED}, bef__val={'fill': RED},
            aft__lbl={'o': 1}, aft__tail={'o': 1, 'stroke': YELLOW},
            aft__mean={'o': 1}, aft__val={'o': 1, 'fill': YELLOW})

    # Step 5: Final takeaway
    sc.step(bi('A score grid helps sort a list, but choosing what to fix first needs the likely yearly cost and the bad-year cost.',
               '评分表可以帮忙给清单排序，但要决定先处理什么，还得看每年可能的损失和极坏年份的损失。'),
            aft__tail={'stroke': TEAL}, aft__val={'fill': TEAL},
            bar={'o': 1}, bt={'o': 1})

    return sc


dims['ordinal-scores-vs-expected-loss'] = scene_ordinal_scores_vs_expected_loss().write(OUT, 'ordinal-scores-vs-expected-loss')
print(json.dumps(dims))
