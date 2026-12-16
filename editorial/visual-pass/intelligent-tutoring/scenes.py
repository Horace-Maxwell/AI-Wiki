import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('intelligent-tutoring')
L0 = float(ns['L0'])
MASTERY = float(ns['MASTERY'])
bkt_update = ns['bkt_update']
simulate = ns['simulate']
answers = list(ns['answers'])[:6]  # stops once P(known) >= 0.95 at item 6
n_students = int(ns['n'])
learn_true = ns['learn_true']
fast = ns['fast']

# Part 1: trace belief P(known) from step 0 through step 6
beliefs = [L0]
p = L0
for a in answers:
    p = float(bkt_update(p, a))
    beliefs.append(p)

# Part 2: fixed 10 items vs P>=0.95 mastery stopping rule (seed 7)
_, known_10, _, _ = simulate(10, learn_true, np.random.default_rng(7))
used_m, known_m, _, p_est_m = simulate('mastery', learn_true, np.random.default_rng(7))

pct_fix10 = 100.0 * float(f'{known_10.mean():.3f}')  # article prints 3 decimals
pct_mast = 100.0 * float(f'{known_m.mean():.3f}')
items_fast = float(f'{used_m[fast].mean():.2f}')
items_slow = float(f'{used_m[~fast].mean():.2f}')

declared_slow = (p_est_m >= MASTERY) & (~fast)
pct_false_mast_slow = 100.0 * float((declared_slow & (~known_m)).sum() / declared_slow.sum())

OUT = R / 'public' / 'anim' / 'intelligent-tutoring'


