import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('regression-discontinuity')
np = ns['np']
OUT = R / 'public' / 'anim' / 'regression-discontinuity'


def scene_cutoff_jump_window():
    x = ns['x']
    y = ns['y']
    d = ns['d']
    m0 = ns['m0']
    tau = ns['tau']
    local_linear = ns['local_linear']

    true_jump = round(float(tau(0.0)), 2) + 0.0
    m_left = float(y[d == 0].mean())
    m_right = float(y[d == 1].mean())
    naive_jump = round(m_right - m_left, 2) + 0.0

    wide_h = 1.0
    loc_h = 0.2
    wide_jump_v, _, _ = local_linear(x, y, 0.0, wide_h)
    loc_jump_v, _, loc_used = local_linear(x, y, 0.0, loc_h)
    wide_jump = round(float(wide_jump_v), 2) + 0.0
    loc_jump = round(float(loc_jump_v), 2) + 0.0
    loc_used_i = int(loc_used)

    def fit_side(mask):
        X = np.column_stack([np.ones(mask.sum()), x[mask]])
        b = np.linalg.lstsq(X, y[mask], rcond=None)[0]
        return float(b[0]), float(b[1])

    al_w, bl_w = fit_side((x >= -wide_h) & (x < 0.0))
    ar_w, br_w = fit_side((x >= 0.0) & (x <= wide_h))
    al_l, bl_l = fit_side((x >= -loc_h) & (x < 0.0))
    ar_l, br_l = fit_side((x >= 0.0) & (x <= loc_h))

    sc = Scene(
        bi('Reading a causal jump right at a cutoff', '在分数切点处读出因果跳跃'),
        h=296,
    )

    ax = Axes(
        sc, 'ax', x=46, y=38, w=234, h=208,
        xlim=(-1.05, 1.05), ylim=(-4.5, 4.5),
        xticks=[-1.0, -0.5, 0.0, 0.5, 1.0], yticks=[-4, -2, 0, 2, 4],
        xlabel=bi('Test score (cutoff 0)', '考试分数（切点 0）'),
        ylabel=bi('Outcome', '结果'),
    )

    xc = ax.X(0.0)
    # Local bandwidth h = 0.2 shading box (drawn before dots and lines)
    xw0 = ax.X(-loc_h)
    xw1 = ax.X(loc_h)
    sc.rect('win', xw0, 38, xw1 - xw0, 208, fill=YELLOW, fill_opacity=0.10,
            stroke=YELLOW, sw=1.1, dash='3 3', rx=2, o=0)

    # Vertical cutoff line
    sc.line('cut', xc, 38, xc, 246, stroke=GREY, sw=1.5, dash='4 3', o=0)
    sc.text('cutlbl', xc, 26, bi('Cutoff 0', '切点 0'), size=13, fill=GREY, o=0)

    # True underlying smooth curves (shown softly in final takeaway)
    xl_grid = np.linspace(-1.0, 0.0, 30)
    xr_grid = np.linspace(0.0, 1.0, 30)
    sc.polyline('cur_l', ax.pts(xl_grid, m0(xl_grid)), stroke=BLUE, width=1.6, o=0)
    sc.polyline('cur_r', ax.pts(xr_grid, m0(xr_grid) + tau(xr_grid)), stroke=TEAL, width=1.6, o=0)

    # 10 binned means on each side (none straddling 0)
    edges_l = np.linspace(-1.0, 0.0, 11)
    edges_r = np.linspace(0.0, 1.0, 11)
    dot_all, dot_out = [], []
    for k in range(10):
        ml = (x >= edges_l[k]) & (x < edges_l[k + 1])
        xm_l = float(x[ml].mean())
        ym_l = float(y[ml].mean())
        did_l = f'dl{k}'
        sc.circle(did_l, ax.X(xm_l), ax.Y(ym_l), 3.4, fill=BLUE, o=0)
        dot_all.append(did_l)
        if edges_l[k] < -loc_h - 1e-9:
            dot_out.append(did_l)

        mr = (x >= edges_r[k]) & (x < edges_r[k + 1] + (1e-9 if k == 9 else 0.0))
        xm_r = float(x[mr].mean())
        ym_r = float(y[mr].mean())
        did_r = f'dr{k}'
        sc.circle(did_r, ax.X(xm_r), ax.Y(ym_r), 3.4, fill=TEAL, o=0)
        dot_all.append(did_r)
        if edges_r[k + 1] > loc_h + 1e-9:
            dot_out.append(did_r)

    # Morphing fitted lines (left & right) + jump segment at x = 0
    sc.line('fit_l', ax.X(-1.0), ax.Y(m_left), xc, ax.Y(m_left), stroke=YELLOW, sw=2.5, o=0)
    sc.line('fit_r', xc, ax.Y(m_right), ax.X(1.0), ax.Y(m_right), stroke=YELLOW, sw=2.5, o=0)
    sc.line('jbar', xc, ax.Y(m_left), xc, ax.Y(m_right), stroke=YELLOW, sw=3.4, o=0)

    # Dedicated right-column readout (x >= 292, zero lines or dots nearby)
    xr = 294
    sc.text('rt_h', xr, 62, bi('True jump', '真实跳跃'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('rt_v', xr, 82, f'{true_jump:.2f}', size=15, fill=TEAL, weight='bold', anchor='start', o=0)

    sc.text('re_h', xr, 126, bi('All scores ✗', '全样本均值 ✗'),
            size=13, fill=YELLOW, weight='bold', anchor='start', o=0)
    sc.text('re_v', xr, 148, f'{naive_jump:.2f}',
            size=16, fill=YELLOW, weight='bold', anchor='start', o=0)
    sc.text('re_w', xr, 174, bi('All 4000', '全部 4000 人'),
            size=13, fill=GREY, anchor='start', o=0)

    # Step 1: Binned outcomes jump right at cutoff 0
    s1 = {
        **ax.show(),
        'cut': {'o': 1, 'stroke': YELLOW},
        'cutlbl': {'o': 1, 'fill': YELLOW},
        'rt_h': {'o': 1}, 'rt_v': {'o': 1},
    }
    for d_id in dot_all:
        s1[d_id] = {'o': 0.9}
    sc.change(
        bi(f'In this made-up study, students at or above a test score of 0 get a program. '
           f'In the data, the program really adds {true_jump:.2f}.',
           f'在这个虚构的研究里，考试分数达到 0 的学生能参加一个项目。数据里这个项目真正带来的提升是 {true_jump:.2f}。'),
        s1,
    )

    # Step 2: Naive treated vs untreated average across all scores -> 3.15
    sc.change(
        bi(f'Comparing everyone in the program with everyone outside gives {naive_jump:.2f}, '
           f'over double {true_jump:.2f}: high scorers do better anyway.',
           f'拿全部参加者和全部没参加的人比，得到 {naive_jump:.2f}，超过 {true_jump:.2f} 的两倍：高分的人本来就做得更好。'),
        {
            'cut': {'stroke': GREY}, 'cutlbl': {'fill': GREY},
            'fit_l': {'o': 1, 'stroke': YELLOW},
            'fit_r': {'o': 1, 'stroke': YELLOW},
            'jbar': {'o': 1, 'stroke': YELLOW},
            're_h': {'o': 1, 'fill': YELLOW},
            're_v': {'o': 1, 'fill': YELLOW},
            're_w': {'o': 1},
        },
    )

    # Step 3: Wide straight lines (h = 1.0) still miss due to curvature -> 2.23
    sc.change(
        bi(f'One straight line over each whole side (out to {wide_h:.1f}) still reads a jump of {wide_jump:.2f}, '
           f'because the real pattern curves.',
           f'在切点两边各画一条贯穿全部范围（到 {wide_h:.1f}）的直线，读出的跳跃仍有 {wide_jump:.2f}，因为真实的走势是弯的。'),
        {
            'fit_l': {
                'x1': ax.X(-wide_h), 'y1': ax.Y(al_w - bl_w * wide_h),
                'x2': xc, 'y2': ax.Y(al_w), 'stroke': YELLOW,
            },
            'fit_r': {
                'x1': xc, 'y1': ax.Y(ar_w),
                'x2': ax.X(wide_h), 'y2': ax.Y(ar_w + br_w * wide_h), 'stroke': YELLOW,
            },
            'jbar': {'y1': ax.Y(al_w), 'y2': ax.Y(ar_w), 'stroke': YELLOW},
            're_h': {'text': bi('Wide line ✗', '全宽直线 ✗'), 'fill': YELLOW},
            're_v': {'text': bi(f'{wide_jump:.2f}', f'{wide_jump:.2f}'), 'fill': YELLOW},
            're_w': {'text': bi(f'Window ±{wide_h:.1f}', f'窗口 ±{wide_h:.1f}')},
        },
    )

    # Step 4: Narrow local linear window h = 0.2 -> 1.48 (near 1.50)
    s4 = {
        'win': {'o': 1},
        'fit_l': {
            'x1': ax.X(-loc_h), 'y1': ax.Y(al_l - bl_l * loc_h),
            'x2': xc, 'y2': ax.Y(al_l), 'stroke': YELLOW,
        },
        'fit_r': {
            'x1': xc, 'y1': ax.Y(ar_l),
            'x2': ax.X(loc_h), 'y2': ax.Y(ar_l + br_l * loc_h), 'stroke': YELLOW,
        },
        'jbar': {'y1': ax.Y(al_l), 'y2': ax.Y(ar_l), 'stroke': YELLOW},
        're_h': {'text': bi('Local line ✓', '局部直线 ✓'), 'fill': YELLOW},
        're_v': {'text': bi(f'{loc_jump:.2f}', f'{loc_jump:.2f}'), 'fill': YELLOW},
        're_w': {'text': bi(f'±{loc_h:.1f} ({loc_used_i})', f'±{loc_h:.1f}（{loc_used_i}人）')},
    }
    for d_id in dot_out:
        s4[d_id] = {'o': 0.22}
    sc.change(
        bi(f'Using only scores close to 0 ({loc_used_i} students), short straight lines '
           f'read a jump of {loc_jump:.2f}, close to {true_jump:.2f}.',
           f'只用 0 附近的分数（{loc_used_i} 人），用短直线读出的跳跃是 {loc_jump:.2f}，接近 {true_jump:.2f}。'),
        s4,
    )

    # Step 5: Clean final takeaway
    sc.change(
        bi(f'In this example, comparing students just either side of 0 found about {loc_jump:.2f} (truth {true_jump:.2f}), '
           f'as long as nobody games their score.',
           f'在这个例子里，比较刚好在 0 两边的学生，得到约 {loc_jump:.2f}（真值 {true_jump:.2f}），前提是没人去动手脚改分数。'),
        {
            'win': {'stroke': TEAL, 'fill': TEAL, 'fill-opacity': 0.08},
            'cur_l': {'o': 0.55}, 'cur_r': {'o': 0.55},
            'fit_l': {'stroke': BLUE}, 'fit_r': {'stroke': TEAL},
            'jbar': {'stroke': TEAL},
            're_h': {'fill': TEAL}, 're_v': {'fill': TEAL},
        },
    )

    return sc


dims = {'cutoff-jump-window': scene_cutoff_jump_window().write(OUT, 'cutoff-jump-window')}
print(json.dumps(dims))
