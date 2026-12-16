import json, sys
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('population-based-training')
step_fn = ns['step']
loss_fn = ns['loss']
exploit_fn = ns['exploit']
train_fn = ns['train']

# Record step-by-step trajectories for both control (no PBT) and PBT
def trace_trajectories(use_pbt):
    workers = [dict(id=i, rate=r, cost=0, state=dict(w=F(0), v=F(0), age=0))
               for i, r in enumerate((F(1, 20), F(1, 10), F(2, 5)))]
    hist = [[0.0] for _ in range(3)]
    for i, w in enumerate(workers):
        for _ in range(3):
            step_fn(w)
            hist[i].append(float(w['state']['w']))
    mid_workers = deepcopy(workers)
    if use_pbt:
        best = min(workers, key=lambda w: (loss_fn(w), w['id']))
        worst = max(workers, key=lambda w: (loss_fn(w), -w['id']))
        exploit_fn(worst, best)
    post_copy = deepcopy(workers)
    second_hist = [[float(w['state']['w'])] for w in workers]
    for i, w in enumerate(workers):
        for _ in range(3):
            step_fn(w)
            second_hist[i].append(float(w['state']['w']))
    total_steps = sum(w['cost'] for w in workers)
    return hist, second_hist, mid_workers, post_copy, workers, total_steps

r1_ctrl, r2_ctrl, mid_w, _, end_ctrl, steps_ctrl = trace_trajectories(False)
r1_pbt, r2_pbt, _, inherited_w, end_pbt, steps_pbt = trace_trajectories(True)

w3_slow = r1_pbt[0][-1]       # 0.202625
w3_mid = r1_pbt[1][-1]        # 0.386
w3_fast = r1_pbt[2][-1]       # 1.124
copied_v = float(inherited_w[0]['state']['v'])   # 0.284
new_rate = float(inherited_w[0]['rate'])         # 0.48
old_fast_rate = float(mid_w[2]['rate'])          # 0.4
w6_fast = r2_ctrl[2][-1]      # 1.085444
w6_child = r2_pbt[0][-1]      # 1.048341792
target_w = 1.0

OUT = R / 'public' / 'anim' / 'population-based-training'


