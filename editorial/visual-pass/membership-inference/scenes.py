import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('membership-inference')
audit = ns['audit']
dp_sgd = ns['dp_sgd']
res_raw = ns['results'][100]

tpr_raw = float(res_raw['lira'][2]) * 100.0

sigmas = [0.0, 0.5, 1.0, 2.0]
dp_runs = [audit(100, dp_sgd(sig), seed=100) for sig in sigmas]
tprs = [float(r['lira'][2]) * 100.0 for r in dp_runs]
accs = [float(r['test']) * 100.0 for r in dp_runs]

tpr_0, tpr_05, tpr_10, tpr_20 = tprs
acc_0, acc_05, acc_10, acc_20 = accs

OUT = R / 'public' / 'anim' / 'membership-inference'
dims = {}


def scene_audit_and_dp_defence():
    sc = Scene(bi('How private training hides who was in data',
                  '隐私训练如何隐藏谁在训练数据里'), h=256)

    ax = Axes(sc, 'ax', x=48, y=22, w=228, h=166,
              xlim=(-0.15, 2.15), ylim=(0, 10.5),
              xticks=[0, 0.5, 1, 1.5, 2], yticks=[0, 5, 10],
              xlabel=bi('training noise σ (cap kept on)', '训练噪声 σ（限幅保持开启）'),
              shown=False)

    # 1% random-guessing baseline for an audit at 1% false-alarm rate
    sc.line('ln-chance', ax.X(-0.15), ax.Y(1.0), ax.X(2.15), ax.Y(1.0),
            color=DIM, sw=1.4, dash='4 3', o=0)
    sc.text('lbl-chance', 286, ax.Y(1.0) + 4,
            bi('1% = guessing', '1% = 瞎猜'),
            size=13, color=GREY, anchor='start', o=0)

    # Unprotected ordinary training dot at x = 0 (9.60%) + arrow down to clipped sigma = 0 (6.98%)
    sc.circle('p-raw', ax.X(0.0), ax.Y(tpr_raw), 4.8, fill=RED, o=0)
    sc.text('lbl-raw', ax.X(0.0) + 10, ax.Y(tpr_raw) + 4,
            bi(f'✗ ordinary: {tpr_raw:.2f}%', f'✗ 普通训练：{tpr_raw:.2f}%'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.arrow('arr-cap', ax.X(0.0), ax.Y(tpr_raw) + 7, ax.X(0.0), ax.Y(tpr_0) - 7,
             color=BLUE, sw=1.8, o=0)

    # 4-point polyline for DP-SGD sweep sigma = 0.0, 0.5, 1.0, 2.0
    pts_all = [(ax.X(sig), ax.Y(tpr)) for sig, tpr in zip(sigmas, tprs)]
    p0, p05, p10, p20 = pts_all
    sc.polyline('curve', [p0, p05, p10, p10], color=BLUE, sw=2.5, o=0)

    for idx, (px, py) in enumerate(pts_all):
        sc.circle(f'p-{idx}', px, py, 4.6, fill=BLUE, o=0)

    sc.text('lbl-cap', ax.X(0.0) + 10, ax.Y(tpr_0) + 4,
            bi(f'capped: {tpr_0:.2f}% (acc {acc_0:.1f}%)', f'限幅：{tpr_0:.2f}%（准确率 {acc_0:.1f}%）'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Final point readout in right margin
    sc.text('lbl-end', 286, 128,
            bi(f'✓ {tpr_20:.2f}%', f'✓ {tpr_20:.2f}%'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('lbl-acc', 286, 150,
            bi(f'accuracy: {acc_20:.1f}%', f'准确率：{acc_20:.1f}%'),
            size=13, color=GREY, anchor='start', weight=700, o=0)

    # Step 1: Unprotected model leaks 9.60% of members at 1% false-alarm rate
    s1 = ax.show(1)
    s1.update({
        'ln-chance': {'o': 1}, 'lbl-chance': {'o': 1},
        'p-raw': {'o': 1, 'fill': YELLOW},
        'lbl-raw': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up example: an attacker allowed 1 false alarm per 100 non-members still spots {tpr_raw:.2f}% of the training records, far above 1% guessing.',
                 f'虚构例子：攻击者每 100 个非训练记录只允许误报 1 个，仍能认出 {tpr_raw:.2f}% 的训练记录，远高于 1% 的瞎猜。'), s1)

    # Step 2: Capping per-record updates (sigma = 0) drops caught share to 6.98%
    sc.change(bi(f'Now no single record may push the model too hard at any step. The attacker spots {tpr_0:.2f}%, and test accuracy is {acc_0:.1f}%.',
                 f'现在每一步里，任何一条记录都不能把模型推得太猛。攻击者认出 {tpr_0:.2f}%，测试准确率是 {acc_0:.1f}%。'), {
        'p-raw': {'fill': RED}, 'lbl-raw': {'fill': RED},
        'arr-cap': {'o': 1, 'stroke': YELLOW},
        'p-0': {'o': 1, 'fill': YELLOW},
        'lbl-cap': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Adding noise sigma = 0.5 and 1.0 drops exposure to 3.71% and 2.03%
    sc.change(bi(f'Adding random noise to training (strength 0.5, then 1.0) cuts what the attacker spots to {tpr_05:.2f}%, then {tpr_10:.2f}%.',
                 f'在训练中加入随机噪声（强度 0.5，再到 1.0），攻击者认出的比例降到 {tpr_05:.2f}%，再到 {tpr_10:.2f}%。'), {
        'arr-cap': {'stroke': GREY},
        'p-0': {'fill': BLUE}, 'lbl-cap': {'fill': BLUE},
        'curve': {'o': 1, 'stroke': YELLOW},
        'p-1': {'o': 1, 'fill': YELLOW},
        'p-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Noise sigma = 2.0 reaches guessing (0.85%), accuracy drops to 62.8%
    sc.change(bi(f'With noise 2.0 the attacker spots {tpr_20:.2f}%, about guessing level. But test accuracy falls from {acc_0:.1f}% to {acc_20:.1f}%.',
                 f'噪声强度 2.0 时，攻击者认出 {tpr_20:.2f}%，约等于瞎猜。但测试准确率从 {acc_0:.1f}% 降到 {acc_20:.1f}%。'), {
        'p-1': {'fill': BLUE}, 'p-2': {'fill': BLUE},
        'curve': {'points': pts_str([p0, p05, p10, p20]), 'stroke': YELLOW},
        'p-3': {'o': 1, 'fill': YELLOW},
        'lbl-end': {'o': 1, 'fill': YELLOW},
        'lbl-acc': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway frame
    sc.change(bi(f'In this small example, a step limit plus noise brought the attacker down to guessing, at the cost of some accuracy ({acc_20:.1f}%).',
                 f'在这个小例子里，限制每步加上噪声，把攻击者压到只是瞎猜的水平，代价是一些准确率（{acc_20:.1f}%）。'), {
        'curve': {'stroke': TEAL},
        'p-3': {'fill': TEAL},
        'lbl-end': {'fill': TEAL},
        'lbl-acc': {'fill': WHITE},
    })

    return sc


dims['audit-and-dp-defence'] = scene_audit_and_dp_defence().write(OUT, 'audit-and-dp-defence')
print(json.dumps(dims))
