import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('eu-ai-act')
TIERS = ns['TIERS']
max_fine = ns['max_fine']

T_ART5 = 'Art. 5 prohibition'
T_OPER = 'operator obligations, Art. 99(4)'

fix5, pct5 = TIERS[T_ART5]
fix_op, pct_op = TIERS[T_OPER]
fix5_m = fix5 / 1e6
fix_op_m = fix_op / 1e6

# Exact crossover where fixed == pct% * T -> 35M / 0.07 = 500M (and 15M / 0.03 = 500M)
knee_m = int(round(fix5 * 100 / pct5 / 1e6))

f5_400 = max_fine(T_ART5, 400_000_000, sme=False) / 1e6
f5_2000 = max_fine(T_ART5, 2_000_000_000, sme=False) / 1e6
f5_sme50 = max_fine(T_ART5, 50_000_000, sme=True) / 1e6
fop_2000 = max_fine(T_OPER, 2_000_000_000, sme=False) / 1e6

ts_grid = [0, 50, 400, knee_m, 1000, 1500, 2000]

OUT = R / 'public' / 'anim' / 'eu-ai-act'
dims = {}


def scene_fine_ceilings_and_sme_rule():
    sc = Scene(bi('How fine ceilings switch at EUR 500M',
                  '罚款上限如何在 5 亿欧元营业额处切换'), h=254)

    ax = Axes(sc, 'ax', x=48, y=20, w=194, h=166,
              xlim=(0, 2080), ylim=(0, 150),
              xticks=[0, 500, 1000, 1500, 2000], yticks=[0, 50, 100, 150],
              xlabel=bi('worldwide turnover (EUR M)', '全球年营业额（百万欧元）'),
              shown=False)

    # Underlying faint guide lines for Art. 5 tier: flat 35M and 7% slope
    sc.line('g-flat', ax.X(0), ax.Y(fix5_m), ax.X(2000), ax.Y(fix5_m),
            color=DIM, sw=1.3, dash='3 3', o=0)
    sc.line('g-pct', ax.X(0), ax.Y(0), ax.X(2000), ax.Y(2000 * pct5 / 100.0),
            color=DIM, sw=1.3, dash='3 3', o=0)
    sc.circle('p-knee', ax.X(knee_m), ax.Y(fix5_m), 4.6, fill=GREY, o=0)

    # Non-SME Art. 5 ceiling: max(35M, 7% * T)
    pts_big5 = [(ax.X(t), ax.Y(max_fine(T_ART5, t * 1_000_000, sme=False) / 1e6))
                for t in (0, knee_m, 2000)]
    sc.polyline('cur-big5', pts_big5, color=RED, sw=2.6, o=0)
    sc.circle('p-400', ax.X(400), ax.Y(f5_400), 4.4, fill=RED, o=0)
    sc.circle('p-2000', ax.X(2000), ax.Y(f5_2000), 4.8, fill=RED, o=0)

    # SME Art. 5 ceiling: min(35M, 7% * T)
    pts_sme5 = [(ax.X(t), ax.Y(max_fine(T_ART5, t * 1_000_000, sme=True) / 1e6))
                for t in (0, knee_m, 2000)]
    sc.polyline('cur-sme5', pts_sme5, color=TEAL, sw=2.5, dash='5 3', o=0)
    sc.circle('p-sme50', ax.X(50), ax.Y(f5_sme50), 4.8, fill=TEAL, o=0)

    # Second tier (operator & transparency duties): max(15M, 3% * T)
    pts_op = [(ax.X(t), ax.Y(max_fine(T_OPER, t * 1_000_000, sme=False) / 1e6))
              for t in (0, knee_m, 2000)]
    sc.polyline('cur-op', pts_op, color=BLUE, sw=2.3, o=0)
    sc.circle('p-op2000', ax.X(2000), ax.Y(fop_2000), 4.4, fill=BLUE, o=0)

    # Right-margin labels (x = 250..394 -> 144px wide, zero plot collisions)
    sc.text('lbl-big5', 250, 34,
            bi(f'top tier: {f5_2000:.0f}M', f'禁令档上限：{f5_2000:.0f}M'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('lbl-op', 250, 96,
            bi(f'duties tier: {fop_2000:.0f}M', f'义务档上限：{fop_2000:.0f}M'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-fix', 250, 146,
            bi(f'flat: {fix5_m:.0f}M', f'固定额：{fix5_m:.0f}M'),
            size=13, color=GREY, anchor='start', weight=600, o=0)
    sc.text('lbl-sme', 250, 178,
            bi(f'SME at 50M: {f5_sme50:.1f}M', f'中小企业50M：{f5_sme50:.1f}M'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Step 1: Two lines meet at EUR 500M (EUR 35M fixed vs 7% of turnover)
    s1 = ax.show(1)
    s1.update({
        'g-flat': {'o': 1, 'stroke': YELLOW},
        'g-pct': {'o': 1, 'stroke': YELLOW},
        'p-knee': {'o': 1, 'fill': YELLOW},
        'lbl-fix': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In the Act text read here, the top fine tier is the higher of EUR {fix5_m:.0f}M or {pct5}% of yearly turnover (sales). They are equal at {knee_m}M.',
                 f'按本文所读的条文，最高一档罚款上限取 {fix5_m:.0f} 百万欧元和年营业额 {pct5}% 中较高的。两者在 {knee_m}M 处相等。'), s1)

    # Step 2: Non-SME undertaking takes the higher branch (35.0M at 400M, 140.0M at 2000M)
    sc.change(bi(f'A company that is not an SME gets the higher figure: up to EUR {f5_400:.1f}M at 400M turnover, up to {f5_2000:.1f}M at 2000M.',
                 f'不是中小企业的公司取较高的数：营业额 400M 时最高 {f5_400:.1f}M 欧元，2000M 时最高 {f5_2000:.1f}M。'), {
        'g-flat': {'stroke': DIM}, 'g-pct': {'stroke': DIM},
        'p-knee': {'fill': GREY}, 'lbl-fix': {'fill': GREY},
        'cur-big5': {'o': 1, 'stroke': YELLOW},
        'p-400': {'o': 1, 'fill': YELLOW},
        'p-2000': {'o': 1, 'fill': YELLOW},
        'lbl-big5': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: SME (including start-up) takes the lower branch (3.5M at 50M, capped at 35.0M above 500M)
    sc.change(bi(f'An SME (a small or medium business, start-ups included) gets the lower figure: up to EUR {f5_sme50:.1f}M at 50M turnover, never above {fix5_m:.1f}M.',
                 f'中小企业（含初创企业）取较低的数：营业额 50M 时最高 {f5_sme50:.1f}M 欧元，最多不超过 {fix5_m:.1f}M。'), {
        'cur-big5': {'stroke': RED}, 'p-400': {'fill': RED}, 'p-2000': {'fill': RED}, 'lbl-big5': {'fill': RED},
        'cur-sme5': {'o': 1, 'stroke': YELLOW},
        'p-sme50': {'o': 1, 'fill': YELLOW},
        'lbl-sme': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Second tier (EUR 15M or 3%) also bends at EUR 500M -> EUR 60M at 2000M
    sc.change(bi(f'The next tier, for breaking listed operator duties (EUR {fix_op_m:.0f}M or {pct_op}%), bends at the same mark, up to {fop_2000:.0f}M at 2000M.',
                 f'下一档是违反所列运营者义务（{fix_op_m:.0f}M 欧元或 {pct_op}%），在同一个营业额处转折，2000M 时最高 {fop_2000:.0f}M。'), {
        'cur-sme5': {'stroke': TEAL}, 'p-sme50': {'fill': TEAL}, 'lbl-sme': {'fill': TEAL},
        'cur-op': {'o': 1, 'stroke': YELLOW},
        'p-op2000': {'o': 1, 'fill': YELLOW},
        'lbl-op': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway frame (explicit statutory limits: 'up to' ceilings in the dated texts, not automatic fines)
    sc.change(bi(f'These are maximums, not automatic fines. In the texts read here the two tiers switch at EUR {knee_m}M, and SMEs get the lower figure.',
                 f'这些是最高上限，不是自动处罚。按本文所读的条文，两档都在 {knee_m}M 处转折，中小企业取较低的数。'), {
        'cur-op': {'stroke': BLUE},
        'p-op2000': {'fill': BLUE},
        'lbl-op': {'fill': BLUE},
    })

    return sc


dims['fine-ceilings-and-sme-rule'] = scene_fine_ceilings_and_sme_rule().write(OUT, 'fine-ceilings-and-sme-rule')
print(json.dumps(dims))
