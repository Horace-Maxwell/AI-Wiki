import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('llm-calibration')
demo = ns['demo']()
T_val = demo['temperature']
raw_c = demo['raw_confidences']
cal_c = demo['scaled_confidences']
test_acc = [0.52, 0.63, 0.70, 0.84]
shift_acc = [0.30, 0.40, 0.50, 0.60]
ece_raw = demo['metrics']['test']['raw']['ece_l1']
ece_cal = demo['metrics']['test']['scaled']['ece_l1']
ece_shf = demo['metrics']['shift']['scaled']['ece_l1']

OUT = R / 'public' / 'anim' / 'llm-calibration'
dims = {}


def scene_calibration_and_shift():
    sc = Scene(bi('Calibration works on test, breaks on shift',
                  '校准在同分布有效，遇分布变化会失效'), h=308)

    ax = Axes(sc, 'ax', x=44, y=38, w=176, h=176,
              xlim=(0.2, 1.05), ylim=(0.2, 1.05),
              xticks=[0.2, 0.4, 0.6, 0.8, 1.0], yticks=[0.2, 0.4, 0.6, 0.8, 1.0],
              xlabel=bi('confidence', '置信度'), ylabel=bi('accuracy', '准确率'),
              shown=False, equal=True)

    # Perfect calibration diagonal y = x
    sc.line('diag', ax.X(0.2), ax.Y(0.2), ax.X(1.0), ax.Y(1.0),
            color=GREY, sw=1.4, dash='4 3', o=0)

    # Connecting polyline for the 4 groups (starts at raw_c, test_acc)
    sc.polyline('curve', ax.pts(raw_c, test_acc), color=RED, sw=2.2, o=0)
    # Ghost of calibrated test curve (shown on shift step for comparison)
    sc.polyline('ghost', ax.pts(cal_c, test_acc), color=TEAL, sw=1.5, dash='3 3', o=0)

    for i in range(4):
        sc.circle(f'p-{i}', ax.X(raw_c[i]), ax.Y(test_acc[i]), 5.2, fill=RED, o=0)

    # Right summary card
    sc.rect('card', 238, 38, 148, 176, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c-hdr', 312, 60, bi('5-bin error (ECE)', '五箱校准误差'), size=13, color=GREY, weight=700, o=0)
    sc.text('r-raw', 312, 98, bi(f'raw: {ece_raw:.4f}', f'原始：{ece_raw:.4f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r-cal', 312, 134, bi(f'scaled: {ece_cal:.4f}', f'缩放：{ece_cal:.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r-shf', 312, 170, bi(f'shift: {ece_shf:.4f}', f'变化：{ece_shf:.4f}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 19 + 5,
            bi('Calibration fits one population, not a shifted one',
               '校准只匹配原分布，人群变化后会重新失准'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Raw test confidences sit below the diagonal
    s1 = ax.show(1)
    s1.update({
        'diag': {'o': 1}, 'curve': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'c-hdr': {'o': 1}, 'r-raw': {'o': 1, 'fill': YELLOW},
    })
    for i in range(4):
        s1[f'p-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this constructed test set, all four groups sit below the diagonal: raw confidence is too high (error {ece_raw:.4f}).',
                 f'在这个构造的测试集上，四组点都落在对角线下方，原始置信度偏高（误差 {ece_raw:.4f}）。'), s1)

    # Step 2: Temperature scaling slides the points left onto the diagonal
    s2 = {
        'r-raw': {'fill': RED},
        'curve': {'points': pts_str(ax.pts(cal_c, test_acc)), 'stroke': YELLOW},
        'r-cal': {'o': 1, 'fill': YELLOW},
    }
    for i in range(4):
        s2[f'p-{i}'] = {'cx': ax.X(cal_c[i]), 'cy': ax.Y(test_acc[i]), 'fill': YELLOW}
    sc.change(bi(f'Temperature scaling (T = {T_val:.2f}) slides the confidences left onto the diagonal, cutting test error to {ece_cal:.4f}.',
                 f'温度缩放（T = {T_val:.2f}）把置信度向左拉到对角线上，测试误差降到 {ece_cal:.4f}。'), s2)

    # Step 3: Shifted population drops accuracies vertically
    s3 = {
        'r-cal': {'fill': TEAL},
        'ghost': {'o': 0.75},
        'curve': {'points': pts_str(ax.pts(cal_c, shift_acc)), 'stroke': YELLOW},
        'r-shf': {'o': 1, 'fill': YELLOW},
    }
    for i in range(4):
        s3[f'p-{i}'] = {'cx': ax.X(cal_c[i]), 'cy': ax.Y(shift_acc[i]), 'fill': YELLOW}
    sc.change(bi(f'On a shifted population with lower accuracy, the same scaled scores drop far below the line: error jumps to {ece_shf:.4f}.',
                 f'换到准确率更低的人群，同一组缩放分数再次远离对角线，误差跃升至 {ece_shf:.4f}。'), s3)

    # Step 4: Takeaway
    s4 = {
        'curve': {'stroke': RED}, 'r-shf': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    for i in range(4):
        s4[f'p-{i}'] = {'fill': RED}
    sc.change(bi('In this small example, temperature scaling aligns confidence on a matching test set, but breaks when the population shifts.',
                 '在这个小例子里，温度缩放能在同分布测试集上对齐置信度，但遇到分布变化就会失效。'), s4)

    return sc


for name, fn in [('calibration-and-shift', scene_calibration_and_shift)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
