import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('debugging-models')
np = ns['np']
fit_probe = ns['fit_probe']
evaluate = ns['evaluate']
x, y = ns['x'], ns['y']
hold_x, hold_y = ns['hold_x'], ns['hold_y']
good = ns['good']
stalled = ns['stalled']
high = ns['high']
reversed_labels = ns['reversed_labels']
constant_feature = ns['constant_feature']

n_steps = 12
loss0 = evaluate(np.zeros(2), x, y)  # 5.5


def trace(res):
    return [loss0] + [r['loss_after'] for r in res['history'][:n_steps]]


xs_t = list(range(n_steps + 1))
good_tr = trace(good)
stall_run = fit_probe(x, y, steps=n_steps, apply_update=False)
stall_tr = trace(stall_run)
const_tr = trace(constant_feature)
rev_tr = trace(reversed_labels)

good_hold = round(evaluate(good['weights'], hold_x, hold_y), 6) + 0.0
rev_hold = round(evaluate(reversed_labels['weights'], hold_x, hold_y), 1)
high_step1 = high['history'][0]['loss_after']  # 11.25
const_floor = round(constant_feature['loss'], 1)  # 5.0
prop_move = round(stalled['proposed_update_norm'], 2)
act_move = int(stalled['actual_update_norm'])

OUT = R / 'public' / 'anim' / 'debugging-models'
dims = {}


