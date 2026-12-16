import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ai-societal-scenarios')
N = int(ns['N'])
quantile = ns['quantile']
F_true = ns['F_true']
FA = ns['FA']
FB = ns['FB']
FB2 = ns['FB2']
both = ns['both']
both2 = ns['both2']

agg_true = float(ns['agg_true'])
q25_true = float(quantile(F_true.mean(axis=0), 0.25))
q75_true = float(quantile(F_true.mean(axis=0), 0.75))

mA = float(ns['mA'])
q25_A = float(quantile(FA.mean(axis=0), 0.25))
q75_A = float(quantile(FA.mean(axis=0), 0.75))

mB = float(ns['mB'])
q25_B = float(quantile(FB.mean(axis=0), 0.25))
q75_B = float(quantile(FB.mean(axis=0), 0.75))

mB2 = float(ns['mB2'])
q25_B2 = float(quantile(FB2.mean(axis=0), 0.25))
q75_B2 = float(quantile(FB2.mean(axis=0), 0.75))

m_both2 = float(ns['m_both2'])
lo = float(ns['lo'])
hi = float(ns['hi'])
q25 = float(ns['q25'])
q75 = float(ns['q75'])
w_boot = round(hi - lo, 1)
w_iqr = round(q75 - q25, 1)

t0, t20, t40, t60 = 0, 20, 40, 60

OUT = R / 'public' / 'anim' / 'ai-societal-scenarios'
dims = {}