def scene_inherit_and_retune():
    sc = Scene(bi('Replacing a slow run by copying and retuning',
                  '用领先状态替换落后训练并微调步幅'), h=256)

    ax = Axes(sc, 'ax', x=46, y=24, w=234, h=182,
              xlim=(0, 6), ylim=(-0.05, 1.30),
              xticks=[0, 2, 4, 6], yticks=[0, 0.5, 1.0],
              xlabel=bi('update step', '更新步数'),
              ylabel='w', shown=False)

    # Target line w = 1
    sc.line('target-ln', ax.X(0), ax.Y(target_w), ax.X(6), ax.Y(target_w),
            stroke=GREY, width=1.4, dash='4 3', o=0)
    sc.text('lbl-target', 290, 96, bi('target: 1.0', '目标：1.0'),
            size=13, fill=GREY, anchor='start', o=0)

    # Round 1 polylines (steps 0..3)
    xs_r1 = [0, 1, 2, 3]
    sc.polyline('r1-slow', ax.pts(xs_r1, r1_pbt[0]), stroke=RED, width=2.3, o=0)
    sc.polyline('r1-mid', ax.pts(xs_r1, r1_pbt[1]), stroke=GREY, width=2.0, o=0)
    sc.polyline('r1-fast', ax.pts(xs_r1, r1_pbt[2]), stroke=BLUE, width=2.4, o=0)

    sc.circle('p3-slow', ax.X(3), ax.Y(w3_slow), 4.6, fill=RED, o=0)
    sc.circle('p3-mid', ax.X(3), ax.Y(w3_mid), 4.2, fill=GREY, o=0)
    sc.circle('p3-fast', ax.X(3), ax.Y(w3_fast), 5.0, fill=BLUE, o=0)

    # Copy jump arrow at step 3 (from slow 0.203 up to leader 1.124)
    sc.arrow('jump-arr', ax.X(3), ax.Y(w3_slow) - 7, ax.X(3), ax.Y(w3_fast) + 8,
             stroke=YELLOW, width=2.2, dash='3 3', o=0)

    # Round 2 polylines (steps 3..6)
    xs_r2 = [3, 4, 5, 6]
    sc.polyline('r2-slow-ghost', ax.pts(xs_r2, r2_ctrl[0]), stroke=DIM, width=1.7, dash='3 3', o=0)
    sc.polyline('r2-mid', ax.pts(xs_r2, r2_pbt[1]), stroke=DIM, width=1.8, o=0)
    sc.polyline('r2-fast', ax.pts(xs_r2, r2_pbt[2]), stroke=BLUE, width=2.3, o=0)
    sc.polyline('r2-child', ax.pts(xs_r2, r2_pbt[0]), stroke=TEAL, width=2.6, o=0)

    sc.circle('p6-fast', ax.X(6), ax.Y(w6_fast), 4.8, fill=BLUE, o=0)
    sc.circle('p6-child', ax.X(6), ax.Y(w6_child), 5.4, fill=TEAL, o=0)

    # Right-side readout labels (x >= 290, completely clear of plot lines)
    sc.text('lbl-fast', 290, 42, f'{old_fast_rate:g}: {w6_fast:.3f}',
            size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-child', 290, 68, f'{new_rate:g}: {w6_child:.3f} ✓',
            size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.text('lbl-copy', 290, 152, bi(f'rate → {new_rate:g}', f'步幅 → {new_rate:g}'),
            size=13, fill=YELLOW, anchor='start', weight=700, o=0)
    sc.text('lbl-slow', 290, 180, bi(f'slow: {w3_slow:.2f} ×', f'最慢：{w3_slow:.2f} ×'),
            size=13, fill=RED, anchor='start', weight=700, o=0)

    # Step 1: Three runs take 3 steps from 0 toward 1
    s1 = ax.show(1)
    s1.update({
        'target-ln': {'o': 1}, 'lbl-target': {'o': 1},
        'r1-slow': {'o': 1}, 'r1-mid': {'o': 1}, 'r1-fast': {'o': 1},
        'p3-slow': {'o': 1, 'fill': YELLOW},
        'p3-mid': {'o': 1},
        'p3-fast': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Three runs start at 0 aiming for target {target_w:.0f} with different rates. After 3 steps, the fastest leads at {w3_fast:.2f}.',
                 f'三条训练从 0 出发奔向目标 {target_w:.0f}，步幅各不相同。3 步后最快的一条以 {w3_fast:.2f} 领先。'), s1)

    # Step 2: Slowest run at 0.20 copies leader's checkpoint (including momentum 0.284) and tunes rate to 0.48
    sc.change(bi(f'At step 3, the lagging run ({w3_slow:.2f}) copies the leader (including momentum {copied_v:.3f}) and nudges rate to {new_rate:g}.',
                 f'第 3 步时，落后训练（{w3_slow:.2f}）复制领先者的状态（含动量 {copied_v:.3f}），并把步幅调到 {new_rate:g}。'), {
        'p3-slow': {'fill': RED},
        'p3-fast': {'fill': YELLOW, 'r': 6.0},
        'jump-arr': {'o': 1, 'stroke': YELLOW},
        'lbl-slow': {'o': 1},
        'lbl-copy': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Compare unmodified paths over steps 3..6 -> fast donor ends at 1.085
    sc.change(bi(f'Without copying, the original leader finishes step 6 at {w6_fast:.3f}, while the abandoned slow path lags far behind.',
                 f'若不复制接力，原领先者在第 6 步停在 {w6_fast:.3f}，而被放弃的慢路径仍远远落后。'), {
        'p3-fast': {'fill': BLUE, 'r': 5.0},
        'jump-arr': {'stroke': DIM},
        'lbl-copy': {'fill': GREY},
        'r2-slow-ghost': {'o': 1},
        'r2-mid': {'o': 1},
        'r2-fast': {'o': 1, 'stroke': YELLOW},
        'p6-fast': {'o': 1, 'fill': YELLOW},
        'lbl-fast': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Cloned & retuned child finishes steps 3..6 closer to 1 at 1.048
    sc.change(bi(f'Continuing from the copied state with rate {new_rate:g} reaches {w6_child:.3f}—closer to {target_w:.0f} in the same {steps_pbt} total steps.',
                 f'从复制状态以 {new_rate:g} 步幅续训到达 {w6_child:.3f}，在相同的 {steps_pbt} 步总预算内更贴近 {target_w:.0f}。'), {
        'r2-fast': {'stroke': BLUE},
        'p6-fast': {'fill': BLUE},
        'lbl-fast': {'fill': BLUE},
        'r2-child': {'o': 1, 'stroke': YELLOW},
        'p6-child': {'o': 1, 'fill': YELLOW},
        'lbl-child': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy example, copying a strong run midway and tweaking its rate beat letting every run finish alone.',
                 '在这个玩具例子里，中途复制强者并微调步幅，比让每条训练各自跑完更好。'), {
        'r2-child': {'stroke': TEAL},
        'p6-child': {'fill': TEAL},
        'lbl-child': {'fill': TEAL},
    })

    return sc


dims = {'inherit-and-retune': scene_inherit_and_retune().write(OUT, 'inherit-and-retune')}
print(json.dumps(dims))
