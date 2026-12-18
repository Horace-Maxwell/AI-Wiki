import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('curriculum-learning')
train = ns['train']
SCHEDULE = ns['SCHEDULE']

cur_rec, cost = train(SCHEDULE)
ctl_rec, _ = train([F(1)] * len(SCHEDULE))

th_opt = 0.1
th_easy = 1.0

c_s4 = float(cur_rec[3][0])     # after 4 easy-only steps: 0.3439
c_s8 = float(cur_rec[7][0])     # after ramp steps 5-8: ~0.1753
c_s12 = float(cur_rec[11][0])   # after 12 steps: ~0.1088

f_s4 = float(ctl_rec[3][0])     # ~0.0938
f_s8 = float(ctl_rec[7][0])     # ~0.0996
f_s12 = float(ctl_rec[11][0])   # ~0.1000

OUT = R / 'public' / 'anim' / 'curriculum-learning'
dims = {}


def scene_parameter_detour():
    sc = Scene(bi('When easy-first pulls a model the wrong way',
                  '先练简单样本反而把参数拉偏'), h=288)

    t_opt, t_easy = th_opt, th_easy
    c4, c8, c12 = c_s4, c_s8, c_s12
    f4, f8, f12 = f_s4, f_s8, f_s12
    n_tot = len(SCHEDULE)

    # Top stage indicator
    sc.rect('sbg', 44, 12, 312, 28, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('stx', 200, 31,
            bi('Start: parameter θ = 0 (equal 12-step budget)', '起点：参数 θ = 0（相同 12 步预算）'),
            size=13, fill=WHITE, weight=700, o=0)

    # Horizontal parameter axis from 0.0 to 1.0 across x = 44..356
    lx0, lx1 = 44, 356
    def px(v):
        return lx0 + v * (lx1 - lx0)

    y_axis = 216
    sc.line('paxis', lx0, y_axis, lx1, y_axis, stroke=GREY, width=2.0, o=0)
    for mk in (0.0, 0.5, 1.0):
        sc.line(f'tk-{int(mk*10)}', px(mk), y_axis - 4, px(mk), y_axis + 4, stroke=GREY, width=1.5, o=0)
        lbl = '0' if mk == 0 else ('1' if mk == 1 else '0.5')
        sc.text(f'tl-{int(mk*10)}', px(mk), y_axis + 22, lbl, size=13, fill=GREY, o=0)

    # Goal lines: True target optimum at 0.10 (TEAL), Easy-only decoy optimum at 1.00 (RED)
    sc.line('g-true', px(t_opt), 64, px(t_opt), y_axis, stroke=TEAL, width=1.8, dash='4 3', o=0)
    sc.text('gl-true', px(t_opt), 56,
            bi(f'true goal {t_opt:.1f}', f'真正最优 {t_opt:.1f}'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.line('g-easy', px(t_easy), 64, px(t_easy), y_axis, stroke=RED, width=1.8, dash='4 3', o=0)
    sc.text('gl-easy', px(t_easy), 56,
            bi('easy-only 1', '仅简单项 1'),
            size=13, fill=RED, anchor='end', weight=700, o=0)

    # Two racing tracks:
    # Track 1 (y = 108): Curriculum (easy first)
    y_cur = 108
    lbl_x0 = px(t_opt) + 8
    sc.line('tr-cur', lx0, y_cur, lx1, y_cur, stroke=DIM, width=1.4, o=0)
    sc.circle('d-cur', px(0.0), y_cur, 6.5, fill=PURPLE, o=0)
    sc.text('l-cur', lbl_x0, y_cur - 12,
            bi('easy-first: 0.00', '先易后难: 0.00'),
            size=13, fill=PURPLE, anchor='start', weight=700, o=0)
    # Detour ghost marker at 0.34
    sc.circle('g-detour', px(c4), y_cur, 4.5, fill='none', stroke=RED, sw=1.5, o=0)

    # Track 2 (y = 166): Full-task control from start
    y_ctl = 166
    sc.line('tr-ctl', lx0, y_ctl, lx1, y_ctl, stroke=DIM, width=1.4, o=0)
    sc.circle('d-ctl', px(0.0), y_ctl, 6.5, fill=TEAL, o=0)
    sc.text('l-ctl', lbl_x0, y_ctl - 12,
            bi('balanced: 0.00', '全程均衡: 0.00'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.text('foot', 200, 268,
            bi('Parameter θ position along [0, 1]', '参数 θ 在 [0, 1] 区间上的位置'),
            size=13, fill=GREY, o=0)

    # Step 1: Conflicting goals — true optimum at 0.1 vs easy-only optimum at 1
    sc.change(bi(f'In this made-up two-example task, both runs start at 0: the full task aims for {t_opt:.1f}, while the easy item alone pulls toward 1.',
                 f'在这个双样本虚构任务里，两组都从 0 出发：完整任务的真正最优在 {t_opt:.1f}，而仅看简单样本会拉向 1。'), {
        'sbg': {'o': 1}, 'stx': {'o': 1},
        'paxis': {'o': 1}, 'tk-0': {'o': 1}, 'tl-0': {'o': 1},
        'tk-5': {'o': 1}, 'tl-5': {'o': 1}, 'tk-10': {'o': 1}, 'tl-10': {'o': 1},
        'g-true': {'o': 1, 'stroke': YELLOW}, 'gl-true': {'o': 1, 'fill': YELLOW},
        'g-easy': {'o': 1, 'stroke': YELLOW}, 'gl-easy': {'o': 1, 'fill': YELLOW},
        'tr-cur': {'o': 1}, 'd-cur': {'o': 1}, 'l-cur': {'o': 1},
        'tr-ctl': {'o': 1}, 'd-ctl': {'o': 1}, 'l-ctl': {'o': 1},
        'foot': {'o': 1},
    })

    # Step 2: Steps 1–4 — easy-only curriculum overshoots 0.10 all the way to 0.34!
    sc.change(bi(f'Four easy-only steps pull the curriculum right past {t_opt:.1f} to {c4:.2f}, while the balanced run nears the goal at {f4:.3f}.',
                 f'前四步只练简单样本，反而把课程组拉过 {t_opt:.1f} 跑到 {c4:.2f}，而均衡对照组已逼近 {f4:.3f}。'), {
        'g-true': {'stroke': TEAL}, 'gl-true': {'fill': TEAL},
        'g-easy': {'stroke': RED}, 'gl-easy': {'fill': RED},
        'sbg': {'stroke': YELLOW},
        'stx': {'text': bi('Step 4 of 12: easy-only detour', '第 4 / 12 步：只练简单项导致跑偏'), 'fill': YELLOW},
        'd-cur': {'cx': px(c4), 'fill': YELLOW},
        'l-cur': {'x': px(c4) + 10, 'text': bi(f'easy-first: {c4:.2f} →', f'先易后难: {c4:.2f} →'), 'fill': YELLOW},
        'd-ctl': {'cx': px(f4)},
        'l-ctl': {'x': max(lbl_x0, px(f4) + 12), 'text': bi(f'balanced: {f4:.3f}', f'全程均衡: {f4:.3f}')},
    })

    # Step 3: Steps 5–8 — ramping in the harder item pulls curriculum back toward 0.18
    sc.change(bi(f'Phasing in the second example turns the curriculum back leftward to {c8:.2f}, while the balanced run sits at {f8:.3f}.',
                 f'逐步加入第二条样本后，课程组才掉头向左回到 {c8:.2f}，此时均衡对照组已达 {f8:.3f}。'), {
        'g-detour': {'o': 1},
        'stx': {'text': bi('Step 8 of 12: turning back', '第 8 / 12 步：加回难样本后掉头折返'), 'fill': YELLOW},
        'd-cur': {'cx': px(c8), 'fill': YELLOW},
        'l-cur': {'x': max(lbl_x0, px(c8) + 10), 'text': bi(f'← easy-first: {c8:.2f}', f'← 先易后难: {c8:.2f}'), 'fill': YELLOW},
        'd-ctl': {'cx': px(f8)},
        'l-ctl': {'x': max(lbl_x0, px(f8) + 12), 'text': bi(f'balanced: {f8:.3f}', f'全程均衡: {f8:.3f}')},
    })

    # Step 4: Step 12 — equal budget ends: curriculum at 0.109 vs balanced at 0.100
    sc.change(bi(f'At step {n_tot}, the balanced control lands right on {f12:.3f}, whereas the detour leaves easy-first behind at {c12:.3f}.',
                 f'同花 {n_tot} 步结束时，均衡对照组紧贴 {f12:.3f}，而绕了弯路的先易后难组仍停在 {c12:.3f}。'), {
        'sbg': {'stroke': DIM},
        'stx': {'text': bi(f'Step {n_tot}: equal budget finished', f'第 {n_tot} 步：相同预算结束对比'), 'fill': WHITE},
        'd-cur': {'cx': px(c12), 'fill': PURPLE},
        'l-cur': {'x': max(lbl_x0, px(c12) + 12), 'text': bi(f'easy-first: {c12:.3f}', f'先易后难: {c12:.3f}'), 'fill': PURPLE},
        'd-ctl': {'cx': px(f12), 'fill': YELLOW},
        'l-ctl': {'x': max(lbl_x0, px(f12) + 12), 'text': bi(f'balanced: {f12:.3f} ✓', f'全程均衡: {f12:.3f} ✓'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small run, easy-first wastes steps chasing the wrong goal—so always compare a curriculum with an equal-budget baseline.',
                 '在这个小例子里，先练简单样本反而浪费步数去追错误目标，因此课程学习必须与等预算基线对比。'), {
        'd-ctl': {'fill': TEAL},
        'l-ctl': {'fill': TEAL},
    })

    return sc


dims['parameter-detour'] = scene_parameter_detour().write(OUT, 'parameter-detour')
print(json.dumps(dims))
