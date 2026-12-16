import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('clinical-prediction')
p_old = ns['p_old']
p_new = ns['p_new']
y_eval = ns['y_eval']
auroc_fn = ns['auroc']
net_benefit = ns['net_benefit']
t_alert = float(ns['t_alert'])

auc_eval = float(auroc_fn(p_old, y_eval))
obs_pct = 100.0 * float(y_eval.mean())
old_mean_pct = 100.0 * float(p_old.mean())
new_mean_pct = 100.0 * float(p_new.mean())

alert_cut_pct = int(round(100.0 * t_alert))
old_flag_pct = 100.0 * float((p_old >= t_alert).mean())
new_flag_pct = 100.0 * float((p_new >= t_alert).mean())

ths = [0.02, 0.05, 0.10, 0.15, 0.20, 0.30]
nb_old = [float(net_benefit(p_old, y_eval, t)) for t in ths]
nb_new = [float(net_benefit(p_new, y_eval, t)) for t in ths]
nb_old_20 = float(net_benefit(p_old, y_eval, t_alert))
nb_new_20 = float(net_benefit(p_new, y_eval, t_alert))

OUT = R / 'public' / 'anim' / 'clinical-prediction'


def scene_recalibration_decision_curve():
    sc = Scene(bi('Why a risk score needs local recalibration',
                  '为什么风险评分换医院后要重新校准'), h=258)

    # Left panel: mean predicted risk vs observed event rate (%)
    ax_l = Axes(sc, 'axl', x=44, y=42, w=124, h=144,
                xlim=(0, 1), ylim=(0, 30),
                xticks=[], yticks=[0, 15, 30],
                ylabel=bi('risk (%)', '风险 (%)'), shown=False)

    base_l = ax_l.Y(0)
    y_obs = ax_l.Y(obs_pct)
    y_old = ax_l.Y(old_mean_pct)
    y_new = ax_l.Y(new_mean_pct)
    bx = ax_l.X(0.5)
    bw = 44

    sc.rect('risk-bar', bx - bw / 2, base_l, bw, 0, fill=RED, rx=4, o=0)
    sc.line('obs-line', ax_l.X(0.06), y_obs, ax_l.X(0.94), y_obs,
            stroke=WHITE, width=1.6, dash='4 3', o=0)
    sc.text('obs-lbl', ax_l.X(0.5), base_l + 20,
            bi(f'true rate {obs_pct:.1f}%', f'实际发生 {obs_pct:.1f}%'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('pred-val', bx, y_old - 8, f'{old_mean_pct:.1f}%',
            size=13, color=RED, weight=700, o=0)
    sc.text('auc-lbl', ax_l.X(0.5), base_l + 42,
            bi(f'ranking {auc_eval:.3f}', f'排序分 {auc_eval:.3f}'),
            size=13, color=BLUE, weight=700, o=0)

    # Right panel: decision curve (net benefit across thresholds 0.02..0.30)
    ax_r = Axes(sc, 'axr', x=226, y=42, w=150, h=144,
                xlim=(0, 0.32), ylim=(-0.07, 0.07),
                xticks=[0.1, 0.2, 0.3], yticks=[-0.06, 0.0, 0.06],
                xlabel=bi('alert cutoff', '告警阈值'),
                ylabel=bi('net benefit', '净获益'), shown=False)

    # Zero line = treat no one
    sc.line('zero-line', ax_r.X(0), ax_r.Y(0), ax_r.X(0.32), ax_r.Y(0),
            stroke=GREY, width=1.4, dash='3 3', o=0)

    sc.polyline('dc-old', ax_r.pts(ths, nb_old), stroke=RED, width=2.3, dash='4 3', o=0)
    sc.polyline('dc-new', ax_r.pts(ths, nb_new), stroke=TEAL, width=2.5, o=0)

    sc.circle('pt-old20', ax_r.X(t_alert), ax_r.Y(nb_old_20), 4.6, fill=RED, o=0)
    sc.circle('pt-new20', ax_r.X(t_alert), ax_r.Y(nb_new_20), 4.6, fill=TEAL, o=0)

    sc.text('lbl-old20', ax_r.X(t_alert) - 8, ax_r.Y(nb_old_20) + 15,
            f'{nb_old_20:.3f} ✗', size=13, color=RED, anchor='end', weight=700, o=0)
    sc.text('lbl-new20', ax_r.X(t_alert) + 8, ax_r.Y(nb_new_20) - 9,
            f'+{nb_new_20:.3f} ✓', size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Step 1: Outside hospital has 7.9% true event rate and 0.770 ranking score
    s1 = ax_l.show(1)
    s1.update({
        'obs-line': {'o': 1, 'stroke': YELLOW},
        'obs-lbl': {'o': 1, 'fill': YELLOW},
        'auc-lbl': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Invented example: at a new hospital only {obs_pct:.1f}% of patients have the event, and the model built elsewhere still ranks patients well ({auc_eval:.3f}).',
                 f'虚构例子：在新医院，只有 {obs_pct:.1f}% 的病人真的出现这种情况，别处建的模型仍能把病人排得不错（排序分 {auc_eval:.3f}）。'), s1)

    # Step 2: Predicted risk averages 24.8%, flooding a 20% alert list (49.2% flagged)
    sc.change(bi(f'Yet its risk numbers are far too high: the average prediction is {old_mean_pct:.1f}%, so an alert at {alert_cut_pct}% risk flags {old_flag_pct:.1f}% of all patients.',
                 f'但它给出的风险数字严重偏高：平均预测达 {old_mean_pct:.1f}%，风险超过 {alert_cut_pct}% 就告警的话，会标出 {old_flag_pct:.1f}% 的病人。'), {
        'obs-line': {'stroke': WHITE}, 'obs-lbl': {'fill': WHITE}, 'auc-lbl': {'fill': BLUE},
        'risk-bar': {'o': 1, 'y': y_old, 'height': base_l - y_old, 'fill': YELLOW},
        'pred-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Decision curve dives below 0 (-0.040 at 0.20 cutoff) -> net harm vs treating no one
    s3 = ax_r.show(1)
    s3.update({
        'risk-bar': {'fill': RED}, 'pred-val': {'fill': RED},
        'zero-line': {'o': 1},
        'dc-old': {'o': 1, 'stroke': YELLOW},
        'pt-old20': {'o': 1, 'fill': YELLOW},
        'lbl-old20': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On a decision curve (true catches minus weighted false alarms), net benefit at the {t_alert:.2f} cutoff is {nb_old_20:.3f}: worse than alerting no one (0).',
                 f'在决策曲线（真命中减去加权误报）上，{t_alert:.2f} 阈值处净获益跌到 0 以下（{nb_old_20:.3f}），不如全不告警。'), s3)

    # Step 4: Local recalibration shrinks predicted risk bar to 8.8% and lifts decision curve above 0
    sc.change(bi(f'Re-fitting the risk numbers to this hospital (recalibration): average {new_mean_pct:.1f}%, {new_flag_pct:.1f}% flagged, net benefit +{nb_new_20:.3f}. Ranking is unchanged.',
                 f'按本院数据重新校准风险数字后，平均降到 {new_mean_pct:.1f}%，告警占 {new_flag_pct:.1f}%，净获益升到 +{nb_new_20:.3f}，排序不变。'), {
        'dc-old': {'stroke': RED}, 'pt-old20': {'fill': RED}, 'lbl-old20': {'fill': RED},
        'risk-bar': {'y': y_new, 'height': base_l - y_new, 'fill': YELLOW},
        'pred-val': {'y': y_new - 12, 'fill': YELLOW, 'text': f'{new_mean_pct:.1f}%'},
        'dc-new': {'o': 1, 'stroke': YELLOW},
        'pt-new20': {'o': 1, 'fill': YELLOW},
        'lbl-new20': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this simulation, a model can rank patients well at a new hospital yet flood staff with alerts until its risk numbers are re-fitted there.',
                 '在这个模拟里，模型到了新医院，排序可以不差，但在按本院重新校准风险数字之前，仍可能让告警泛滥。'), {
        'risk-bar': {'fill': TEAL},
        'pred-val': {'fill': TEAL},
        'dc-new': {'stroke': TEAL},
        'pt-new20': {'fill': TEAL},
        'lbl-new20': {'fill': TEAL},
    })

    return sc


dims = {'recalibration-decision-curve': scene_recalibration_decision_curve().write(OUT, 'recalibration-decision-curve')}
print(json.dumps(dims))
