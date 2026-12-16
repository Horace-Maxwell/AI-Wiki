import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('materials-discovery')
XS = ns['XS']
E_true = ns['E_true']
E_pred = ns['E_pred']
test_sys = ns['test_sys']
above_true = ns['above_true']
above_pred = ns['above_pred']
stable_true = ns['stable_true']
stable_pred = ns['stable_pred']

n_cand = int(stable_true.size)
mae_e = float(np.abs(E_pred[test_sys] - E_true[test_sys]).mean())
mean_e_mag = float(np.abs(E_true[test_sys]).mean())
mean_hull_true = float(above_true.mean())
mae_hull = float(np.abs(above_pred - above_true).mean())

tp = int(np.sum(stable_true & stable_pred))
fp = int(stable_pred.sum() - tp)
fn = int(stable_true.sum() - tp)
n_pred_st = int(stable_pred.sum())

# Pick the test system with the clearest hull stability mismatch to display on the left
mismatches = [int(np.sum(stable_true[k] != stable_pred[k])) for k in range(len(test_sys))]
best_k = int(np.argmax(mismatches))
sys_i = int(test_sys[best_k])
et = E_true[sys_i]
ep = E_pred[sys_i]
st_t = stable_true[best_k]
st_p = stable_pred[best_k]


def lower_hull_xy(energies):
    xs = np.concatenate([[0.0], XS, [1.0]])
    es = np.concatenate([[0.0], energies, [0.0]])
    hull = [0]
    for i in range(1, len(xs)):
        while len(hull) >= 2:
            a, b = hull[-2], hull[-1]
            cross = (xs[b] - xs[a]) * (es[i] - es[a]) - (es[b] - es[a]) * (xs[i] - xs[a])
            if cross <= 0:
                hull.pop()
            else:
                break
        hull.append(i)
    # Sample at all 11 x positions along the hull envelope so before/after polylines have 11 points
    env = np.interp(xs, xs[hull], es[hull])
    return list(xs), list(env)


hx_t, hy_t = lower_hull_xy(et)
hx_p, hy_p = lower_hull_xy(ep)

OUT = R / 'public' / 'anim' / 'materials-discovery'


