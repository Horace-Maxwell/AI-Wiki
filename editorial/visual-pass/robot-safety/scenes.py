import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('robot-safety')
D_MIN = float(ns['D_MIN'])
ALPHA = float(ns['ALPHA'])
U_NOM = float(ns['U_NOM'])
DT = float(ns['DT'])
STEPS = int(ns['STEPS'])
cbf_filter = ns['cbf_filter']
sim_article = ns['simulate']

OUT = R / 'public' / 'anim' / 'robot-safety'


def trace_distance(use_filter, lag_tau=0.0, d0=3.0):
    d = d0
    v = 0.0 if lag_tau > 0 else None
    ds = [d]
    for _ in range(STEPS):
        u = cbf_filter(d, U_NOM, ALPHA) if use_filter else U_NOM
        if lag_tau > 0:
            v += DT * (u - v) / lag_tau
            speed = v
        else:
            speed = u
        d -= DT * speed
        ds.append(d)
    arr = np.array(ds)
    min_chk, _, _, _ = sim_article(use_filter, lag_tau=lag_tau, alpha=ALPHA, d0=d0)
    assert abs(float(arr[1:].min()) - float(min_chk)) < 1e-12
    return arr


def scene_safety_filter_and_lag():
    d0 = 3.0
    d_min = D_MIN       # 0.5 m
    u_nom = U_NOM       # 1.0 m/s
    tau_lag = 0.6       # 0.6 s motor lag

    ts = np.arange(STEPS + 1) * DT
    d_nofilt = trace_distance(False, lag_tau=0.0, d0=d0)
    d_ideal = trace_distance(True, lag_tau=0.0, d0=d0)
    d_lagged = trace_distance(True, lag_tau=tau_lag, d0=d0)

    t_hit = 3.00
    t_switch = 2.0
    d_switch = 1.0
    min_ideal = float(d_ideal.min())     # ~0.5012
    min_lag = float(d_lagged.min())      # ~0.3109
    idx_lag_min = int(np.argmin(d_lagged))
    t_lag_min = float(ts[idx_lag_min])

    sc = Scene(bi('A safety filter and where lag breaks it',
                  '安全过滤器如何守住边界，滞后又如何打破它'), h=256)

    ax = Axes(sc, 'ax', x=48, y=44, w=326, h=162,
              xlim=(0, 5), ylim=(0, 3),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 1, 2, 3], shown=False)

    sc.text('xl', 211, 244, bi('time (seconds)', '时间（秒）'), size=13, color=GREY, o=0)

    # Shaded unsafe zone (0 to 0.5 m) and boundary line at 0.5 m
    y_bnd = ax.Y(d_min)
    y_zero = ax.Y(0.0)
    sc.rect('unsafe-band', ax.X(0), y_bnd, ax.X(5) - ax.X(0), y_zero - y_bnd,
            fill='#2a1720', rx=0, o=0)
    sc.line('bnd-ln', ax.X(0), y_bnd, ax.X(5), y_bnd, color=RED, sw=1.6, dash='4 3', o=0)

    def path_d(ys):
        idx = np.arange(0, len(ts), 40)   # 126 evenly spaced points across 0..5 s
        parts = []
        for k, ii in enumerate(idx):
            yv = max(0.0, float(ys[ii]))
            cmd = 'M' if k == 0 else 'L'
            parts.append(f'{cmd} {ax.X(float(ts[ii])):.2f} {ax.Y(yv):.2f}')
        return ' '.join(parts)

    # Unfiltered path stops at person (d = 0 at t = 3.0 s)
    idx_hit = np.arange(0, 3001, 25)
    d_nofilt_str = ' '.join(
        f'{"M" if k == 0 else "L"} {ax.X(float(ts[ii])):.2f} {ax.Y(max(0.0, float(d_nofilt[ii]))):.2f}'
        for k, ii in enumerate(idx_hit)
    )

    sc.path('c-nofilt', d_nofilt_str, color=DIM, sw=2.1, dash='4 3', o=0)
    sc.circle('pt-hit', ax.X(t_hit), ax.Y(0.0), 4.6, fill=RED, o=0)

    sc.path('c-ideal', path_d(d_ideal), color=TEAL, sw=2.5, o=0)
    sc.circle('pt-sw', ax.X(t_switch), ax.Y(d_switch), 4.6, fill=BLUE, o=0)

    sc.path('c-lag', path_d(d_ideal), color=RED, sw=2.5, o=0)
    sc.circle('pt-dip', ax.X(t_lag_min), ax.Y(min_lag), 4.8, fill=RED, o=0)

    # Clean labels in open spaces
    sc.text('badge', 212, 24,
            bi(f'safety line: keep distance ≥ {d_min:.1f} m',
               f'安全边界：保持距离 ≥ {d_min:.1f} 米'),
            size=13, color=WHITE, weight=700, o=0)

    sc.text('lbl-ideal', 292, 152,
            bi(f'✓ ideal filter ({min_ideal:.2f} m)', f'✓ 理想过滤（{min_ideal:.2f} 米）'),
            size=13, color=TEAL, weight=700, o=0)

    sc.text('lbl-lag', 284, 78,
            bi(f'✗ {tau_lag:.1f} s lag dips to {min_lag:.2f} m',
               f'✗ {tau_lag:.1f} 秒滞后跌至 {min_lag:.2f} 米'),
            size=13, color=RED, weight=700, o=0)

    # Step 1: Boundary at 0.5 m and unfiltered approach hitting 0 m at 3.0 s
    s1 = ax.show(1)
    s1.update({
        'xl': {'o': 1},
        'unsafe-band': {'o': 0.85}, 'bnd-ln': {'o': 1, 'stroke': YELLOW},
        'badge': {'o': 1, 'fill': YELLOW},
        'c-nofilt': {'o': 1, 'stroke': YELLOW},
        'pt-hit': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this toy model, a robot starts {d0:.1f} m away at {u_nom:.1f} m/s; unfiltered, it crosses {d_min:.1f} m and hits the person at {t_hit:.0f} s.',
                 f'在这个玩具模型中，机器人从 {d0:.1f} 米处以 {u_nom:.1f} m/s 接近；不加过滤会越过 {d_min:.1f} 米并在 {t_hit:.0f} 秒撞上人。'), s1)

    # Step 2: Safety filter intervenes at 1.0 m (t = 2.0 s) and holds 0.50 m
    sc.change(bi(f'A safety filter leaves speed alone until {d_switch:.1f} m ({t_switch:.0f} s), then brakes smoothly to stay outside {min_ideal:.2f} m.',
                 f'安全过滤器在 {d_switch:.1f} 米（{t_switch:.0f} 秒）前原样放行，随后平滑减速，停在 {min_ideal:.2f} 米之外。'), {
        'bnd-ln': {'stroke': RED}, 'badge': {'fill': WHITE},
        'c-nofilt': {'stroke': DIM}, 'pt-hit': {'fill': DIM},
        'c-ideal': {'o': 1, 'stroke': YELLOW},
        'pt-sw': {'o': 1, 'fill': YELLOW},
        'lbl-ideal': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Unmodelled 0.6 s motor lag morphs a copy of the filtered curve across 0.5 m down to 0.31 m
    sc.change(bi(f'In this toy, if the real motors have an unmodelled {tau_lag:.1f} s lag, braking arrives late and distance dips to {min_lag:.2f} m.',
                 f'在这个玩具里，若真实电机存在模型未计入的 {tau_lag:.1f} 秒滞后，制动来得偏晚，距离会跌进边界内的 {min_lag:.2f} 米。'), {
        'c-ideal': {'stroke': TEAL}, 'pt-sw': {'fill': BLUE}, 'lbl-ideal': {'fill': TEAL},
        'c-lag': {'o': 1, 'stroke': YELLOW, 'd': path_d(d_lagged)},
        'pt-dip': {'o': 1, 'fill': YELLOW},
        'lbl-lag': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('A safety filter keeps commands inside a safe boundary, provided its model matches how the real robot brakes.',
                 '安全过滤器能把指令拦在安全边界内，但前提是它的模型符合真实机器人的制动响应。'), {
        'c-lag': {'stroke': RED}, 'pt-dip': {'fill': RED}, 'lbl-lag': {'fill': RED},
    })

    return sc


dims = {'safety-filter-and-lag': scene_safety_filter_and_lag().write(OUT, 'safety-filter-and-lag')}
print(json.dumps(dims))
