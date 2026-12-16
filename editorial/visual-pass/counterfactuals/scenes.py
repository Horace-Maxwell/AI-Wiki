import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('counterfactuals')
OUT = R / 'public' / 'anim' / 'counterfactuals'


def scene_two_worlds_pn_bounds():
    res_a = ns['results']['A']
    res_b = ns['results']['B']
    py0 = round(float(res_a['P(y0)']), 2) + 0.0
    py1 = round(float(res_a['P(y1)']), 2) + 0.0
    pxy = round(float(res_a['P(x,y)']), 3) + 0.0
    pn_lo = round(max(0.0, float(ns['cerr'])), 2) + 0.0
    pn_hi = round(min(1.0, float(ns['upper'])), 2) + 0.0
    pn_a = round(float(res_a['PN']), 2) + 0.0
    pn_b = round(float(res_b['PN']), 2) + 0.0

    pct_y0 = int(round(py0 * 100))
    pct_y1 = int(round(py1 * 100))
    pct_a = int(round(pn_a * 100))
    pct_b = int(round(pn_b * 100))

    sc = Scene(
        bi('Why data alone only bound a counterfactual', '为什么仅凭数据只能框定反事实区间'),
        h=292,
    )

    # Top banner: identical trial and survey facts
    sc.text('obs_hdr', 200, 22,
            bi(f'Same data: trial {pct_y0}% → {pct_y1}%, exposed & ill {pxy:.3f}',
               f'相同数据：试验 {pct_y0}% → {pct_y1}%，服药且患病 {pxy:.3f}'),
            size=13, fill=WHITE, weight='bold', o=0)

    # Two horizontal stacked bars for the P(x, y) = 0.292 exposed-ill group in World A vs World B
    bx, bw, bh = 96, 236, 26
    y_wa, y_wb = 46, 86
    wa_caus = round(bw * float(res_a['PN']), 1)
    wb_caus = round(bw * float(res_b['PN']), 1)

    sc.text('la', bx - 8, y_wa + bh / 2 + 4, bi('World A', '世界 A'),
            size=13, fill=WHITE, anchor='end', o=0)
    sc.text('lb', bx - 8, y_wb + bh / 2 + 4, bi('World B', '世界 B'),
            size=13, fill=WHITE, anchor='end', o=0)

    # Background "ill anyway (doomed)" full width + foreground "would stay well (causal)" width
    sc.rect('ba_bg', bx, y_wa, bw, bh, fill=DIM, rx=4, o=0)
    sc.rect('ba_fg', bx, y_wa, 0, bh, fill=TEAL, rx=4, o=0)
    sc.text('ta_fg', bx + wa_caus / 2, y_wa + bh / 2 + 4,
            bi(f'{pct_a}% well', f'{pct_a}% 本健康'),
            size=13, fill=BG, weight='bold', o=0)
    sc.text('ta_bg', bx + wa_caus + (bw - wa_caus) / 2, y_wa + bh / 2 + 4,
            bi('Doomed', '注定患病'), size=13, fill=GREY, o=0)
    sc.text('va', bx + bw + 8, y_wa + bh / 2 + 4, f'{pn_a:.2f}',
            size=13, fill=TEAL, weight='bold', anchor='start', o=0)

    sc.rect('bb_bg', bx, y_wb, bw, bh, fill=DIM, rx=4, o=0)
    sc.rect('bb_fg', bx, y_wb, 0, bh, fill=BLUE, rx=4, o=0)
    sc.text('tb_fg', bx + wb_caus / 2, y_wb + bh / 2 + 4,
            bi(f'{pct_b}% well', f'{pct_b}% 本健康'),
            size=13, fill=BG, weight='bold', o=0)
    sc.text('tb_bg', bx + wb_caus + (bw - wb_caus) / 2, y_wb + bh / 2 + 4,
            bi('Doomed', '注定患病'), size=13, fill=GREY, o=0)
    sc.text('vb', bx + bw + 8, y_wb + bh / 2 + 4, f'{pn_b:.2f}',
            size=13, fill=BLUE, weight='bold', anchor='start', o=0)

    sc.text('q_lbl', 200, 134,
            bi('Exposed & ill: who would stay well without drug?',
               '服药且患病者内部：不服药时谁本会保持健康？'),
            size=13, fill=GREY, o=0)

    # Bottom half: PN number line [0, 1] with sharp data bounds [0.41, 0.92]
    ax = Axes(
        sc, 'ax', x=48, y=174, w=304, h=58,
        xlim=(0.0, 1.0), ylim=(0.0, 1.0),
        xticks=[0.0, 0.2, 0.4, 0.6, 0.8, 1.0], yticks=[],
        xlabel=bi('Probability drug was necessary for illness (PN)',
                  '药物对患病必不可少的概率（PN）'),
    )
    x_lo = ax.X(float(ns['cerr']))
    x_hi = ax.X(float(ns['upper']))
    x_pa = ax.X(float(res_a['PN']))
    x_pb = ax.X(float(res_b['PN']))
    ym = ax.Y(0.45)

    sc.rect('bnd', x_lo, 182, x_hi - x_lo, 42, fill=PURPLE, fill_opacity=0.20,
            stroke=PURPLE, sw=1.5, rx=4, o=0)
    sc.text('bnd_lbl', (x_lo + x_hi) / 2, 168,
            bi(f'Data bounds [{pn_lo:.2f}, {pn_hi:.2f}]', f'数据锐界 [{pn_lo:.2f}, {pn_hi:.2f}]'),
            size=13, fill=PURPLE, weight='bold', o=0)

    sc.circle('da', x_pa, ym, 5.2, fill=TEAL, o=0)
    sc.text('dla', x_pa - 4, ym - 14, f'A: {pn_a:.2f}', size=13, fill=TEAL, weight='bold', o=0)

    sc.circle('db', x_pb, ym, 5.2, fill=BLUE, o=0)
    sc.text('dlb', x_pb + 4, ym - 14, f'B: {pn_b:.2f}', size=13, fill=BLUE, weight='bold', o=0)

    # Step 1: Observed data & counterfactual question
    sc.change(
        bi(f'In this synthetic study, a trial raises illness from {pct_y0}% to {pct_y1}%, '
           f'and {pxy:.3f} of people took the drug and fell ill.',
           f'在该合成研究中，试验患病率从 {pct_y0}% 升至 {pct_y1}%，总体中有 {pxy:.3f} 的人服药且患病。'),
        {
            **ax.show(),
            'obs_hdr': {'o': 1, 'fill': YELLOW},
            'la': {'o': 1}, 'lb': {'o': 1},
            'ba_bg': {'o': 1}, 'bb_bg': {'o': 1},
            'q_lbl': {'o': 1},
        },
    )

    # Step 2: Combined trial + survey data trap PN inside [0.41, 0.92]
    sc.change(
        bi(f'Combining the trial with the survey traps the chance the drug was necessary (PN) '
           f'inside [{pn_lo:.2f}, {pn_hi:.2f}], without fixing one value.',
           f'将试验与调查结合，只能把“药物必不可少”的概率（PN）框在 [{pn_lo:.2f}, {pn_hi:.2f}] 内，定不出单一数值。'),
        {
            'obs_hdr': {'fill': WHITE},
            'bnd': {'o': 1, 'stroke': YELLOW, 'fill': YELLOW, 'fill-opacity': 0.18},
            'bnd_lbl': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 3: World A (monotone / no prevention) -> PN = 0.41 (lower bound)
    sc.change(
        bi(f'In World A, the drug never prevents illness: {pct_a}% of exposed ill cases '
           f'would have stayed well, pinning PN at the {pn_a:.2f} lower bound.',
           f'在世界 A 中药物从不预防疾病：服药患病者中有 {pct_a}% 本会健康，PN 落在下界 {pn_a:.2f}。'),
        {
            'bnd': {'stroke': PURPLE, 'fill': PURPLE, 'fill-opacity': 0.18},
            'bnd_lbl': {'fill': PURPLE},
            'la': {'fill': YELLOW},
            'ba_fg': {'o': 1, 'width': wa_caus, 'fill': YELLOW},
            'ta_fg': {'o': 1}, 'ta_bg': {'o': 1},
            'va': {'o': 1, 'fill': YELLOW},
            'da': {'o': 1, 'fill': YELLOW},
            'dla': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 4: World B (some prevention elsewhere) -> identical data, PN = 0.67
    sc.change(
        bi(f'World B produces the exact same trial and survey numbers, yet {pct_b}% of its '
           f'exposed ill cases would have stayed well (PN = {pn_b:.2f}).',
           f'世界 B 产生完全相同的试验和调查数据，但服药患病者中有 {pct_b}% 本会健康（PN = {pn_b:.2f}）。'),
        {
            'la': {'fill': WHITE},
            'ba_fg': {'fill': TEAL}, 'va': {'fill': TEAL},
            'da': {'fill': TEAL}, 'dla': {'fill': TEAL},
            'lb': {'fill': YELLOW},
            'bb_fg': {'o': 1, 'width': wb_caus, 'fill': YELLOW},
            'tb_fg': {'o': 1}, 'tb_bg': {'o': 1},
            'vb': {'o': 1, 'fill': YELLOW},
            'db': {'o': 1, 'fill': YELLOW},
            'dlb': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi(f'Data alone bound PN to [{pn_lo:.2f}, {pn_hi:.2f}]; choosing {pn_a:.2f} over {pn_b:.2f} '
           f'requires a structural assumption about unseen outcomes.',
           f'仅凭数据只能把 PN 限定在 [{pn_lo:.2f}, {pn_hi:.2f}]；在 {pn_a:.2f} 与 {pn_b:.2f} 间取舍必须依赖结构假设。'),
        {
            'lb': {'fill': WHITE},
            'bb_fg': {'fill': BLUE}, 'vb': {'fill': BLUE},
            'db': {'fill': BLUE}, 'dlb': {'fill': BLUE},
        },
    )

    return sc


dims = {'two-worlds-pn-bounds': scene_two_worlds_pn_bounds().write(OUT, 'two-worlds-pn-bounds')}
print(json.dumps(dims))
