import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('fuzzy-control')
SP = float(ns['SP'])
T_AMB = float(ns['T_AMB'])
STEPS = int(ns['STEPS'])
DT = float(ns['DT'])
simulate = ns['simulate']


def settle_seconds(ys):
    band = 0.02 * (SP - T_AMB)
    out = np.where(np.abs(ys - SP) > band)[0]
    return int(round((out[-1] + 1) * DT))


ys_p = simulate('P (Kp=0.1)')
ys_lin = simulate('linear incremental')
ys_coa = simulate('Mamdani COA')
ys_mom = simulate('Mamdani MOM')
ys_sug = simulate('Sugeno')

err_p = float(SP - ys_p[-1])
over_mom = float((ys_mom.max() - SP) / (SP - T_AMB) * 100.0)
exc_mom = float(ys_mom[-1] - SP)
st_coa = settle_seconds(ys_coa)
st_sug = settle_seconds(ys_sug)
st_lin = settle_seconds(ys_lin)

assert (round(err_p, 3), round(over_mom, 2), round(exc_mom, 3)) == (4.286, 16.74, 2.401)
assert (st_coa, st_sug, st_lin) == (250, 91, 59)

OUT = R / 'public' / 'anim' / 'fuzzy-control'


def curve_pts(ax, ys):
    ts = [0.0] + [float(i) for i in range(6, STEPS + 1, 6)]
    vs = [T_AMB] + [float(ys[i - 1]) for i in range(6, STEPS + 1, 6)]
    return ax.pts(ts, vs)


def scene_defuzzification_and_offset():
    sc = Scene(bi('Four ways to control a toy heater',
                  '控制玩具加热器的四种办法'), h=264)

    # Left panel: temperature response over 0..600 s
    sc.text('ax-hdr', 103, 20, bi('heater temperature (°C)', '加热器温度曲线（°C）'),
            size=13, fill=WHITE, weight=700, o=0)
    ax = Axes(sc, 'ax', 36, 34, 134, 134, (0.0, float(STEPS)), (20.0, 58.0),
              xticks=[0, STEPS], yticks=[int(T_AMB), int(SP)])

    sc.line('sp-ln', ax.X(0.0), ax.Y(SP), ax.X(float(STEPS)), ax.Y(SP),
            stroke=GREY, width=1.2, dash='3 3', o=0)
    sc.polyline('cv-p', curve_pts(ax, ys_p), stroke=RED, width=1.9, o=0)
    sc.polyline('cv-mom', curve_pts(ax, ys_mom), stroke=PURPLE, width=1.9, o=0)
    sc.polyline('cv-coa', curve_pts(ax, ys_coa), stroke=BLUE, width=1.9, o=0)
    sc.polyline('cv-sug', curve_pts(ax, ys_sug), stroke=TEAL, width=2.1, o=0)

    sc.text('ax-sub', 103, 206, bi(f'target: {SP:.0f} °C over {STEPS} s', f'目标：{STEPS} 秒内升至 {SP:.0f} °C'),
            size=13, fill=GREY, weight=600, o=0)

    # Right panel: 4 cards (rects drawn before text)
    cards = [
        ('p', 34, bi(f'Simple rule: −{err_p:.2f} °C ✗',
                     f'简单规则：偏低 {err_p:.2f} °C ✗'), RED),
        ('mom', 74, bi(f'Middle of top rule: +{exc_mom:.2f} °C ✗',
                       f'取最强规则中点：偏高 {exc_mom:.2f} °C ✗'), PURPLE),
        ('coa', 114, bi(f'Average of rules: {st_coa} s ✓',
                        f'综合各规则：{st_coa} 秒稳定 ✓'), BLUE),
        ('sug', 154, bi(f'Sugeno design: {st_sug} s ✓',
                        f'杉野设计：{st_sug} 秒稳定 ✓'), TEAL),
    ]
    for key, yb, lbl, col in cards:
        sc.rect(f'bx-{key}', 182, yb, 204, 32, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
        sc.text(f'tx-{key}', 190, yb + 21, lbl, size=13, fill=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('How rules are combined changes the final error',
               '规则的合并方式会改变最后的误差'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Pure proportional control stalls 4.29 °C short
    s1 = ax.show()
    s1.update({
        'ax-hdr': {'o': 1}, 'ax-sub': {'o': 1}, 'sp-ln': {'o': 1},
        'cv-p': {'o': 1, 'stroke': YELLOW},
        'bx-p': {'o': 1, 'stroke': YELLOW}, 'tx-p': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'A toy heater must rise from {T_AMB:.0f} to {SP:.0f} °C. A simple rule stops {err_p:.2f} °C short, because heat leaks out.',
                 f'玩具加热器要从 {T_AMB:.0f} °C 升到 {SP:.0f} °C。简单规则因为散热，停在低 {err_p:.2f} °C 处。'), s1)

    # Step 2: Mamdani MOM overshoots 16.7% and stalls +2.40 °C high in dead zone
    sc.change(bi(f'A fuzzy controller that uses the middle of its strongest rule overshoots by {over_mom:.1f}%, then gets stuck {exc_mom:.2f} °C too high.',
                 f'只取最强规则中点的模糊控制器，先超出 {over_mom:.1f}%，然后卡在高出 {exc_mom:.2f} °C 的地方。'), {
        'cv-p': {'stroke': RED}, 'bx-p': {'stroke': DIM}, 'tx-p': {'fill': RED},
        'cv-mom': {'o': 1, 'stroke': YELLOW},
        'bx-mom': {'o': 1, 'stroke': YELLOW}, 'tx-mom': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Mamdani COA settles in 250 s
    sc.change(bi(f'Changing only the last step to average over all active rules gets past the stuck point and settles in {st_coa} s.',
                 f'只把最后一步改成综合所有起作用的规则，就能越过卡住的地方，{st_coa} 秒内稳定下来。'), {
        'cv-mom': {'stroke': PURPLE}, 'bx-mom': {'stroke': DIM}, 'tx-mom': {'fill': PURPLE},
        'cv-coa': {'o': 1, 'stroke': YELLOW},
        'bx-coa': {'o': 1, 'stroke': YELLOW}, 'tx-coa': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Sugeno settles in 91 s (alongside linear incremental at 59 s)
    sc.change(bi(f'Another fuzzy design, called Sugeno, settles in {st_sug} s with no final offset.',
                 f'另一种模糊设计（叫杉野）在 {st_sug} 秒内稳定，最后没有偏差。'), {
        'cv-coa': {'stroke': BLUE}, 'bx-coa': {'stroke': DIM}, 'tx-coa': {'fill': BLUE},
        'cv-sug': {'o': 1, 'stroke': YELLOW},
        'bx-sug': {'o': 1, 'stroke': YELLOW}, 'tx-sug': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy test, how the fuzzy rules are combined decided whether the heater got stuck or settled.',
                 '在这个玩具测试里，模糊规则怎么合并，决定了加热器是卡住还是稳定下来。'), {
        'cv-sug': {'stroke': TEAL}, 'bx-sug': {'stroke': TEAL}, 'tx-sug': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims = {'defuzzification-and-offset': scene_defuzzification_and_offset().write(OUT, 'defuzzification-and-offset')}
print(json.dumps(dims))
