import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('consistency-models')
info = ns['demo']()
exact_theta, _, _ = ns['train']('exact')
euler_theta, _, _ = ns['train']('euler')
model_fn = ns['model']

MU = float(ns['MU'])
VAR = float(ns['VAR'])
EPS = float(ns['EPS'])
END = float(ns['END'])
TIMES = [float(t) for t in ns['TIMES']]

v_target = float(info['epsilon_target_variance'])
v_euler = float(info['euler_teacher_moments'][1])
pair_zero = int(info['constant_pair_loss'])

OUT = R / 'public' / 'anim' / 'consistency-models'
dims = {}


def scene_boundary_and_jump():
    sc = Scene(bi('Jumping straight to the low-noise boundary',
                  '学习一步跳到低噪边界的映射'), h=296)

    ax = Axes(sc, 'ax', x=44, y=34, w=214, h=194,
              xlim=(0.0, 2.1), ylim=(-1.6, 3.0),
              xticks=[0, 1, 2], yticks=[-1, 1, 3],
              xlabel=bi('noise time t', '噪声时刻 t'),
              ylabel=bi('state x', '状态 x'), shown=False)

    # Exact +/- 1 sigma flow curves across TIMES
    hi_pts = [(t, MU + math.sqrt(VAR + t * t)) for t in TIMES]
    lo_pts = [(t, MU - math.sqrt(VAR + t * t)) for t in TIMES]
    x_hi_T, x_lo_T = hi_pts[-1][1], lo_pts[-1][1]
    x_hi_eps = float(model_fn(x_hi_T, END, exact_theta))
    x_lo_eps = float(model_fn(x_lo_T, END, exact_theta))
    x_hi_eul = float(model_fn(x_hi_T, END, euler_theta))
    x_lo_eul = float(model_fn(x_lo_T, END, euler_theta))

    sc.polyline('flow-hi', ax.pts([p[0] for p in hi_pts], [p[1] for p in hi_pts]),
                stroke=BLUE, width=2.0, o=0)
    sc.polyline('flow-lo', ax.pts([p[0] for p in lo_pts], [p[1] for p in lo_pts]),
                stroke=BLUE, width=2.0, o=0)

    # Boundary pin at t = EPS = 0.1
    sc.line('bnd-line', ax.X(EPS), ax.Y(-1.5), ax.X(EPS), ax.Y(2.85),
            stroke=PURPLE, width=1.8, dash='4 3', o=0)
    sc.text('bnd-lbl', ax.X(EPS) + 5, ax.Y(2.78),
            bi(f'pin t = {EPS:.1f}', f'锚定 t = {EPS:.1f}'),
            size=13, fill=PURPLE, anchor='start', weight=700, o=0)

    # Flat constant collapse line at MU = 0.7
    sc.line('flat-line', ax.X(EPS), ax.Y(MU), ax.X(END), ax.Y(MU),
            stroke=RED, width=1.6, dash='3 3', o=0)
    sc.text('flat-lbl', ax.X(1.32), ax.Y(MU) - 9,
            bi(f'{MU:.1f} ✗', f'{MU:.1f} ✗'),
            size=13, fill=RED, weight=700, o=0)

    # Endpoints and starting dots
    sc.circle('st-hi', ax.X(END), ax.Y(x_hi_T), 4.8, fill=BLUE, o=0)
    sc.circle('st-lo', ax.X(END), ax.Y(x_lo_T), 4.8, fill=BLUE, o=0)
    sc.circle('ep-hi', ax.X(EPS), ax.Y(x_hi_eps), 5.2, fill=TEAL, o=0)
    sc.circle('ep-lo', ax.X(EPS), ax.Y(x_lo_eps), 5.2, fill=TEAL, o=0)

    # Direct one-step jump arrows (exact vs Euler)
    sc.arrow('jmp-hi', ax.X(END) - 3, ax.Y(x_hi_T), ax.X(EPS) + 6, ax.Y(x_hi_eps),
             stroke=TEAL, width=2.3, o=0)
    sc.arrow('jmp-lo', ax.X(END) - 3, ax.Y(x_lo_T), ax.X(EPS) + 6, ax.Y(x_lo_eps),
             stroke=TEAL, width=2.3, o=0)

    sc.arrow('eul-hi', ax.X(END) - 3, ax.Y(x_hi_T), ax.X(EPS) + 6, ax.Y(x_hi_eul),
             stroke=RED, width=2.1, dash='4 3', o=0)
    sc.arrow('eul-lo', ax.X(END) - 3, ax.Y(x_lo_T), ax.X(EPS) + 6, ax.Y(x_lo_eul),
             stroke=RED, width=2.1, dash='4 3', o=0)
    sc.circle('eu-hi', ax.X(EPS), ax.Y(x_hi_eul), 4.5, fill=RED, o=0)
    sc.circle('eu-lo', ax.X(EPS), ax.Y(x_lo_eul), 4.5, fill=RED, o=0)

    # Right panel: endpoint variance comparison bars (0.37 vs 0.29)
    sc.text('vhdr', 332, 32, bi('Endpoint spread', '终点方差'), size=13, fill=GREY, weight=700, o=0)
    yb, v_scale = 228, 360.0  # 0.37 * 360 = 133 px
    sc.line('vbase', 278, yb, 386, yb, stroke=GREY, width=1.5, o=0)

    c1, c2, bw = 306, 360, 34
    h_ex, h_eu = v_target * v_scale, v_euler * v_scale
    sc.rect('b-ex', c1 - bw / 2, yb - h_ex, bw, h_ex, fill=TEAL, rx=4, o=0)
    sc.text('v-ex', c1, yb - h_ex - 8, f'{v_target:.2f} ✓', size=13, fill=TEAL, weight=700, o=0)
    sc.text('l-ex', c1, yb + 19, bi('exact', '精确'), size=13, fill=GREY, o=0)

    sc.rect('b-eu', c2 - bw / 2, yb - h_eu, bw, h_eu, fill=RED, rx=4, o=0)
    sc.text('v-eu', c2, yb - h_eu - 8, f'{v_euler:.2f}', size=13, fill=RED, weight=700, o=0)
    sc.text('l-eu', c2, yb + 19, bi('Euler', '欧拉'), size=13, fill=GREY, o=0)

    # Step 1: Curved multi-step flow paths from t = 2 to t = 0.1
    s1 = ax.show(1)
    s1.update({
        'flow-hi': {'o': 1, 'stroke': YELLOW},
        'flow-lo': {'o': 1, 'stroke': YELLOW},
        'st-hi': {'o': 1}, 'st-lo': {'o': 1},
        'ep-hi': {'o': 1, 'fill': YELLOW}, 'ep-lo': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up Gaussian example, noisy points at time {int(END)} take many small steps along curves to reach time {EPS:.1f}.',
                 f'在这个高斯虚构例子里，时刻 {int(END)} 的带噪点要沿曲线走许多小步，才能到达时刻 {EPS:.1f}。'), s1)

    # Step 2: Flat collapse at 0.7 vs boundary pin at t = 0.1
    sc.change(bi(f'A flat line at {MU:.1f} gives {pair_zero} pair mismatch yet loses all spread; pinning values at time {EPS:.1f} blocks that collapse.',
                 f'若全映到常数 {MU:.1f}，相邻差虽为 {pair_zero} 却丢光变化；把时刻 {EPS:.1f} 锚定为原值才能防止塌缩。'), {
        'flow-hi': {'stroke': BLUE, 'o': 0.45},
        'flow-lo': {'stroke': BLUE, 'o': 0.45},
        'ep-hi': {'fill': TEAL}, 'ep-lo': {'fill': TEAL},
        'flat-line': {'o': 0.75}, 'flat-lbl': {'o': 0.85},
        'bnd-line': {'o': 1, 'stroke': YELLOW},
        'bnd-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Exact teacher trains direct one-step jump preserving variance 0.37
    sc.change(bi(f'Matching adjacent steps along the curve trains a direct jump from time {int(END)} to {EPS:.1f}, keeping endpoint variance at {v_target:.2f}.',
                 f'让曲线上相邻时刻预测一致，就能学会从 {int(END)} 一步跳到 {EPS:.1f}，保住终点方差 {v_target:.2f}。'), {
        'bnd-line': {'stroke': PURPLE}, 'bnd-lbl': {'fill': PURPLE},
        'flat-line': {'o': 0.3}, 'flat-lbl': {'o': 0.35},
        'jmp-hi': {'o': 1, 'stroke': YELLOW},
        'jmp-lo': {'o': 1, 'stroke': YELLOW},
        'vhdr': {'o': 1}, 'vbase': {'o': 1},
        'b-ex': {'o': 1, 'fill': YELLOW}, 'v-ex': {'o': 1, 'fill': YELLOW}, 'l-ex': {'o': 1},
    })

    # Step 4: Coarse Euler teacher shrinks variance to 0.29 despite near-zero loss
    sc.change(bi(f'With a coarse Euler teacher, pair loss still nears {pair_zero}, yet step errors pull jumps inward and shrink variance to {v_euler:.2f}.',
                 f'若改用粗糙的欧拉教师，配对损失仍接近 {pair_zero}，但步进误差会让终点方差缩到 {v_euler:.2f}。'), {
        'jmp-hi': {'stroke': TEAL}, 'jmp-lo': {'stroke': TEAL},
        'b-ex': {'fill': TEAL}, 'v-ex': {'fill': TEAL},
        'eul-hi': {'o': 1, 'stroke': YELLOW}, 'eul-lo': {'o': 1, 'stroke': YELLOW},
        'eu-hi': {'o': 1, 'fill': YELLOW}, 'eu-lo': {'o': 1, 'fill': YELLOW},
        'b-eu': {'o': 1, 'fill': YELLOW}, 'v-eu': {'o': 1, 'fill': YELLOW}, 'l-eu': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, pinning the boundary enables one-step jumps, while any teacher bias remains even at near-zero loss.',
                 '在这个小例子里，锚定边界让模型学会一步跳转，但即使损失近零，教师偏差仍会留下。'), {
        'eul-hi': {'stroke': RED}, 'eul-lo': {'stroke': RED},
        'eu-hi': {'fill': RED}, 'eu-lo': {'fill': RED},
        'b-eu': {'fill': RED}, 'v-eu': {'fill': RED},
    })

    return sc


dims['boundary-and-jump'] = scene_boundary_and_jump().write(OUT, 'boundary-and-jump')
print(json.dumps(dims))
