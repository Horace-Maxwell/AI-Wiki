import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('potential-outcomes')
Y0 = ns['Y0']
Y1 = ns['Y1']
A = ns['A']

att_v = round(float(ns['att']), 1)
naive_v = round(float(ns['naive']), 1)
sel_v = round(float(ns['sel']), 1)
m_att_y1 = round(float(Y1[A == 1].mean()), 1)
m_att_y0 = round(float(Y0[A == 1].mean()), 1)
m_non_y0 = round(float(Y0[A == 0].mean()), 1)

att_idx = [int(i) for i in range(len(A)) if A[i] == 1]
non_idx = [int(i) for i in range(len(A)) if A[i] == 0]

OUT = R / 'public' / 'anim' / 'potential-outcomes'


def scene_two_futures_one_seen():
    sc = Scene(bi('Two futures per student, only one observed',
                  '每人两种未来，现实只看到一种'), h=256)

    ax = Axes(sc, 'ax', x=44, y=24, w=232, h=184,
              xlim=(0.4, 8.8), ylim=(40, 85),
              xticks=[], yticks=[40, 55, 70, 85],
              ylabel=bi('Exam score', '考试分数'), shown=False)

    sc.line('div', ax.X(4.6), 28, ax.X(4.6), 208, color=DIM, sw=1.3, dash='3 3', o=0)
    sc.text('g-att', ax.X(2.5), 228, bi('Attended', '参加者'), size=13, color=TEAL, weight=700, o=0)
    sc.text('g-non', ax.X(6.7), 228, bi('Skipped', '未参加者'), size=13, color=BLUE, weight=700, o=0)

    xs_att = [1.0, 2.0, 3.0, 4.0]
    xs_non = [5.2, 6.2, 7.2, 8.2]

    # Mean horizontal lines
    sc.line('m-y1-att', ax.X(0.65), ax.Y(m_att_y1), ax.X(4.35), ax.Y(m_att_y1), color=TEAL, sw=2.4, o=0)
    sc.line('m-y0-non', ax.X(4.85), ax.Y(m_non_y0), ax.X(8.55), ax.Y(m_non_y0), color=BLUE, sw=2.4, o=0)
    sc.line('m-y0-att', ax.X(0.65), ax.Y(m_att_y0), ax.X(4.35), ax.Y(m_att_y0), color=PURPLE, sw=2.2, dash='4 3', o=0)

    # 4 attendees (A == 1): observed Y1, missing Y0
    for k, idx in enumerate(att_idx):
        xv = ax.X(xs_att[k])
        y0v, y1v = float(Y0[idx]), float(Y1[idx])
        sc.line(f'la-{k}', xv, ax.Y(y0v), xv, ax.Y(y1v), color=TEAL, sw=1.8, o=0)
        sc.circle(f'ca0-{k}', xv, ax.Y(y0v), 3.8, fill=BLUE, o=0)
        sc.circle(f'ca1-{k}', xv, ax.Y(y1v), 4.2, fill=TEAL, o=0)

    # 4 non-attendees (A == 0): observed Y0, missing Y1
    for k, idx in enumerate(non_idx):
        xv = ax.X(xs_non[k])
        y0v, y1v = float(Y0[idx]), float(Y1[idx])
        sc.line(f'ln-{k}', xv, ax.Y(y0v), xv, ax.Y(y1v), color=GREY, sw=1.6, o=0)
        sc.circle(f'cn0-{k}', xv, ax.Y(y0v), 4.2, fill=BLUE, o=0)
        sc.circle(f'cn1-{k}', xv, ax.Y(y1v), 3.8, fill=TEAL, o=0)

    # Right legend & decomposition readouts
    sc.circle('leg0-c', 296, 40, 4.0, fill=BLUE, o=0)
    sc.text('leg0-t', 306, 45, bi('No workshop', '不参加'), size=13, color=BLUE, anchor='start', o=0)
    sc.circle('leg1-c', 296, 66, 4.0, fill=TEAL, o=0)
    sc.text('leg1-t', 306, 71, bi('Workshop', '参加'), size=13, color=TEAL, anchor='start', o=0)

    sc.text('txt-att', 292, 114,
            bi(f'Gain: +{att_v:.1f}', f'真实提高: +{att_v:.1f}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('txt-seen', 292, 146,
            bi(f'Seen: {naive_v:.1f}', f'表面差距: {naive_v:.1f}'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('txt-sel', 292, 178,
            bi(f'Start: {sel_v:.1f}', f'起点差距: {sel_v:.1f}'),
            size=13, color=PURPLE, anchor='start', weight=700, o=0)

    # Step 1: Both potential outcomes shown (made-up 8-student table)
    s1 = ax.show(1)
    s1.update({
        'div': {'o': 1}, 'g-att': {'o': 1}, 'g-non': {'o': 1},
        'leg0-c': {'o': 1}, 'leg0-t': {'o': 1},
        'leg1-c': {'o': 1}, 'leg1-t': {'o': 1},
        'txt-att': {'o': 1, 'fill': YELLOW},
    })
    for k in range(4):
        s1[f'la-{k}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'ca0-{k}'] = {'o': 1}
        s1[f'ca1-{k}'] = {'o': 1, 'fill': YELLOW}
        s1[f'ln-{k}'] = {'o': 0.7}
        s1[f'cn0-{k}'] = {'o': 0.85}
        s1[f'cn1-{k}'] = {'o': 0.85}
    sc.change(bi(f'In this made-up 8-student table, every student has two futures; the 4 attendees gain +{att_v:.1f} points on average.',
                 f'在这张虚构的 8 名学生表中，每人都有两种未来；4 名参加者平均提高了 +{att_v:.1f} 分。'), s1)

    # Step 2: Fundamental problem — unobserved outcomes vanish
    s2 = {'txt-att': {'fill': TEAL}}
    for k in range(4):
        s2[f'la-{k}'] = {'o': 0.12, 'stroke': GREY}
        s2[f'ca0-{k}'] = {'o': 0.14}
        s2[f'ca1-{k}'] = {'fill': YELLOW}
        s2[f'ln-{k}'] = {'o': 0.10}
        s2[f'cn1-{k}'] = {'o': 0.12}
        s2[f'cn0-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In real life we see only one future per student: the unchosen outcome for every person stays hidden.',
                 '现实中每人只能看到一种未来：未发生的那种结果对所有人都是缺失的。'), s2)

    # Step 3: Naive comparison of observed means (70.0 vs 72.5 = -2.5)
    s3 = {
        'm-y1-att': {'o': 1, 'stroke': YELLOW},
        'm-y0-non': {'o': 1, 'stroke': YELLOW},
        'txt-seen': {'o': 1, 'fill': YELLOW},
    }
    for k in range(4):
        s3[f'ca1-{k}'] = {'fill': TEAL}
        s3[f'cn0-{k}'] = {'fill': BLUE}
    sc.change(bi(f'Comparing only the seen scores makes the workshop look harmful: {m_att_y1:.1f} versus {m_non_y0:.1f} ({naive_v:.1f}).',
                 f'只比较看得到的分数，工作坊反而显得有害：{m_att_y1:.1f} 对 {m_non_y0:.1f}（相差 {naive_v:.1f}）。'), s3)

    # Step 4: Reveal hidden baseline (52.5 vs 72.5 = -20.0 selection bias)
    s4 = {
        'm-y1-att': {'stroke': TEAL},
        'm-y0-non': {'stroke': BLUE},
        'txt-seen': {'fill': RED},
        'm-y0-att': {'o': 1, 'stroke': YELLOW},
        'txt-sel': {'o': 1, 'fill': YELLOW},
    }
    for k in range(4):
        s4[f'ca0-{k}'] = {'o': 0.45, 'fill': YELLOW}
    sc.change(bi(f'Without it, attendees would have averaged {m_att_y0:.1f} ({sel_v:.1f} lower); +{att_v:.1f} gain leaves {naive_v:.1f}.',
                 f'参加者若不参加平均只有 {m_att_y0:.1f} 分（起点低 {abs(sel_v):.1f}），提高 +{att_v:.1f} 后仍差 {naive_v:.1f}。'), s4)

    # Step 5: Takeaway
    s5 = {'m-y0-att': {'stroke': PURPLE}, 'txt-sel': {'fill': PURPLE}}
    for k in range(4):
        s5[f'ca0-{k}'] = {'fill': PURPLE}
    sc.change(bi('Each unit reveals only one future, so raw group differences mix the true gain with the starting gap.',
                 '每个个体只展现一种未来，因此直接分组比较会把真实收益和起点差距混在一起。'), s5)

    return sc


dims = {'two-futures-one-seen': scene_two_futures_one_seen().write(OUT, 'two-futures-one-seen')}
print(json.dumps(dims))