def scene_controlled_debugging_runs():
    sc = Scene(bi('One toy model under four controlled bugs',
                  '用受控小实验区分四种训练故障'), h=264)

    ax = Axes(sc, 'ax', x=44, y=34, w=236, h=170,
              xlim=(0, n_steps), ylim=(-0.4, 12.0),
              xticks=[0, 4, 8, 12], yticks=[0, 5, 10],
              xlabel=bi('training step', '训练步数'),
              ylabel=bi('loss', '损失'), shown=False)

    # Start-point collapsed polylines for smooth reveal animation
    p0 = (ax.X(0), ax.Y(loss0))

    pts_good = ax.pts(xs_t, good_tr)
    pts_stall = ax.pts(xs_t, stall_tr)
    pts_const = ax.pts(xs_t, const_tr)
    pts_high = [(ax.X(0), ax.Y(loss0)), (ax.X(1), ax.Y(high_step1))]
    pts_rev = ax.pts(xs_t, rev_tr)

    sc.polyline('c-good', [p0] * len(pts_good), color=TEAL, sw=2.5, o=0)
    sc.polyline('c-stall', [p0] * len(pts_stall), color=RED, sw=2.3, dash='5 3', o=0)
    sc.polyline('c-const', [p0] * len(pts_const), color=PURPLE, sw=2.3, o=0)
    sc.polyline('c-high', [p0, p0], color=RED, sw=2.5, o=0)
    sc.polyline('c-rev', pts_rev, color=BLUE, sw=2.2, dash='3 3', o=0)

    sc.circle('p-start', p0[0], p0[1], 4.5, fill=BLUE, o=0)
    sc.circle('p-high', ax.X(1), ax.Y(high_step1), 4.8, fill=RED, o=0)

    # Curve labels positioned cleanly away from segments
    sc.text('lbl-good', 202, 189,
            bi('✓ normal (→ ≈0)', '✓ 正常 (→ ≈0)'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('lbl-stall', 194, 113,
            bi(f'✕ no update ({loss0:g})', f'✕ 未更新 ({loss0:g})'),
            size=13, color=RED, weight=700, o=0)
    sc.text('lbl-const', 194, 150,
            bi(f'✕ wiped x ({const_floor:g})', f'✕ 特征全零 ({const_floor:g})'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('lbl-high', 76, 48,
            bi(f'✕ step 1 ({high_step1:g})', f'✕ 步长 1 ({high_step1:g})'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Right held-out check column
    sc.line('sep', 298, 28, 298, 206, color=DIM, sw=1.4, dash='3 3', o=0)
    sc.text('ho-hdr', 348, 22, bi('held-out', '留出检验'), size=13, color=GREY, weight=700, o=0)
    sc.line('ho-track', 318, ax.Y(10.0), 318, ax.Y(0.0), color=DIM, sw=1.5, o=0)

    sc.circle('ho-good', 318, ax.Y(good_hold), 5.2, fill=TEAL, o=0)
    sc.text('ho-good-lbl', 330, ax.Y(good_hold) + 4,
            bi('✓ ≈0', '✓ ≈0'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.line('rev-link', ax.X(n_steps), ax.Y(rev_tr[-1]), 314, ax.Y(rev_hold),
            color=RED, sw=1.5, dash='3 3', o=0)
    sc.circle('ho-rev', 318, ax.Y(rev_hold), 5.5, fill=RED, o=0)
    sc.text('ho-rev-lbl', 330, ax.Y(rev_hold) + 4,
            bi(f'✕ {rev_hold:g}', f'✕ {rev_hold:g}'),
            size=13, color=RED, weight=700, anchor='start', o=0)
    sc.text('ho-rev-sub', 330, ax.Y(rev_hold) + 23,
            bi('wrong y', '标签反转'),
            size=13, color=RED, anchor='start', o=0)

    # Step 1: Healthy run on y = 1 + 2x
    s1 = ax.show(1)
    s1.update({
        'p-start': {'o': 1},
        'c-good': {'o': 1, 'points': pts_str(pts_good), 'stroke': YELLOW},
        'lbl-good': {'o': 1, 'fill': YELLOW},
        'sep': {'o': 1}, 'ho-hdr': {'o': 1}, 'ho-track': {'o': 1},
        'ho-good': {'o': 1, 'fill': YELLOW}, 'ho-good-lbl': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(
        f'On four points following 1 + 2x, a healthy run drops from loss {loss0:g} toward zero, and scores almost 0 on held-out points.',
        f'在遵循 1 + 2x 的四个样本上，正常训练使损失从 {loss0:g} 降向零，留出点上的损失也几乎为 0。'
    ), s1)

    # Step 2: Skipped parameter update -> flat at 5.5
    sc.change(bi(
        f'Skip applying the weight update: proposed move is {prop_move:g} but actual change is {act_move}, leaving loss flat at {loss0:g}.',
        f'漏掉参数赋值时，拟议更新为 {prop_move:g}，实际变化却是 {act_move}，损失一直停在 {loss0:g}。'
    ), {
        'c-good': {'stroke': TEAL}, 'lbl-good': {'fill': TEAL},
        'ho-good': {'fill': TEAL}, 'ho-good-lbl': {'fill': TEAL},
        'c-stall': {'o': 1, 'points': pts_str(pts_stall), 'stroke': YELLOW},
        'lbl-stall': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Constant feature (x wiped to 0) -> stalls at 5.0
    sc.change(bi(
        f'Replace every input x with 0: the model can only predict the mean label 1, so loss stalls at {const_floor:g}.',
        f'把所有输入 x 变成 0 后，模型只能预测标签均值 1，损失降到 {const_floor:g} 就无法再降。'
    ), {
        'c-stall': {'stroke': RED}, 'lbl-stall': {'fill': RED},
        'c-const': {'o': 1, 'points': pts_str(pts_const), 'stroke': YELLOW},
        'lbl-const': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Learning rate 1 -> shoots up to 11.25
    sc.change(bi(
        f'Raise the step rate to 1: the slope overshoots and flips sign, jumping from {loss0:g} to {high_step1:g} in one step.',
        f'把学习率调到 1 时，斜率越过最优值并变号，仅一步就让损失从 {loss0:g} 跳到 {high_step1:g}。'
    ), {
        'c-const': {'stroke': PURPLE}, 'lbl-const': {'fill': PURPLE},
        'c-high': {'o': 1, 'points': pts_str(pts_high), 'stroke': YELLOW},
        'p-high': {'o': 1, 'fill': YELLOW},
        'lbl-high': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Reversed labels -> low training loss, held-out jumps to 10
    sc.change(bi(
        f'Reverse the labels: training loss still falls near 0, but held-out loss jumps to {rev_hold:g} because rows and labels were mispaired.',
        f'把标签顺序反转后，训练损失依然降向 0，但留出点损失飙到 {rev_hold:g}，暴露样本配错了标签。'
    ), {
        'c-high': {'stroke': RED}, 'p-high': {'fill': RED}, 'lbl-high': {'fill': RED},
        'c-rev': {'o': 1, 'stroke': YELLOW},
        'rev-link': {'o': 1, 'stroke': YELLOW},
        'ho-rev': {'o': 1, 'fill': YELLOW},
        'ho-rev-lbl': {'o': 1, 'fill': YELLOW},
        'ho-rev-sub': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi(
        'One training curve cannot name the bug: check data pairing, input variation, step rate, and actual weight movement in small tests.',
        '单看一条训练曲线猜不出病因：应在受控小实验里分别检查标签配对、特征变化、学习率与参数更新。'
    ), {
        'c-rev': {'stroke': BLUE},
        'rev-link': {'stroke': RED},
        'ho-rev': {'fill': RED},
        'ho-rev-lbl': {'fill': RED},
        'ho-rev-sub': {'fill': RED},
    })

    return sc


dims['controlled-debugging-runs'] = scene_controlled_debugging_runs().write(OUT, 'controlled-debugging-runs')
print(json.dumps(dims))
