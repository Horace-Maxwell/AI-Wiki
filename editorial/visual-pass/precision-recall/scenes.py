import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('precision-recall')
prob = ns['prob']
y = ns['y']
prf = ns['prf']
best = ns['best']

ts = [round(float(v), 1) for v in np.arange(0.1, 0.95, 0.1)]
precs, recs, f1s = [], [], []
for t in ts:
    yhat = prob >= t
    tp_i = int(np.sum(yhat & (y == 1)))
    fp_i = int(np.sum(yhat & (y == 0)))
    fn_i = int(np.sum(~yhat & (y == 1)))
    p_i, r_i, f1_i = prf(tp_i, fp_i, fn_i)
    precs.append(p_i)
    recs.append(r_i)
    f1s.append(f1_i)

f1_val, t_f1 = float(best[1.0][0]), float(best[1.0][1])
f05_val, t_f05 = float(best[0.5][0]), float(best[0.5][1])
f2_val, t_f2 = float(best[2.0][0]), float(best[2.0][1])

r_lo, r_hi = recs[0], recs[-1]
p_lo, p_hi = precs[0], precs[-1]

OUT = R / 'public' / 'anim' / 'precision-recall'
dims = {}


def scene_threshold_tradeoff_fbeta():
    sc = Scene(bi('Trading recall for precision as cutoff rises',
                  '调高阈值时精确率与召回率的权衡'), h=290)

    ax = Axes(sc, 'ax', x=52, y=28, w=210, h=152,
              xlim=(0.05, 0.95), ylim=(0.0, 1.02),
              xticks=[0.1, 0.3, 0.5, 0.7, 0.9], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('Score cutoff', '分数阈值'), shown=False)

    # Curves
    sc.polyline('ln-rec', ax.pts(ts, recs), color=TEAL, sw=2.5, o=0)
    sc.polyline('ln-pre', ax.pts(ts, precs), color=BLUE, sw=2.5, o=0)
    sc.polyline('ln-f1', ax.pts(ts, f1s), color=PURPLE, sw=2.5, o=0)

    # Vertical threshold guides for F2 (0.2), F1 (0.3), F0.5 (0.5)
    sc.line('v-f1', ax.X(t_f1), ax.Y(0), ax.X(t_f1), ax.Y(f1_val), color=PURPLE, sw=1.5, dash='3 3', o=0)
    sc.line('v-f2', ax.X(t_f2), ax.Y(0), ax.X(t_f2), ax.Y(f2_val), color=TEAL, sw=1.4, dash='3 3', o=0)
    sc.line('v-f05', ax.X(t_f05), ax.Y(0), ax.X(t_f05), ax.Y(f05_val), color=BLUE, sw=1.4, dash='3 3', o=0)

    # Peak markers
    sc.circle('p-f1', ax.X(t_f1), ax.Y(f1_val), 5.0, fill=PURPLE, o=0)
    sc.circle('p-f2', ax.X(t_f2), ax.Y(f2_val), 4.8, fill=TEAL, o=0)
    sc.circle('p-f05', ax.X(t_f05), ax.Y(f05_val), 4.8, fill=BLUE, o=0)

    # Right-margin labels (x >= 270, completely right of Axes 52..262)
    sc.text('lbl-pre', 270, ax.Y(p_hi) + 5,
            bi(f'Precision ({p_hi:.2f})', f'精确率 ({p_hi:.2f})'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-f1', 270, ax.Y(f1_val) + 4,
            bi(f'Best F1 @ {t_f1:.1f}', f'最佳 F1 @ {t_f1:.1f}'),
            size=13, color=PURPLE, anchor='start', weight=700, o=0)
    sc.text('lbl-beta', 270, ax.Y(0.34) + 4,
            bi(f'F2@{t_f2:.1f} / F0.5@{t_f05:.1f}', f'F2@{t_f2:.1f} / F0.5@{t_f05:.1f}'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)
    sc.text('lbl-rec', 270, ax.Y(r_hi) - 2,
            bi(f'Recall ({r_hi:.2f})', f'召回率 ({r_hi:.2f})'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 18, 242, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 242 + 17 + 5,
            bi('Raising the cutoff trades recall for precision',
               '调高阈值会牺牲召回率来换取精确率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Recall drops as threshold rises
    s1 = ax.show(1)
    s1.update({
        'ln-rec': {'o': 1, 'stroke': YELLOW},
        'lbl-rec': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this simulated spam filter, as the score cutoff rises from 0.1 to 0.9, fewer emails are flagged, so recall falls from {r_lo:.3f} to {r_hi:.3f}.',
                 f'在这个模拟的垃圾邮件过滤器里，分数阈值从 0.1 升至 0.9 时，被拦截的邮件变少，召回率从 {r_lo:.3f} 降到 {r_hi:.3f}。'), s1)

    # Step 2: Precision rises in the opposite direction
    sc.change(bi(f'At the same time, the remaining flags are much surer hits, so precision climbs from {p_lo:.3f} up to {p_hi:.3f}.',
                 f'与此同时，留下来的报警把握大得多，精确率反向从 {p_lo:.3f} 攀升至 {p_hi:.3f}。'), {
        'ln-rec': {'stroke': TEAL}, 'lbl-rec': {'fill': TEAL},
        'ln-pre': {'o': 1, 'stroke': YELLOW},
        'lbl-pre': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: F1 balances both and peaks at 0.3
    sc.change(bi(f'The F1 score punishes extremes where either side is tiny, peaking in the middle at {f1_val:.3f} (cutoff {t_f1:.1f}).',
                 f'F1 分数会拉低任一侧过小的极端情况，在中间阈值 {t_f1:.1f} 处达到峰值 {f1_val:.3f}。'), {
        'ln-pre': {'stroke': BLUE}, 'lbl-pre': {'fill': BLUE},
        'ln-f1': {'o': 1, 'stroke': YELLOW},
        'v-f1': {'o': 1, 'stroke': YELLOW},
        'p-f1': {'o': 1, 'fill': YELLOW},
        'lbl-f1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Weighing recall more (F2 -> 0.2) vs precision more (F0.5 -> 0.5)
    sc.change(bi(f'Valuing recall more shifts the peak left to {t_f2:.1f} (F2); valuing precision more shifts it right to {t_f05:.1f} (F0.5).',
                 f'更看重召回率时最优阈值左移到 {t_f2:.1f}（F2）；更看重精确率时右移到 {t_f05:.1f}（F0.5）。'), {
        'ln-f1': {'stroke': PURPLE}, 'v-f1': {'stroke': PURPLE}, 'p-f1': {'fill': PURPLE}, 'lbl-f1': {'fill': PURPLE},
        'v-f2': {'o': 1, 'stroke': YELLOW}, 'p-f2': {'o': 1, 'fill': YELLOW},
        'v-f05': {'o': 1, 'stroke': YELLOW}, 'p-f05': {'o': 1, 'fill': YELLOW},
        'lbl-beta': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Precision and recall pull opposite ways; pick your priority before looking at the data to choose the cutoff.',
                 '精确率与召回率彼此拉扯；应在看结果前先按业务侧重定好衡量标准和阈值。'), {
        'v-f2': {'stroke': TEAL}, 'p-f2': {'fill': TEAL},
        'v-f05': {'stroke': BLUE}, 'p-f05': {'fill': BLUE},
        'lbl-beta': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, fn in [('threshold-tradeoff-fbeta', scene_threshold_tradeoff_fbeta)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
