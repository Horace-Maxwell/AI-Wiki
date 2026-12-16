import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('artificial-general-intelligence')
SYSTEMS = ns['SYSTEMS']
general_level = ns['general_level']

sys_s = list(SYSTEMS['system S'])            # [5, 0, 0, 0, 0, 0, 0, 0, 0, 0]
sys_r = list(SYSTEMS['system R'])            # [3, 3, 3, 3, 2, 3, 3, 2, 3, 3]
n_tasks = len(sys_s)                         # 10

s_peak = max(sys_s)                          # 5
s_gen = general_level(sys_s, 0.5)            # 0
r_70 = general_level(sys_r, 0.7)             # 3 (Expert)
r_90 = general_level(sys_r, 0.9)             # 2 (Competent)
n_r3 = sum(1 for v in sys_r if v >= 3)       # 8
pct_70, pct_90 = 70, 90

lv0, lv1, lv2, lv3, lv4, lv5 = 0, 1, 2, 3, 4, 5
assert (s_peak, s_gen, r_70, r_90, n_r3) == (5, 0, 3, 2, 8)

OUT = R / 'public' / 'anim' / 'artificial-general-intelligence'
dims = {}


def scene_depth_vs_breadth_levels():
    sc = Scene(bi('Single-task peak vs breadth across tasks',
                  '单项超人高峰与跨任务通用广度的区别'), h=294)

    # Top status pill (above plot so lines never cross it)
    sc.rect('st-box', 124, 12, 256, 26, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('st-txt', 252, 30,
            bi(f'System S: peak {s_peak}, general {s_gen}',
               f'系统 S：单项第 {s_peak} 级，通用 {s_gen} 级'),
            size=13, color=WHITE, weight=700, o=0)

    # Plot area: 10 vertical task bars across x=68..368, levels 0..5 on y=194..54 (28 px per level)
    x0, y0, lv_h = 68.0, 194.0, 28.0
    bw, gap = 22.0, 8.0

    def Y(lv):
        return y0 - lv * lv_h

    # Y-axis levels 0..5
    sc.line('ax-y', 58, Y(5) - 4, 58, y0, color=GREY, sw=1.4, o=0)
    sc.line('ax-x', 58, y0, 372, y0, color=GREY, sw=1.4, o=0)
    for lv in (lv0, lv1, lv2, lv3, lv4, lv5):
        sc.text(f'yl-{lv}', 50, Y(lv) + 4, f'{lv}', size=13, color=GREY, anchor='end', o=0)
    sc.text('y-hdr', 14, 30, bi('Level', '等级'), size=13, color=GREY, anchor='start', o=0)
    sc.text('x-hdr', 218, 218, bi(f'{n_tasks} cognitive tasks', f'{n_tasks} 项虚构认知任务'),
            size=13, color=GREY, o=0)

    # 10 task bars (start as System S: [5, 0, ..., 0], morph to System R: [3,3,3,3,2,3,3,2,3,3])
    for i, sv in enumerate(sys_s):
        bx = x0 + i * (bw + gap)
        bh = max(sv * lv_h, 3.0)
        sc.rect(f'tb-{i}', bx, y0 - bh, bw, bh,
                fill=BLUE if sv > 0 else DIM, rx=3, o=0)

    # Horizontal general-rating threshold line across the 10 tasks
    sc.line('gen-ln', 58, Y(s_gen), 372, Y(s_gen), color=RED, sw=2.2, dash='5 3', o=0)

    # Takeaway bar
    sc.rect('tbar', 12, 236, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 259,
            bi('Generality needs breadth; labels shift with the rule',
               '通用性看跨任务广度，而评级标签取决于所选门槛'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: System S hits superhuman Level 5 on 1 task and 0 on the rest
    s1 = {'ax-y': {'o': 1}, 'ax-x': {'o': 1}, 'y-hdr': {'o': 1}, 'x-hdr': {'o': 1},
          'tb-0': {'o': 1, 'fill': YELLOW}}
    for lv in (lv0, lv1, lv2, lv3, lv4, lv5):
        s1[f'yl-{lv}'] = {'o': 1}
    for i in range(1, n_tasks):
        s1[f'tb-{i}'] = {'o': 1}
    sc.change(bi(f'Invented example: System S is superhuman (Level {s_peak}) on one task and has no skill (Level {s_gen}) on all the others.',
                 f'虚构例子：系统 S 在一项任务上是超人水平（第 {s_peak} 级），在其余所有任务上都没有能力（第 {s_gen} 级）。'), s1)

    # Step 2: General rating requires "most tasks" -> System S stays at general Level 0 (Narrow AI)
    sc.change(bi(f'A general rating asks how well a system does on most tasks. So one Level {s_peak} peak still gives System S a general Level {s_gen}.',
                 f'通用评级看的是大多数任务上的表现。所以只有 1 项到第 {s_peak} 级，系统 S 的通用等级仍是 {s_gen} 级。'), {
        'tb-0': {'fill': BLUE},
        'gen-ln': {'o': 1, 'stroke': YELLOW},
        'st-box': {'o': 1, 'stroke': YELLOW},
        'st-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Morph bars to broad System R ([3,3,3,3,2,3,3,2,3,3]) -> at 70% rule, rates Level 3 (Expert)
    s3 = {'gen-ln': {'y1': Y(r_70), 'y2': Y(r_70), 'stroke': YELLOW},
          'st-box': {'stroke': YELLOW},
          'st-txt': {'text': bi(f'R ({pct_70}% rule): Level {r_70} Expert',
                                f'系统 R（{pct_70}% 门槛）：第 {r_70} 级专家'),
                     'fill': YELLOW}}
    for i, rv in enumerate(sys_r):
        bh = rv * lv_h
        s3[f'tb-{i}'] = {'y': y0 - bh, 'height': bh,
                         'fill': TEAL if rv >= 3 else PURPLE}
    sc.change(bi(f'System R reaches Level 3 on {n_r3} tasks and Level 2 on two. If "most" means {pct_70}% of tasks, its general rating is Expert.',
                 f'系统 R 在 {n_r3} 项达第 3 级、两项达第 2 级；若“大多数”取 {pct_70}%，其通用评级为专家级。'), s3)

    # Step 4: Tighten "most tasks" from 70% to 90% -> same bars drop from Level 3 Expert to Level 2 Competent!
    s4 = {'gen-ln': {'y1': Y(r_90), 'y2': Y(r_90), 'stroke': YELLOW},
          'st-box': {'stroke': YELLOW},
          'st-txt': {'text': bi(f'R ({pct_90}% rule): Level {r_90} Competent',
                                f'系统 R（{pct_90}% 门槛）：第 {r_90} 级胜任'),
                     'fill': YELLOW}}
    for i, rv in enumerate(sys_r):
        if rv == 2:
            s4[f'tb-{i}'] = {'fill': YELLOW}
    sc.change(bi(f'Tighten "most" from {pct_70}% to {pct_90}%: the very same scores now rate Level {r_90} (Competent) instead of Level {r_70} (Expert).',
                 f'把“大多数”从 {pct_70}% 收紧到 {pct_90}%：完全相同的分数，评级从第 {r_70} 级（专家）变成第 {r_90} 级（胜任）。'), s4)

    # Step 5: Takeaway
    s5 = {'gen-ln': {'stroke': PURPLE},
          'st-box': {'stroke': DIM}, 'st-txt': {'fill': PURPLE},
          'tbar': {'o': 1}, 'ttxt': {'o': 1}}
    for i, rv in enumerate(sys_r):
        if rv == 2:
            s5[f'tb-{i}'] = {'fill': PURPLE}
    sc.change(bi('In this invented example, a general rating needs breadth as well as depth, and it changes with how "most tasks" is defined.',
                 '在这个虚构的例子里，通用评级既看深度也看广度，而且会随“大多数任务”怎么定义而变化。'), s5)

    return sc


dims['depth-vs-breadth-levels'] = scene_depth_vs_breadth_levels().write(
    OUT, 'depth-vs-breadth-levels'
)
print(json.dumps(dims))
