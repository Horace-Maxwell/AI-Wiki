import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('state-space-models')
u = ns['u']
y, _ = ns['scan'](u)
k = ns['impulse_kernel'](len(u))
direct = np.convolve(u, k)[:len(u)]
first, saved = ns['scan'](u[:4])
second, _ = ns['scan'](u[4:], saved)
reset, _ = ns['scan'](u[4:])

n_steps = len(u)
n_state = len(ns['A'])
u0, u1, u2, u3 = float(u[0]), float(u[1]), float(u[2]), float(u[3])
y0, y1, y2 = float(y[0]), float(y[1]), float(y[2])
k0, k1, k2 = float(k[0]), float(k[1]), float(k[2])
err = float(np.max(np.abs(reset - y[4:])))

OUT = R / 'public' / 'anim' / 'state-space-models'
dims = {}


def scene_recurrence_convolution_and_state():
    sc = Scene(bi('One memory, two ways to compute outputs',
                  '一份状态记忆，两种等价算法'), h=256)

    ax = Axes(sc, 'ax', x=52, y=84, w=326, h=130,
              xlim=(-0.3, 7.3), ylim=(-0.75, 1.35),
              xticks=[0, 1, 2, 3, 4, 5, 6, 7], yticks=[-0.5, 0.0, 0.5, 1.0],
              xlabel=bi('step', '步数'), shown=False)

    # Top input strip aligned with ax.X(t)
    y_u0 = 42.0
    u_scale = 12.0
    sc.line('u-base', ax.x, y_u0, ax.x + ax.w, y_u0, stroke=DIM, width=1.2, o=0)
    for t_idx, val in enumerate(u.tolist()):
        xp = ax.X(t_idx)
        yp = y_u0 - val * u_scale
        sc.line(f'u-st-{t_idx}', xp, y_u0, xp, yp, stroke=BLUE, width=2.4, o=0)
        sc.circle(f'u-pt-{t_idx}', xp, yp, 3.2, fill=BLUE, o=0)

    # Zero reference line on output axes
    sc.line('y-zero', ax.x, ax.Y(0.0), ax.x + ax.w, ax.Y(0.0), stroke=DIM, width=1.1, dash='3 3', o=0)

    # Path 1: recurrence polyline
    ts_all = list(range(n_steps))
    sc.polyline('rec-line', ax.pts(ts_all, y.tolist()), color=BLUE, sw=2.4, o=0)

    # Path 2: convolution points landing on the exact same outputs
    for t_idx, val in enumerate(direct.tolist()):
        sc.circle(f'conv-pt-{t_idx}', ax.X(t_idx), ax.Y(val), 4.2, fill=TEAL, o=0)

    # Chunk split divider and zero-reset second chunk curve
    ts_c2 = [4, 5, 6, 7]
    sc.line('split', ax.X(3.5), ax.Y(-0.70), ax.X(3.5), ax.Y(0.68), stroke=GREY, width=1.4, dash='4 3', o=0)
    sc.polyline('rst-line', ax.pts(ts_c2, reset.tolist()), color=RED, sw=2.2, dash='5 3', o=0)
    for idx, t_idx in enumerate(ts_c2):
        sc.circle(f'rst-pt-{t_idx}', ax.X(t_idx), ax.Y(float(reset[idx])), 3.6, fill=RED, o=0)

    # Gap segment at t = 4 showing the 0.3823 reset discrepancy
    sc.line('gap-4', ax.X(4), ax.Y(float(y[4])), ax.X(4), ax.Y(float(reset[0])),
            stroke=YELLOW, width=2.2, o=0)

    # Text labels placed in guaranteed clear areas
    sc.text('u-lbl', 10, y_u0 + 4, bi('input', '输入'), size=13, color=BLUE, anchor='start', weight=600, o=0)
    sc.text('y-lbl', 52, 74, bi('output', '输出'), size=13, color=GREY, anchor='start', weight=600, o=0)
    sc.text('lbl-ok', 306, 96, bi('step-by-step state', '逐步状态递推'), size=13, color=TEAL, weight=700, o=0)
    sc.text('lbl-err', 306, 116, bi(f'reset × (off {err:.2f})', f'清零 ×（差 {err:.2f}）'),
            size=13, color=RED, weight=700, o=0)

    # Step 1: Reveal the 8 inputs and axes
    s1 = ax.show(1)
    s1.update({'u-base': {'o': 1}, 'u-lbl': {'o': 1, 'fill': YELLOW}, 'y-lbl': {'o': 1}, 'y-zero': {'o': 1}})
    for t_idx in range(n_steps):
        s1[f'u-st-{t_idx}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'u-pt-{t_idx}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Eight inputs arrive one after another, starting with {u0:.0f}, {u1:.0f}, {u2:.0f} and {u3:.0f}.',
                 f'八个输入按时间先后到达，前四步依次为 {u0:.0f}、{u1:.0f}、{u2:.0f} 和 {u3:.0f}。'), s1)

    # Step 2: Path 1 — step-by-step hidden memory produces the output curve
    s2 = {'u-lbl': {'fill': BLUE}, 'rec-line': {'o': 1, 'stroke': YELLOW}, 'lbl-ok': {'o': 1, 'fill': YELLOW}}
    for t_idx in range(n_steps):
        s2[f'u-st-{t_idx}'] = {'stroke': BLUE}
        s2[f'u-pt-{t_idx}'] = {'fill': BLUE}
    sc.change(bi(f'First path: update a {n_state}-number memory at each step to read out {y0:.2f}, {y1:.2f}, {y2:.2f} and so on.',
                 f'算法一：每步更新含 {n_state} 个数的记忆，依次读出 {y0:.2f}、{y1:.2f}、{y2:.2f} 等输出。'), s2)

    # Step 3: Path 2 — fixed sliding filter weights give the exact same outputs
    s3 = {
        'rec-line': {'stroke': TEAL},
        'lbl-ok': {'fill': YELLOW, 'text': bi('state = filter ✓', '递推 = 卷积 ✓')},
    }
    for t_idx in range(n_steps):
        s3[f'conv-pt-{t_idx}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Second path: slide fixed echo weights ({k0:.2f}, {k1:.2f}, {k2:.2f}, …) over past inputs for the exact same points.',
                 f'算法二：用固定权重（{k0:.2f}、{k1:.2f}、{k2:.2f}…）直接加权历史输入，输出完全重合。'), s3)

    # Step 4: Chunk split — resetting state to zero loses history by 0.38
    s4 = {
        'lbl-ok': {'fill': TEAL},
        'split': {'o': 1, 'stroke': YELLOW},
        'rst-line': {'o': 1, 'stroke': YELLOW},
        'gap-4': {'o': 1},
        'lbl-err': {'o': 1, 'fill': YELLOW},
    }
    for t_idx in range(n_steps):
        s4[f'conv-pt-{t_idx}'] = {'fill': TEAL}
    for t_idx in ts_c2:
        s4[f'rst-pt-{t_idx}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Splitting at step 4 only matches if that memory is kept; resetting it to zero shifts output by {err:.2f}.',
                 f'从第 4 步分块时必须保留记忆；若清零重来，输出最多会偏离 {err:.2f}。'), s4)

    # Step 5: Final takeaway frame
    s5 = {
        'split': {'stroke': GREY},
        'rst-line': {'stroke': RED},
        'gap-4': {'stroke': RED},
        'lbl-err': {'fill': RED},
    }
    for t_idx in ts_c2:
        s5[f'rst-pt-{t_idx}'] = {'fill': RED}
    sc.change(bi('Fixed linear rules let a model filter a whole sequence at once, or continue step by step from one compact memory.',
                 '固定线性规则既能一次并行处理整段输入，也能靠一小份状态记忆逐步续算。'), s5)

    return sc


dims['recurrence-convolution-and-state'] = scene_recurrence_convolution_and_state().write(OUT, 'recurrence-convolution-and-state')
print(json.dumps(dims))