def scene_convex_hull_stability_trap():
    sc = Scene(bi('Small energy errors misjudge stability',
                  '微小能量误差怎样误判晶体稳定性'), h=258)

    # Left panel: binary system convex hull (energy vs composition x)
    ax_l = Axes(sc, 'axl', x=48, y=42, w=156, h=144,
                xlim=(0.0, 1.0), ylim=(-1.2, 0.1),
                xticks=[0.0, 0.5, 1.0], yticks=[-1.0, -0.5, 0.0],
                xlabel=bi('share of B (x)', 'B 的占比 x'),
                ylabel=bi('formation energy', '形成能'), shown=False)

    sc.polyline('hull-true', ax_l.pts(hx_t, hy_t), stroke=TEAL, width=2.2, o=0)
    sc.polyline('hull-pred', ax_l.pts(hx_p, hy_p), stroke=RED, width=2.0, dash='4 3', o=0)

    # End anchors (0,0) and (1,0)
    sc.circle('end-0', ax_l.X(0.0), ax_l.Y(0.0), 3.6, fill=GREY, o=0)
    sc.circle('end-1', ax_l.X(1.0), ax_l.Y(0.0), 3.6, fill=GREY, o=0)

    for j in range(len(XS)):
        col = TEAL if st_t[j] else GREY
        sc.circle(f'pt-{j}', ax_l.X(float(XS[j])), ax_l.Y(float(et[j])), 4.0, fill=col, o=0)

    # Right panel: 135-compound stability outcomes (70 true stable hits, 23 false alarms, 14 missed)
    ax_r = Axes(sc, 'axr', x=246, y=42, w=132, h=144,
                xlim=(0, 3), ylim=(0, 80),
                xticks=[], yticks=[0, 40, 80],
                ylabel=bi('compounds', '化合物数'), shown=False)

    base_r = ax_r.Y(0)
    bw = 26
    xs_r = [ax_r.X(0.5), ax_r.X(1.5), ax_r.X(2.5)]
    vals_r = [tp, fp, fn]
    cols_r = [TEAL, RED, PURPLE]
    cats_r = [
        bi('Right', '判对'),
        bi('Wrong', '误报'),
        bi('Miss', '漏掉'),
    ]

    for i in range(3):
        yv = ax_r.Y(vals_r[i])
        sc.rect(f'sb-{i}', xs_r[i] - bw / 2, base_r, bw, 0, fill=cols_r[i], rx=3, o=0)
        sc.text(f'sv-{i}', xs_r[i], yv - 7, f'{vals_r[i]}',
                size=13, color=cols_r[i], weight=700, o=0)
        sc.text(f'sc-{i}', xs_r[i], base_r + 20, cats_r[i],
                size=13, color=GREY, weight=700, o=0)

    # Step 1: True lower hull string — points touching the bottom string are stable
    s1 = ax_l.show(1)
    s1.update({
        'end-0': {'o': 1}, 'end-1': {'o': 1},
        'hull-true': {'o': 1, 'stroke': YELLOW},
    })
    for j in range(len(XS)):
        s1[f'pt-{j}'] = {'o': 1, 'fill': YELLOW if st_t[j] else GREY}
    sc.change(bi('Made-up crystals of A and B. A string under the energy points is the hull. Points on it are stable; points above would break apart.',
                 '虚构的 A、B 两种元素的晶体。在能量点下方拉紧的线叫“凸包”。落在线上的稳定，线上方的会分解。'), s1)

    # Step 2: Shift dots to predicted energies (0.063 eV/atom MAE vs 0.530 eV/atom depth)
    s2 = {'hull-true': {'stroke': TEAL, 'o': 0.55}}
    for j in range(len(XS)):
        s2[f'pt-{j}'] = {'cy': ax_l.Y(float(ep[j])), 'fill': YELLOW}
    sc.change(bi(f'A model predicts each compound\'s energy with an average error of {mae_e:.3f} eV per atom, small next to the average energy of {mean_e_mag:.3f}.',
                 f'模型预测每个化合物的能量，平均误差 {mae_e:.3f} eV/原子，比平均能量 {mean_e_mag:.3f} 小得多。'), s2)

    # Step 3: Stretch predicted hull string -> tiny 0.019 margin means small shifts flip who touches the string
    s3 = {'hull-pred': {'o': 1, 'stroke': YELLOW}}
    for j in range(len(XS)):
        wrong = bool(st_t[j] != st_p[j])
        s3[f'pt-{j}'] = {
            'fill': YELLOW if wrong else (TEAL if st_p[j] else GREY),
            'r': 5.2 if wrong else 3.8,
        }
    sc.change(bi(f'But points sit only {mean_hull_true:.3f} above the string on average, so an error of {mae_hull:.3f} can push a point onto or off it.',
                 f'但各点平均只高出线 {mean_hull_true:.3f}，{mae_hull:.3f} 的误差就足以把点推到线上或推离线。'), s3)

    # Step 4: Across all 135 test compounds -> 70 hits, 23 false alarms, 14 missed
    s4 = ax_r.show(1)
    s4['hull-pred'] = {'stroke': RED}
    for j in range(len(XS)):
        wrong = bool(st_t[j] != st_p[j])
        s4[f'pt-{j}'] = {'fill': RED if wrong else (TEAL if st_p[j] else GREY)}
    for i in range(3):
        yv = ax_r.Y(vals_r[i])
        s4[f'sc-{i}'] = {'o': 1}
        s4[f'sb-{i}'] = {'o': 1, 'y': yv, 'height': base_r - yv, 'fill': YELLOW if i > 0 else TEAL}
        s4[f'sv-{i}'] = {'o': 1, 'fill': YELLOW if i > 0 else TEAL}
    sc.change(bi(f'Of {n_pred_st} compounds the model calls stable, {fp} are not (they would break apart). It also misses {fn} that are truly stable.',
                 f'模型判为稳定的 {n_pred_st} 个化合物里，有 {fp} 个其实不稳定（会分解）。另有 {fn} 个真稳定的被漏掉。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this made-up example, a small energy error still gives wrong stability calls, because points sit so close to the string.',
                 '在这个虚构例子里，能量误差虽小，仍会误判稳定性，因为各点离那条线太近。'), {
        'sb-1': {'fill': RED}, 'sv-1': {'fill': RED},
        'sb-2': {'fill': PURPLE}, 'sv-2': {'fill': PURPLE},
    })

    return sc


dims = {'convex-hull-stability-trap': scene_convex_hull_stability_trap().write(OUT, 'convex-hull-stability-trap')}
print(json.dumps(dims))