def scene_framing_and_spread():
    sc = Scene(bi('Why one headline year hides disagreement',
                  '为什么单一标题年份会掩盖分歧'), h=284)

    x0, xw, ymax = 126.0, 250.0, 60.0

    def X(yr):
        return x0 + (yr / ymax) * xw

    # Horizontal timeline ruler (0 to 60 years)
    sc.line('ax-x', x0, 190, x0 + xw, 190, color=GREY, sw=1.5, o=0)
    for tv in (t0, t20, t40, t60):
        tx = X(tv)
        sc.line(f'tk-{tv}', tx, 190, tx, 196, color=GREY, sw=1.4, o=0)
        sc.text(f'tl-{tv}', tx, 212, f'{tv}', size=13, color=GREY, o=0)
    sc.text('ax-lbl', 64, 212, bi('Years ahead', '未来年数'), size=13, color=GREY, o=0)

    # Row 1 (y=46): Fixed-probabilities framing
    sc.text('lbl-a', 116, 51, bi('Fixed chance', '固定概率问法'),
            size=13, color=GREY, anchor='end', o=0)
    sc.rect('bar-a', X(q25_A), 42, X(q75_A) - X(q25_A), 8, fill=BLUE, rx=3, fill_opacity=0.35, o=0)
    sc.circle('dot-a', X(mA), 46, 5.2, fill=BLUE, o=0)
    sc.text('val-a', X(mA), 31, f'{mA:.1f}', size=13, color=BLUE, weight=700, o=0)

    # Row 2 (y=98): Fixed-years framing (shifts from 23.2 to 29.8 with assumed bias)
    sc.text('lbl-b', 116, 103, bi('Fixed years', '固定年份问法'),
            size=13, color=GREY, anchor='end', o=0)
    sc.rect('bar-b', X(q25_B), 94, X(q75_B) - X(q25_B), 8, fill=PURPLE, rx=3, fill_opacity=0.35, o=0)
    sc.circle('dot-b', X(mB), 98, 5.2, fill=PURPLE, o=0)
    sc.text('val-b', X(mB), 83, f'{mB:.1f}', size=13, color=PURPLE, weight=700, o=0)

    # Row 3 (y=152): Combined 600 synthetic respondents
    sc.text('lbl-c', 116, 157, bi(f'All {N} average', f'{N} 人合并'),
            size=13, color=GREY, anchor='end', o=0)
    sc.rect('bar-c', X(q25_true), 148, X(q75_true) - X(q25_true), 8,
            fill=TEAL, rx=3, fill_opacity=0.38, o=0)
    sc.rect('boot-c', X(lo), 141, max(X(hi) - X(lo), 6.0), 22,
            fill='none', stroke=YELLOW, sw=1.8, rx=3, o=0)
    sc.circle('dot-c', X(agg_true), 152, 5.6, fill=TEAL, o=0)
    sc.text('val-c', X(agg_true), 133, f'{agg_true:.1f}', size=13, color=TEAL, weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 232, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 255,
            bi('Wording shifts the median; wide spread stays',
               '问法会移动中位数，宽广分歧始终存在'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Made-up 600 beliefs -> 22.8 median, 11.5 to 45.1 middle range
    s1 = {'ax-x': {'o': 1}, 'ax-lbl': {'o': 1},
          'lbl-c': {'o': 1, 'fill': YELLOW},
          'bar-c': {'o': 1, 'fill': YELLOW},
          'dot-c': {'o': 1, 'fill': YELLOW},
          'val-c': {'o': 1, 'fill': YELLOW}}
    for tv in (t0, t20, t40, t60):
        s1[f'tk-{tv}'] = {'o': 1}
        s1[f'tl-{tv}'] = {'o': 1}
    sc.change(bi(f'Made-up survey of {N} people: their combined guess says even odds at {agg_true:.1f} years. Yet the middle half of beliefs spans {q25_true:.1f} to {q75_true:.1f}.',
                 f'{N} 人的虚构调查：合起来看，{agg_true:.1f} 年时可能性过半。但中间一半人的看法从 {q25_true:.1f} 年一直到 {q75_true:.1f} 年。'), s1)

    # Step 2: Two question wordings with ordinary rounding -> 22.4 and 23.2
    sc.change(bi(f'Ask half the people "which year for a set chance?" and half "what chance by a set year?" Both land close: {mA:.1f} and {mB:.1f} years.',
                 f'一半人问“某个概率对应哪一年”，另一半问“某一年前的概率多大”。两组结果很接近：{mA:.1f} 年和 {mB:.1f} 年。'), {
        'lbl-c': {'fill': GREY}, 'bar-c': {'fill': TEAL}, 'dot-c': {'fill': TEAL}, 'val-c': {'fill': TEAL},
        'lbl-a': {'o': 1, 'fill': YELLOW}, 'bar-a': {'o': 1}, 'dot-a': {'o': 1, 'fill': YELLOW}, 'val-a': {'o': 1, 'fill': YELLOW},
        'lbl-b': {'o': 1, 'fill': YELLOW}, 'bar-b': {'o': 1}, 'dot-b': {'o': 1, 'fill': YELLOW}, 'val-b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Assumed downward bias in fixed-years shifts 23.2 -> 29.8 and combined 22.8 -> 26.1
    sc.change(bi(f'Now assume, as a made-up twist, that set-year answers give lower chances. That half moves to {mB2:.1f} years and the combined year to {m_both2:.1f}.',
                 f'再假设（虚构的）按“某一年前的概率”回答的人会把概率说得偏低。这一组移到 {mB2:.1f} 年，合并后的年份移到 {m_both2:.1f} 年。'), {
        'lbl-a': {'fill': GREY}, 'dot-a': {'fill': BLUE}, 'val-a': {'fill': BLUE},
        'lbl-b': {'fill': YELLOW},
        'bar-b': {'x': X(q25_B2), 'width': X(q75_B2) - X(q25_B2), 'fill': YELLOW},
        'dot-b': {'cx': X(mB2), 'fill': YELLOW},
        'val-b': {'x': X(mB2), 'text': f'{mB2:.1f}', 'fill': YELLOW},
        'bar-c': {'x': X(q25), 'width': X(q75) - X(q25)},
        'dot-c': {'cx': X(m_both2), 'fill': YELLOW},
        'val-c': {'x': X(m_both2), 'text': f'{m_both2:.1f}', 'fill': YELLOW},
    })

    # Step 4: Narrow sampling band (2.1 yr) vs wide belief spread (38.3 yr)
    sc.change(bi(f'Redraw the people many times and the combined year moves only within {w_boot:.1f} years. The middle half of beliefs still spans {w_iqr:.1f} years.',
                 f'把这些人反复重新抽样，合并后的年份只在 {w_boot:.1f} 年的范围内变动。而中间一半人的看法仍然跨度 {w_iqr:.1f} 年。'), {
        'lbl-b': {'fill': GREY}, 'bar-b': {'fill': PURPLE}, 'dot-b': {'fill': PURPLE}, 'val-b': {'fill': PURPLE},
        'dot-c': {'fill': TEAL}, 'val-c': {'fill': TEAL},
        'lbl-c': {'fill': YELLOW}, 'boot-c': {'o': 1, 'stroke': YELLOW},
        'bar-c': {'fill': YELLOW, 'fill_opacity': 0.5},
    })

    # Step 5: Takeaway (keeping toy limits)
    sc.change(bi('In this made-up example, how the question is asked moves the headline year, and a single year hides how widely people disagree.',
                 '在这个虚构例子里，提问方式会改变标题年份，而一个年份会掩盖大家分歧有多大。'), {
        'lbl-c': {'fill': GREY}, 'boot-c': {'stroke': WHITE},
        'bar-c': {'fill': TEAL, 'fill_opacity': 0.38},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['framing-and-belief-spread'] = scene_framing_and_spread().write(OUT, 'framing-and-belief-spread')
print(json.dumps(dims))
