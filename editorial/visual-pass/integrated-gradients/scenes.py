import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('integrated-gradients')
np = ns['np']
OUT = R / 'public' / 'anim' / 'integrated-gradients'


def scene_path_recovers_saturated_credit():
    F_fn = ns['F']
    grad_F = ns['grad_F']
    x = ns['x']
    zero = ns['zero']
    g_at_x = ns['g']
    ig = ns['ig']

    f0 = round(float(F_fn(zero)), 2) + 0.0
    fx = round(float(F_fn(x)), 2) + 0.0
    df_tot = round(float(F_fn(x) - F_fn(zero)), 2) + 0.0
    gx_vec = g_at_x * x
    gi0, gi1, gi2 = [abs(round(float(v), 2)) + 0.0 if abs(round(float(v), 2)) == 0 else round(float(v), 2) + 0.0 for v in gx_vec]
    ig0, ig1, ig2 = [round(float(v), 2) + 0.0 for v in ig]
    ig_share1 = int(round(100.0 * float(ig[0] / ig.sum())))

    sc = Scene(
        bi('Walking from baseline recovers lost credit', '从基线一路积分找回饱和的功劳'),
        h=304,
    )

    # Left panel: F(zero + alpha * (x - zero)) for alpha in [0, 1]
    ax1 = Axes(
        sc, 'ax1', x=42, y=40, w=156, h=192,
        xlim=(0.0, 1.05), ylim=(0.20, 0.86),
        xticks=[0.0, 0.5, 1.0], yticks=[0.3, 0.5, 0.7],
        xlabel=bi('Path step α (0 → x)', '直线路径 α（0 → x）'),
        ylabel=bi('Output F', '输出 F'),
    )
    alphas = np.linspace(0.0, 1.0, 50)
    f_vals = np.array([float(F_fn(zero + a * (x - zero))) for a in alphas])
    sc.polyline('pcur', ax1.pts(alphas, f_vals), stroke=BLUE, width=2.3, o=0)

    sc.circle('d0', ax1.X(0.0), ax1.Y(float(F_fn(zero))), 4.0, fill=GREY, o=0)
    sc.circle('d1', ax1.X(1.0), ax1.Y(float(F_fn(x))), 4.5, fill=TEAL, o=0)

    # Flat endpoint tangent at alpha = 1 showing x1 saturation
    y_end = ax1.Y(float(F_fn(x)))
    sc.line('flat_t', ax1.X(0.68), y_end, ax1.X(1.03), y_end, stroke=YELLOW, sw=2.6, dash='4 3', o=0)

    # 8 Riemann sample dots along the path (capturing the steep early climb!)
    m_pts = (np.arange(8) + 0.5) / 8.0
    s_ids = []
    for k, a in enumerate(m_pts):
        yv = float(F_fn(zero + a * (x - zero)))
        sid = f'mp{k}'
        sc.circle(sid, ax1.X(float(a)), ax1.Y(yv), 3.4, fill=YELLOW, o=0)
        s_ids.append(sid)

    # Right panel: feature attribution bars for x1, x2, x3
    ax2 = Axes(
        sc, 'ax2', x=244, y=48, w=96, h=184,
        xlim=(-0.10, 0.52), ylim=(0.0, 3.3),
        xticks=[0.0, 0.25, 0.50], yticks=[],
        xlabel=bi('Feature credit', '特征归因功劳'),
    )
    xz = ax2.X(0.0)
    sc.line('z2', xz, 48, xz, 232, stroke=DIM, sw=1.2, o=0)

    ys = [ax2.Y(2.65), ax2.Y(1.65), ax2.Y(0.65)]
    fls = [bi('x₁', 'x₁'), bi('x₂', 'x₂'), bi('x₃', 'x₃')]
    bh = 20

    def bar_xw(val):
        xv = ax2.X(val)
        return round(min(xz, xv), 1), max(2.0, round(abs(xv - xz), 1))

    gi_vals = [gi0, gi1, gi2]
    ig_vals = [ig0, ig1, ig2]
    for j in range(3):
        sc.text(f'cl{j}', 234, ys[j] + 4, fls[j], size=13, fill=WHITE, weight='bold', anchor='end', o=0)
        bx, bw = bar_xw(gi_vals[j])
        sc.rect(f'cb{j}', bx, ys[j] - bh / 2, bw, bh, fill=RED if j == 0 else BLUE, rx=3, o=0)
        sc.text(f'cv{j}', 346, ys[j] + 4, f'{gi_vals[j]:+.2f}' if gi_vals[j] != 0 else '0.00',
                size=13, fill=WHITE, weight='bold', anchor='start', o=0)

    sc.text('ban', 200, 292,
            bi(f'Output rises {f0:.2f} → {fx:.2f} (+{df_tot:.2f})',
               f'输出从基线 {f0:.2f} 升至 {fx:.2f}（+{df_tot:.2f}）'),
            size=13, fill=YELLOW, weight='bold', o=0)

    # Step 1: Output climbs steeply early, then saturates near x
    sc.change(
        bi(f'In this toy network, going from a baseline of all zeros to the real input lifts the output from {f0:.2f} to {fx:.2f}, mostly early on.',
           f'在这个玩具网络里，从全零基线走到真实输入，输出从 {f0:.2f} 升到 {fx:.2f}，大部分在前段上升。'),
        {
            **ax1.show(), **ax2.show(),
            'z2': {'o': 1},
            'pcur': {'o': 1}, 'd0': {'o': 1},
            'd1': {'o': 1, 'fill': YELLOW},
            'ban': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 2: Plain gradient x input at x misses saturated x1 (0.00!)
    sc.change(
        bi(f'At the real input the curve has levelled off, so a plain slope check gives x₁ no credit ({gi0:.2f}), behind x₂ ({gi1:+.2f}).',
           f'在真实输入处曲线已经走平，只看这里的斜率，x₁ 得不到功劳（{gi0:.2f}），排在 x₂（{gi1:+.2f}）之后。'),
        {
            'd1': {'fill': RED},
            'flat_t': {'o': 1, 'stroke': YELLOW},
            'cl0': {'o': 1, 'fill': YELLOW}, 'cl1': {'o': 1}, 'cl2': {'o': 1},
            'cb0': {'o': 1, 'fill': YELLOW}, 'cb1': {'o': 1}, 'cb2': {'o': 1},
            'cv0': {'o': 1, 'fill': YELLOW}, 'cv1': {'o': 1}, 'cv2': {'o': 1},
            'ban': {
                'text': bi(f'Slope at the end only: x₁ gets {gi0:.2f} ✗',
                           f'只看终点斜率：x₁ 得 {gi0:.2f} ✗'),
                'fill': YELLOW,
            },
        },
    )

    # Step 3: Walk along the straight line from baseline (alpha = 0 -> 1)
    s3 = {
        'flat_t': {'stroke': RED, 'o': 0.55},
        'cl0': {'fill': WHITE}, 'cb0': {'fill': RED}, 'cv0': {'fill': RED},
        'ban': {
            'text': bi('Check the slope at many points on the path',
                       '在路径上的许多点检查斜率'),
            'fill': YELLOW,
        },
    }
    for sid in s_ids:
        s3[sid] = {'o': 1, 'fill': YELLOW}
    sc.change(
        bi('Integrated gradients instead walks the whole straight line from the baseline to the real input, checking the slope at many points.',
           '积分梯度则沿着从基线到真实输入的整条直线走，在许多点检查斜率。'),
        s3,
    )

    # Step 4: Morph bars to integrated gradients (+0.46, +0.09, -0.04 -> x1 is 89%!)
    bx0, bw0 = bar_xw(ig0)
    bx1, bw1 = bar_xw(ig1)
    bx2, bw2 = bar_xw(ig2)
    s4 = {
        'flat_t': {'o': 0},
        'd1': {'fill': TEAL},
        'cl0': {'fill': YELLOW},
        'cb0': {'x': bx0, 'width': bw0, 'fill': YELLOW},
        'cv0': {'text': bi(f'+{ig0:.2f}', f'+{ig0:.2f}'), 'fill': YELLOW},
        'cb1': {'x': bx1, 'width': bw1, 'fill': BLUE},
        'cv1': {'text': bi(f'+{ig1:.2f}', f'+{ig1:.2f}'), 'fill': BLUE},
        'cb2': {'x': bx2, 'width': bw2, 'fill': RED},
        'cv2': {'text': bi(f'{ig2:+.2f}', f'{ig2:+.2f}'), 'fill': RED},
        'ban': {
            'text': bi(f'Integrated gradients: x₁ gets +{ig0:.2f} ✓',
                       f'积分梯度：x₁ 得 +{ig0:.2f} ✓'),
            'fill': YELLOW,
        },
    }
    for sid in s_ids:
        s4[sid] = {'fill': TEAL}
    sc.change(
        bi(f'Averaging those slopes gives x₁ credit +{ig0:.2f}, about {ig_share1}% of the rise. x₂ gets +{ig1:.2f} and x₃ gets {ig2:+.2f}.',
           f'把这些斜率取平均，x₁ 得到 +{ig0:.2f}，约占升幅的 {ig_share1}%；x₂ 为 +{ig1:.2f}，x₃ 为 {ig2:+.2f}。'),
        s4,
    )

    # Step 5: Completeness takeaway
    sc.change(
        bi(f'The three credits add up to the whole rise, {df_tot:.2f}. They are always measured from the baseline you choose.',
           f'三份功劳加起来正好是整个升幅 {df_tot:.2f}。它们总是相对于你选的基线来算。'),
        {
            'cl0': {'fill': TEAL}, 'cb0': {'fill': TEAL}, 'cv0': {'fill': TEAL},
            'ban': {
                'text': bi(f'✓ +{ig0:.2f} + {ig1:.2f} − {abs(ig2):.2f} = +{df_tot:.2f}, the whole rise',
                           f'✓ +{ig0:.2f} + {ig1:.2f} − {abs(ig2):.2f} = +{df_tot:.2f}，即整个升幅'),
                'fill': TEAL,
            },
        },
    )

    return sc


dims = {'path-recovers-saturated-credit': scene_path_recovers_saturated_credit().write(OUT, 'path-recovers-saturated-credit')}
print(json.dumps(dims))
