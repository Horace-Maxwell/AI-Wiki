import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('predictive-maintenance')
test_fleet = ns['test']
features_fn = ns['features']
w_cap = ns['w_cap']
WIN = int(ns['WIN'])
tau_fixed = int(ns['tau'])
k_star = int(ns['k_star'])
run_policy = ns['run']

OUT = R / 'public' / 'anim' / 'predictive-maintenance'


def scene_three_maintenance_policies():
    c_fail, f_fail, w_fail = run_policy(test_fleet, 'fail', None)
    c_fix, f_fix, w_fix = run_policy(test_fleet, 'fixed', tau_fixed)
    c_rul, f_rul, w_rul = run_policy(test_fleet, 'rul', k_star)

    c_fail = float(c_fail)   # 50.12
    c_fix = float(c_fix)     # 7.25
    c_rul = float(c_rul)     # 5.39
    w_fix = float(w_fix)     # 61.5
    w_rul = float(w_rul)     # 13.8
    t_fix = tau_fixed        # 138
    k_th = k_star            # 16

    # Pick one representative longer-lived unit from test_fleet (~210 cycles) for top life bar
    idx_u = int(np.argmin([abs(lf - 210) for _, lf in test_fleet]))
    s_u, life_u = test_fleet[idx_u]
    life_u = int(life_u)
    preds_u = np.maximum(features_fn(s_u)[WIN:] @ w_cap, 0)
    ok_u = np.nonzero(preds_u <= k_th)[0]
    stop_u = int(ok_u[0] + WIN + 1)

    sc = Scene(bi('Repair after failure, by timer, or by wear',
                  '坏了再修、按周期修，还是按磨损预测修'), h=256)

    # Top panel: One machine's lifetime bar (0 to life_u cycles)
    lx0, lx1 = 46.0, 354.0

    def Xc(cyc):
        return lx0 + (float(cyc) / life_u) * (lx1 - lx0)

    y_life = 56.0
    lh = 18.0

    sc.text('top-hdr', 200, 26,
            bi(f'one test machine (true life {life_u} cycles)',
               f'单台测试机器（真实寿命 {life_u} 个循环）'),
            size=13, color=GREY, weight=600, o=0)

    sc.rect('lf-bg', lx0, y_life, lx1 - lx0, lh, fill='#1b2740', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('lf-used', lx0, y_life, lx1 - lx0, lh, fill=BLUE, rx=4, o=0)

    # Markers on the single-machine life bar: breakdown at life_u, timer at 138, predictive at stop_u
    sc.circle('mk-brk', lx1, y_life + lh / 2, 5.2, fill=RED, o=0)
    sc.line('ln-fix', Xc(t_fix), y_life - 7, Xc(t_fix), y_life + lh + 7, color=PURPLE, sw=2.2, o=0)
    sc.line('ln-rul', Xc(stop_u), y_life - 7, Xc(stop_u), y_life + lh + 7, color=TEAL, sw=2.4, o=0)

    sc.text('tag-fix', Xc(t_fix), y_life + lh + 23,
            bi(f'timer: {t_fix}', f'定期：{t_fix}'),
            size=13, color=PURPLE, weight=600, o=0)
    sc.text('tag-rul', Xc(stop_u) - 6, y_life - 13,
            bi(f'✓ predicted ≤ {k_th}', f'✓ 预测 ≤ {k_th}'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom panel: Fleet cost per 1,000 cycles across 100 test machines
    bx0, bx1 = 152.0, 326.0
    cmax = 54.0

    def Wcost(c):
        return max(4.0, (float(c) / cmax) * (bx1 - bx0))

    sc.text('bot-hdr', 216, 122,
            bi('fleet cost per 1,000 cycles (100 machines)',
               '机群每 1000 循环平均成本（100 台机器）'),
            size=13, color=GREY, weight=600, o=0)

    rows = [
        ('fail', bi('run to failure', '坏了再修'), c_fail, RED, f'✗ {c_fail:.2f}'),
        ('fix', bi(f'every {t_fix} cycles', f'每 {t_fix} 循环定修'), c_fix, PURPLE, f'{c_fix:.2f}'),
        ('rul', bi(f'predicted life ≤ {k_th}', f'预测余寿 ≤ {k_th}'), c_rul, TEAL, f'✓ {c_rul:.2f}'),
    ]
    rys = [138.0, 178.0, 218.0]
    bh = 22.0

    for (key, lbl, cv, col, vtxt), ry in zip(rows, rys):
        sc.text(f'rl-{key}', bx0 - 10, ry + 15, lbl, size=13, color=WHITE, weight=600, anchor='end', o=0)
        sc.rect(f'rb-{key}', bx0, ry, Wcost(cv), bh, fill=col, rx=4, o=0)
        sc.text(f'rv-{key}', bx0 + Wcost(cv) + 7, ry + 16, vtxt,
                size=13, color=col, weight=700, anchor='start', o=0)

    # Step 1: Run to failure breaks every machine -> high cost 50.12
    sc.change(bi(f'In a made-up fleet of 100 machines, a breakdown costs 10 times a planned fix. Waiting for breakdowns costs {c_fail:.2f} per 1,000 cycles.',
                 f'在 100 台虚构的机器里，坏一次比计划检修贵 10 倍。等坏了再修，每 1000 循环成本 {c_fail:.2f}。'), {
        'top-hdr': {'o': 1}, 'lf-bg': {'o': 1},
        'lf-used': {'o': 0.85, 'fill': RED},
        'mk-brk': {'o': 1, 'fill': YELLOW},
        'bot-hdr': {'o': 1},
        'rl-fail': {'o': 1, 'fill': YELLOW},
        'rb-fail': {'o': 0.9, 'fill': YELLOW},
        'rv-fail': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Fixed calendar interval (every 138 cycles) prevents crashes (cost 7.25) but wastes 61.5 cycles/unit
    sc.change(bi(f'Servicing every {t_fix} cycles cuts fleet cost to {c_fix:.2f}, but throws away {w_fix:.1f} healthy cycles per machine on average.',
                 f'按固定周期每 {t_fix} 循环检修把成本降到 {c_fix:.2f}，但平均每台机器白白扔掉 {w_fix:.1f} 个健康循环。'), {
        'mk-brk': {'fill': RED},
        'rl-fail': {'fill': WHITE}, 'rb-fail': {'fill': RED}, 'rv-fail': {'fill': RED},
        'lf-used': {'width': Xc(t_fix) - lx0, 'fill': YELLOW},
        'ln-fix': {'o': 1, 'stroke': YELLOW},
        'tag-fix': {'o': 1, 'fill': YELLOW},
        'rl-fix': {'o': 1, 'fill': YELLOW},
        'rb-fix': {'o': 0.9, 'fill': YELLOW},
        'rv-fix': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Predictive rule (service when predicted remaining life <= 16) runs much closer to true end of life
    sc.change(bi(f'Servicing when sensor-predicted remaining life reaches {k_th} wastes only {w_rul:.1f} cycles and lowers cost to {c_rul:.2f}.',
                 f'改为在传感器预测剩余寿命降至 {k_th} 时检修，平均仅损失 {w_rul:.1f} 个循环，成本进一步降至 {c_rul:.2f}。'), {
        'ln-fix': {'stroke': PURPLE}, 'tag-fix': {'fill': PURPLE},
        'rl-fix': {'fill': WHITE}, 'rb-fix': {'fill': PURPLE}, 'rv-fix': {'fill': PURPLE},
        'lf-used': {'width': Xc(stop_u) - lx0, 'fill': YELLOW},
        'ln-rul': {'o': 1, 'stroke': YELLOW},
        'tag-rul': {'o': 1, 'fill': YELLOW},
        'rl-rul': {'o': 1, 'fill': YELLOW},
        'rb-rul': {'o': 0.9, 'fill': YELLOW},
        'rv-rul': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this made-up fleet, acting on each machine’s own wear signal cost least: no breakdowns, and little healthy life thrown away.',
                 '在这个虚构的机群里，依据每台机器自己的磨损信号行动成本最低：没有故障，也很少浪费健康寿命。'), {
        'lf-used': {'fill': TEAL},
        'ln-rul': {'stroke': TEAL}, 'tag-rul': {'fill': TEAL},
        'rl-rul': {'fill': WHITE}, 'rb-rul': {'fill': TEAL}, 'rv-rul': {'fill': TEAL},
    })

    return sc


dims = {'three-maintenance-policies': scene_three_maintenance_policies().write(OUT, 'three-maintenance-policies')}
print(json.dumps(dims))
