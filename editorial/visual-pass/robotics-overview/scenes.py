import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('robotics-overview')
rollout = ns['rollout']
open_loop = ns['open_loop']
pd = ns['pd']
pd_with_context = ns['pd_with_context']
GOAL = ns['GOAL']
T_END = ns['T_END']

masses = (1.0, 0.5, 2.0)
ol = {m: rollout(m, 0.0, open_loop) for m in masses}
fb = {m: rollout(m, 0.0, pd) for m in masses}
cx = {m: rollout(m, 0.0, pd_with_context(m)) for m in masses}

OUT = R / 'public' / 'anim' / 'robotics-overview'
dims = {}


def scene_sliding_block_task_family():
    sc = Scene(bi('Why one fixed push is not a robot skill',
                  '为什么固定推力算不上机器人技能'), h=290)

    x0, x1 = 78.0, 344.0

    def X(val):
        return x0 + (val / 2.1) * (x1 - x0)

    # Target tolerance band around x = 1.0
    gx = X(GOAL)
    sc.rect('band', X(GOAL - 0.02) - 2, 24, 8, 174, fill='#1b3330', rx=2, o=0)
    sc.line('g-line', gx, 24, gx, 198, stroke=TEAL, width=1.8, dash='4 3', o=0)
    sc.text('g-lbl', gx, 16, bi(f'goal {GOAL:.0f}', f'目标 {GOAL:.0f}'),
            size=13, color=TEAL, weight=700, o=0)

    # Shared axis at y = 204
    sc.line('ax', x0, 204, x1, 204, stroke=GREY, width=1.5, o=0)
    for v in (0.0, 0.5, 1.0, 1.5, 2.0):
        tx = X(v)
        tid = str(v).replace('.', '')
        sc.line(f'tk-{tid}', tx, 204, tx, 209, stroke=GREY, width=1.4, o=0)
        sc.text(f'tl-{tid}', tx, 224, f'{v:g}', size=13, color=GREY, o=0)

    # Three lanes: 1 kg, 0.5 kg, 2 kg
    ys = {1.0: 54, 0.5: 110, 2.0: 166}
    bw, bh = 38, 26
    for m in masses:
        mid = str(m).replace('.', '')
        y = ys[m]
        sc.line(f'tr-{mid}', x0, y, x1, y, stroke=DIM, width=1.4, o=0)
        sc.text(f'ml-{mid}', 66, y + 5, f'{m:g} kg', size=13, color=GREY, anchor='end', weight=700, o=0)
        sc.rect(f'b-{mid}', X(0) - bw / 2, y - bh / 2, bw, bh,
                fill='#172136', stroke=BLUE, sw=2, rx=5, o=0)
        sc.text(f'v-{mid}', X(0), y - 20, '', size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 238, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 261,
            bi('Feedback fixes drift; task context adapts the push',
               '反馈纠正偏差，结合任务条件才能适应变化'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 1 kg block under open-loop plan lands at 1.000
    x_1 = ol[1.0][0]
    s1 = {
        'band': {'o': 1}, 'g-line': {'o': 1}, 'g-lbl': {'o': 1},
        'ax': {'o': 1},
        'tr-10': {'o': 1}, 'ml-10': {'o': 1, 'fill': WHITE},
        'b-10': {'o': 1, 'x': X(x_1) - bw / 2, 'stroke': YELLOW},
        'v-10': {'o': 1, 'x': gx + 38, 'text': f'{x_1:.3f} ✓', 'fill': YELLOW},
    }
    for v in (0.0, 0.5, 1.0, 1.5, 2.0):
        tid = str(v).replace('.', '')
        s1[f'tk-{tid}'] = {'o': 1}
        s1[f'tl-{tid}'] = {'o': 1}
    sc.change(bi(f'In this toy example, a pre-set push slides a 1 kg block from 0 right onto target {GOAL:.0f}.',
                 f'在这个玩具例子中，预先算好的推力把 1 kg 木块从 0 刚好推到目标 {GOAL:.0f}。'), s1)

    # Step 2: Same blind plan fails on 0.5 kg (2.000) and 2 kg (0.500)
    x_05, x_20 = ol[0.5][0], ol[2.0][0]
    sc.change(bi(f'Keep the same blind push and other blocks miss: 0.5 kg shoots to {x_05:.3f}, while 2 kg stops at {x_20:.3f}.',
                 f'照搬同一套盲推，换块木头就失灵：0.5 kg 冲到 {x_05:.3f}，2 kg 只滑到 {x_20:.3f}。'), {
        'b-10': {'stroke': TEAL}, 'v-10': {'fill': TEAL},
        'tr-05': {'o': 1}, 'ml-05': {'o': 1, 'fill': YELLOW},
        'b-05': {'o': 1, 'x': X(x_05) - bw / 2, 'stroke': YELLOW},
        'v-05': {'o': 1, 'x': X(x_05) - 8, 'text': f'{x_05:.3f} ✗', 'fill': YELLOW},
        'tr-20': {'o': 1}, 'ml-20': {'o': 1, 'fill': YELLOW},
        'b-20': {'o': 1, 'x': X(x_20) - bw / 2, 'stroke': YELLOW},
        'v-20': {'o': 1, 'x': X(x_20), 'text': f'{x_20:.3f} ✗', 'fill': YELLOW},
    })

    # Step 3: Fixed-gain feedback watches error -> 0.5 kg (0.981 ok), 1 kg (0.992 ok), 2 kg (1.030 FAIL)
    f_1, f_05, f_20 = fb[1.0][0], fb[0.5][0], fb[2.0][0]
    sc.change(bi(f'Feedback watches the gap and saves 0.5 kg ({f_05:.3f}), though heavy 2 kg still overshoots to {f_20:.3f}.',
                 f'改用盯着误差调整的反馈后，0.5 kg 成功停在 {f_05:.3f}，但更重的 2 kg 仍超调到 {f_20:.3f}。'), {
        'ml-05': {'fill': WHITE}, 'ml-20': {'fill': WHITE},
        'b-10': {'x': X(f_1) - bw / 2, 'stroke': TEAL},
        'v-10': {'x': gx + 38, 'text': f'{f_1:.3f} ✓', 'fill': TEAL},
        'b-05': {'x': X(f_05) - bw / 2, 'stroke': YELLOW},
        'v-05': {'x': gx - 38, 'text': f'{f_05:.3f} ✓', 'fill': YELLOW},
        'b-20': {'x': X(f_20) - bw / 2, 'stroke': RED},
        'v-20': {'x': gx + 42, 'text': f'{f_20:.3f} ✗', 'fill': RED},
    })

    # Step 4: Context-scaled feedback lands all three at 0.992
    c_1, c_05, c_20 = cx[1.0][0], cx[0.5][0], cx[2.0][0]
    sc.change(bi(f'Scaling the feedback push by each block’s known mass lands every block at {c_20:.3f} on time.',
                 f'再按已知质量缩放反馈推力，三种木块全都按时停在 {c_20:.3f}。'), {
        'b-10': {'x': X(c_1) - bw / 2, 'stroke': YELLOW},
        'v-10': {'x': gx + 38, 'text': f'{c_1:.3f} ✓', 'fill': YELLOW},
        'b-05': {'x': X(c_05) - bw / 2, 'stroke': YELLOW},
        'v-05': {'x': gx + 38, 'text': f'{c_05:.3f} ✓', 'fill': YELLOW},
        'b-20': {'x': X(c_20) - bw / 2, 'stroke': YELLOW},
        'v-20': {'x': gx + 38, 'text': f'{c_20:.3f} ✓', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Working once is not a robot skill: real bodies meet changing tasks, so controllers need feedback and context.',
                 '成功一次还不算机器人技能：现实条件总在变，控制既要靠反馈纠偏，也要随任务调整。'), {
        'b-10': {'stroke': TEAL}, 'v-10': {'fill': TEAL},
        'b-05': {'stroke': TEAL}, 'v-05': {'fill': TEAL},
        'b-20': {'stroke': TEAL}, 'v-20': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['sliding-block-task-family'] = scene_sliding_block_task_family().write(
    OUT, 'sliding-block-task-family'
)
print(json.dumps(dims))
