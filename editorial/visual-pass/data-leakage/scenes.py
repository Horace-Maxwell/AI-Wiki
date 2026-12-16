import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('data-leakage')
logistic_acc = ns['logistic_acc']
w_leak = ns['w_leak']
w_clean = ns['w_clean']
with_leak = ns['with_leak']
at_prediction = ns['at_prediction']
x = ns['x']
y = ns['y']

te2 = np.arange(len(y) - len(at_prediction), len(y))
acc_leak_off = float(logistic_acc(w_leak, with_leak[te2], y[te2]))
acc_leak_live = float(logistic_acc(w_leak, at_prediction, y[te2]))
acc_clean = float(logistic_acc(w_clean, x[te2], y[te2]))
gap = acc_leak_off - acc_leak_live

assert round(acc_leak_off, 3) == 0.906
assert round(acc_leak_live, 3) == 0.561
assert round(acc_clean, 3) == 0.728

OUT = R / 'public' / 'anim' / 'data-leakage'
dims = {}


def scene_target_leak_time_cut():
    sc = Scene(bi('How a future clue inflates offline accuracy',
                  '来自未来的线索如何虚增离线分数'), h=292)

    # Top: Prediction-time boundary and two feature boxes
    sc.rect('f-ok', 20, 32, 162, 34, fill='#152238', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('f-ok-t', 101, 54, bi('✓ Symptoms (before)', '✓ 早期症状（预测前）'),
            size=13, color=BLUE, weight=600, o=0)

    sc.text('cut-t', 200, 21, bi('Prediction time', '预测时刻'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.line('cut-ln', 200, 27, 200, 72, color=YELLOW, sw=1.8, dash='4 3', o=0)

    sc.rect('f-bad', 218, 32, 162, 34, fill='#281924', stroke=RED, sw=1.5, rx=6, o=0)
    sc.text('f-bad-t', 299, 54, bi('✗ Treated (after)', '✗ 已治疗（诊断后）'),
            size=13, color=RED, weight=600, o=0)

    # Bottom slope chart: Offline test (x=104) -> Real use (x=262)
    x_ax, x_off, x_live, x_end = 54, 104, 262, 286
    y_top, y_bot = 96, 212
    v_lo, v_hi = 0.45, 1.00

    def Y(v):
        return y_bot - (v - v_lo) / (v_hi - v_lo) * (y_bot - y_top)

    sc.line('y-ax', x_ax, y_top, x_ax, y_bot, color=GREY, sw=1.4, o=0)
    sc.line('x-ax', x_ax, y_bot, x_end, y_bot, color=GREY, sw=1.4, o=0)
    for tv, lab in [(1.0, '1.0'), (0.75, '0.75'), (0.5, '0.5')]:
        sc.text(f'yt-{lab}', x_ax - 7, Y(tv) + 4, lab, size=13, color=GREY, anchor='end', o=0)

    sc.text('xl-off', x_off, 230, bi('Offline test', '离线测试'), size=13, color=GREY, weight=600, o=0)
    sc.text('xl-live', x_live, 230, bi('Real use', '实际预测时'), size=13, color=GREY, weight=600, o=0)

    y_lo_off = Y(acc_leak_off)
    y_lo_live = Y(acc_leak_live)
    y_cl = Y(acc_clean)

    # Slope lines (drawn before points/labels, shortened by radius so they don't cross labels)
    sc.line('ln-clean', x_off, y_cl, x_live, y_cl, color=TEAL, sw=2.4, o=0)
    sc.line('ln-leak', x_off, y_lo_off, x_live, y_lo_live, color=RED, sw=2.4, o=0)

    # Optimism gap guides
    sc.line('gap-h', x_off + 6, y_lo_off, x_live, y_lo_off, color=GREY, sw=1.2, dash='3 3', o=0)
    sc.arrow('gap-arr', x_live, y_lo_off + 2, x_live, y_lo_live - 7, color=YELLOW, width=1.8, o=0)
    sc.text('gap-lbl', 274, (y_lo_off + y_cl) / 2 - 4,
            bi(f'Drop −{gap:.3f}', f'虚高 −{gap:.3f}'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Points
    sc.circle('p-leak-off', x_off, y_lo_off, 5.0, fill=RED, o=0)
    sc.circle('p-clean-off', x_off, y_cl, 5.0, fill=TEAL, o=0)
    sc.circle('p-clean-live', x_live, y_cl, 5.0, fill=TEAL, o=0)
    sc.circle('p-leak-live', x_live, y_lo_live, 5.0, fill=RED, o=0)

    # Labels placed away from lines and circles
    sc.text('lbl-leak-off', x_off, y_lo_off - 11, f'{acc_leak_off:.3f}', size=13, color=RED, weight=700, o=0)
    sc.text('lbl-clean-off', x_off, y_cl + 20, f'{acc_clean:.3f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('lbl-clean-live', 274, y_cl + 4,
            bi(f'Clean {acc_clean:.3f} ✓', f'无泄漏 {acc_clean:.3f} ✓'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('lbl-leak-live', 274, y_lo_live + 5,
            bi(f'Leaky {acc_leak_live:.3f} ✗', f'有泄漏 {acc_leak_live:.3f} ✗'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 18, 246, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 17 + 5,
            bi('Only use facts known at prediction time',
               '只用预测当下已经能拿到的信息'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show prediction-time cut and legitimate vs future feature
    sc.change(bi('At prediction time, only early symptoms exist. A "treated" flag recorded after diagnosis sits in the future.',
                 '预测当下只有早期症状可用；诊断后才记下的“已治疗”标志属于未来信息。'), {
        'f-ok': {'o': 1}, 'f-ok-t': {'o': 1},
        'cut-t': {'o': 1, 'fill': YELLOW}, 'cut-ln': {'o': 1, 'stroke': YELLOW},
        'f-bad': {'o': 1, 'stroke': YELLOW}, 'f-bad-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Offline test accuracy (leaky 0.906 vs clean 0.728)
    sc.change(bi(f'In an offline test that includes the future flag, the leaky model scores {acc_leak_off:.3f}, beating the clean model ({acc_clean:.3f}).',
                 f'若离线测试混入该未来标志，有泄漏的模型得 {acc_leak_off:.3f}，看似胜过无泄漏模型（{acc_clean:.3f}）。'), {
        'cut-t': {'fill': GREY}, 'cut-ln': {'stroke': GREY},
        'f-bad': {'stroke': RED}, 'f-bad-t': {'fill': RED},
        'y-ax': {'o': 1}, 'x-ax': {'o': 1},
        'yt-1.0': {'o': 1}, 'yt-0.75': {'o': 1}, 'yt-0.5': {'o': 1},
        'xl-off': {'o': 1}, 'xl-live': {'o': 1},
        'p-leak-off': {'o': 1, 'fill': YELLOW},
        'lbl-leak-off': {'o': 1, 'fill': YELLOW},
        'p-clean-off': {'o': 1},
        'lbl-clean-off': {'o': 1},
    })

    # Step 3: Real prediction time — future flag disappears, leaky plunges to 0.561
    sc.change(bi(f'In real use nobody is treated yet: the leaky model plunges to {acc_leak_live:.3f}, while the clean model stays at {acc_clean:.3f}.',
                 f'实际预测时还没人接受治疗：有泄漏的模型跌至 {acc_leak_live:.3f}，无泄漏模型仍保持 {acc_clean:.3f}。'), {
        'p-leak-off': {'fill': RED}, 'lbl-leak-off': {'fill': RED},
        'f-bad': {'o': 0.3}, 'f-bad-t': {'o': 0.3},
        'ln-clean': {'o': 1}, 'p-clean-live': {'o': 1}, 'lbl-clean-live': {'o': 1},
        'ln-leak': {'o': 1, 'stroke': YELLOW},
        'p-leak-live': {'o': 1, 'fill': YELLOW},
        'lbl-leak-live': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Optimism gap Delta = 0.345
    sc.change(bi(f'The leak created {gap:.3f} of false optimism ({acc_leak_off:.3f} down to {acc_leak_live:.3f}) and ranked the worse model higher.',
                 f'数据泄漏制造了 {gap:.3f} 的虚假优势（从 {acc_leak_off:.3f} 跌到 {acc_leak_live:.3f}），把更差的模型排在了前面。'), {
        'ln-leak': {'stroke': RED}, 'p-leak-live': {'fill': RED}, 'lbl-leak-live': {'fill': RED},
        'gap-h': {'o': 1}, 'gap-arr': {'o': 1, 'stroke': YELLOW}, 'gap-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Every feature, split, and preprocessing step must use only facts available when a real prediction is made.',
                 '所有特征、数据划分与预处理步骤，都只能使用真实预测那一刻已经存在的信息。'), {
        'gap-arr': {'stroke': RED}, 'gap-lbl': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, fn in [('target-leak-time-cut', scene_target_leak_time_cut)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