def scene_knowledge_tracing_mastery():
    sc = Scene(bi('Tracking skill belief until 0.95 mastery',
                  '跟踪技能掌握概率，达 0.95 即停练'), h=256)

    # Left panel: belief trajectory across items 0..6
    ax = Axes(sc, 'ax', x=44, y=42, w=170, h=148,
              xlim=(0, 6.4), ylim=(0, 1.12),
              xticks=[0, 2, 4, 6], yticks=[0, 0.5, 1.0],
              xlabel=bi('item', '练习题号'),
              ylabel=bi('P(known)', '掌握概率'), shown=False)

    # Mastery threshold line at 0.95
    sc.line('m-line', ax.X(0), ax.Y(MASTERY), ax.X(6.2), ax.Y(MASTERY),
            stroke=TEAL, width=1.5, dash='4 3', o=0)
    sc.text('m-lbl', ax.X(0.25), ax.Y(MASTERY) - 7, f'{MASTERY:.2f}',
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    xs_early = [0, 1, 2, 3]
    xs_all = [0, 1, 2, 3, 4, 5, 6]
    sc.polyline('b-early', ax.pts(xs_early, beliefs[:4]), stroke=BLUE, width=2.4, o=0)
    sc.polyline('b-late', ax.pts(xs_all[3:], beliefs[3:]), stroke=TEAL, width=2.4, o=0)

    for i, bv in enumerate(beliefs):
        col = GREY if i == 0 else (TEAL if answers[i - 1] == 1 else RED)
        sc.circle(f'bp-{i}', ax.X(i), ax.Y(bv), 4.2, fill=col, o=0)

    sc.text('b6-lbl', ax.X(6), ax.Y(beliefs[6]) - 10,
            f'{beliefs[6]:.3f} ✓', size=13, color=TEAL, anchor='middle', weight=700, o=0)

    # Right panel: 4,000 simulated learners (fixed 10 vs mastery rule)
    rx, ry, rw, rh = 246, 40, 132, 150
    sc.text('r-hdr', rx + rw / 2, 24,
            bi('True mastery share', '真实掌握比例'),
            size=13, color=GREY, weight=700, o=0)
    sc.line('r-base', rx + 8, ry + rh, rx + rw - 8, ry + rh, stroke=GREY, width=1.5, o=0)

    def bar_yh(pct):
        bh = (pct / 100.0) * rh
        return ry + rh - bh, bh

    y10, h10 = bar_yh(pct_fix10)
    ym, hm = bar_yh(pct_mast)

    sc.rect('bar-10', rx + 18, ry + rh, 36, 0, fill=BLUE, rx=4, o=0)
    sc.rect('bar-m', rx + 78, ry + rh, 36, 0, fill=TEAL, rx=4, o=0)

    sc.text('val-10', rx + 36, y10 - 7, f'{pct_fix10:.1f}%',
            size=13, color=BLUE, weight=700, o=0)
    sc.text('val-m', rx + 96, ym - 7, f'{pct_mast:.1f}%',
            size=13, color=TEAL, weight=700, o=0)

    sc.text('tag-10', rx + 36, ry + rh + 18,
            bi('10 fixed', '固定10题'), size=13, color=GREY, o=0)
    sc.text('tag-m', rx + 96, ry + rh + 18,
            bi('≥0.95', '≥0.95'), size=13, color=TEAL, weight=700, o=0)

    sc.text('split-lbl', rx + rw / 2 - 18, ry + rh + 40,
            bi(f'fast {items_fast:.2f} / slow {items_slow:.2f} items',
               f'快 {items_fast:.2f} 题 / 慢 {items_slow:.2f} 题'),
            size=13, color=PURPLE, weight=700, o=0)

    # Step 1: Initial prior 0.20 and 0.95 stopping bar
    s1 = ax.show(1)
    s1.update({
        'm-line': {'o': 1, 'stroke': YELLOW},
        'm-lbl': {'o': 1, 'fill': YELLOW},
        'bp-0': {'o': 1, 'fill': YELLOW, 'r': 5.2},
    })
    sc.change(bi(f'Simulated student. The tutor starts with a {L0:.2f} chance that the skill is known, and stops practice once that chance hits {MASTERY:.2f}.',
                 f'模拟学生。辅导系统一开始认为学生掌握这项技能的概率是 {L0:.2f}，概率达到 {MASTERY:.2f} 就停止练习。'), s1)

    # Step 2: Items 1..3 (miss, hit, miss -> 0.176, 0.566, 0.269)
    sc.change(bi(f'Wrong, right, wrong: the chance moves to {beliefs[1]:.3f}, {beliefs[2]:.3f}, then {beliefs[3]:.3f}. It shifts slowly, as answers can be slips or lucky guesses.',
                 f'错、对、错：概率依次变成 {beliefs[1]:.3f}、{beliefs[2]:.3f}、{beliefs[3]:.3f}。变化是渐进的，因为答错可能是失误，答对可能是蒙的。'), {
        'm-line': {'stroke': TEAL}, 'm-lbl': {'fill': TEAL},
        'bp-0': {'fill': GREY, 'r': 4.2},
        'b-early': {'o': 1, 'stroke': YELLOW},
        'bp-1': {'o': 1, 'fill': YELLOW},
        'bp-2': {'o': 1, 'fill': YELLOW},
        'bp-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Items 4..6 (three hits -> 0.984 >= 0.95, stop!)
    sc.change(bi(f'Three right answers in a row lift it to {beliefs[6]:.3f} at item 6. That is past {MASTERY:.2f}, so the tutor stops the practice.',
                 f'接着连对三题，到第 6 题概率升到 {beliefs[6]:.3f}，超过 {MASTERY:.2f}，系统就停止出题。'), {
        'b-early': {'stroke': BLUE},
        'bp-1': {'fill': RED}, 'bp-2': {'fill': TEAL}, 'bp-3': {'fill': RED},
        'b-late': {'o': 1, 'stroke': YELLOW},
        'bp-4': {'o': 1, 'fill': YELLOW},
        'bp-5': {'o': 1, 'fill': YELLOW},
        'bp-6': {'o': 1, 'fill': YELLOW, 'r': 5.2},
        'b6-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Across 4,000 simulated students, mastery rule lifts mastery from 73.6% to 90.7%
    sc.change(bi(f'Of {n_students:,} simulated learners, {pct_mast:.1f}% really know the skill when the tutor stops by its mastery rule, against {pct_fix10:.1f}% after 10 fixed items.',
                 f'{n_students} 名模拟学生中，按掌握规则停练，真正掌握的有 {pct_mast:.1f}%；固定练 10 题只有 {pct_fix10:.1f}%。'), {
        'b-late': {'stroke': TEAL},
        'bp-4': {'fill': TEAL}, 'bp-5': {'fill': TEAL}, 'bp-6': {'fill': TEAL, 'r': 4.6},
        'b6-lbl': {'fill': TEAL},
        'r-hdr': {'o': 1}, 'r-base': {'o': 1},
        'bar-10': {'o': 1, 'y': y10, 'height': h10},
        'bar-m': {'o': 1, 'y': ym, 'height': hm, 'fill': YELLOW},
        'val-10': {'o': 1}, 'val-m': {'o': 1, 'fill': YELLOW},
        'tag-10': {'o': 1}, 'tag-m': {'o': 1, 'fill': YELLOW},
        'split-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway (including the shared-parameter slow-learner caveat)
    sc.change(bi(f'Fast learners got fewer items, slow ones more. But {pct_false_mast_slow:.1f}% of slow learners it called finished did not know the skill.',
                 f'学得快的练得少，学得慢的练得多。但被判定“已掌握”的慢学者中，仍有 {pct_false_mast_slow:.1f}% 其实没学会。'), {
        'bar-m': {'fill': TEAL},
        'val-m': {'fill': TEAL},
        'tag-m': {'fill': TEAL},
        'split-lbl': {'fill': PURPLE},
    })

    return sc


dims = {'knowledge-tracing-mastery': scene_knowledge_tracing_mastery().write(OUT, 'knowledge-tracing-mastery')}
print(json.dumps(dims))
