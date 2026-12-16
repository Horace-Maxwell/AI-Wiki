import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('slice-evaluation')
y = np.asarray(ns['y'])
a = np.asarray(ns['a'])
correct = np.asarray(ns['correct'], dtype=bool)
pvals = np.asarray(ns['pvals'], dtype=float)
real = np.asarray(ns['real'], dtype=bool)
holm = np.asarray(ns['holm'], dtype=bool)
m_slices = int(ns['m'])

ov_acc = float(correct.mean())

g11 = (y == 1) & (a == 1)
g00 = (y == 0) & (a == 0)
g10 = (y == 1) & (a == 0)
g01 = (y == 0) & (a == 1)

p11 = float(g11.mean() * 100.0)
p00 = float(g00.mean() * 100.0)
p10 = float(g10.mean() * 100.0)
p01 = float(g01.mean() * 100.0)

acc11 = float(correct[g11].mean())
acc00 = float(correct[g00].mean())
acc10 = float(correct[g10].mean())
wga = float(correct[g01].mean())

raw_rej = pvals < 0.05
n_real_flag = int(np.sum(raw_rej & real))
n_false_raw = int(np.sum(raw_rej & ~real))
n_holm_real = int(np.sum(holm & real))
n_holm_false = int(np.sum(holm & ~real))

OUT = R / 'public' / 'anim' / 'slice-evaluation'
dims = {}


def scene_hidden_slice_and_false_alarms():
    sc = Scene(bi('How averages hide failing slices',
                  '总体平均分如何掩盖失败的切片'), h=290)

    bx, bw = 122, 194

    def W_a(v):
        return round(max(2.0, bw * v), 1)

    x_ov = round(bx + bw * ov_acc, 1)

    # Overall average line
    sc.text('ov-hdr', 278, 24,
            bi(f'Overall: {ov_acc:.3f}', f'总体均分 {ov_acc:.3f}'),
            size=13, color=WHITE, weight=700, o=0)
    sc.line('ov-ln', x_ov, 31, x_ov, 149, color=GREY, sw=1.5, dash='4 3', o=0)

    g_rows = [
        ('g11', bi(f'Main B ({p11:.1f}%)', f'主流B ({p11:.1f}%)'), acc11, 36, BLUE, f'{acc11:.3f}'),
        ('g00', bi(f'Main A ({p00:.1f}%)', f'主流A ({p00:.1f}%)'), acc00, 65, BLUE, f'{acc00:.3f}'),
        ('g10', bi(f'Rare B ({p10:.1f}%)', f'少数B ({p10:.1f}%)'), acc10, 94, RED, f'{acc10:.3f} ✗'),
        ('g01', bi(f'Rare A ({p01:.1f}%)', f'少数A ({p01:.1f}%)'), wga, 123, RED, f'{wga:.3f} ✗'),
    ]
    for key, lbl, val, ry, col, vtxt in g_rows:
        sc.text(f'rl-{key}', 114, ry + 15, lbl, size=13, color=WHITE, anchor='end', weight=600, o=0)
        sc.rect(f'b-{key}', bx, ry, W_a(val), 20, fill=col, rx=3, o=0)
        sc.text(f'rv-{key}', bx + bw + 8, ry + 15, vtxt, size=13, color=col, anchor='start', weight=700, o=0)

    # Divider & multiple-slice search comparison (882 slices)
    sc.line('div-ln', 20, 158, 380, 158, color=DIM, sw=1.1, o=0)

    max_f = 95.0
    w_real = round(bw * (n_real_flag / max_f), 1)
    w_false = round(bw * (n_false_raw / max_f), 1)

    sc.text('rl-raw', 114, 185, bi('Raw p < 0.05', '未校正筛选'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('b-raw-t', bx, 170, w_real, 20, fill=TEAL, rx=3, o=0)
    sc.rect('b-raw-f', round(bx + w_real + 2.0, 1), 170, w_false, 20, fill=RED, rx=3, o=0)
    sc.text('rv-raw', bx + bw + 8, 185, f'{n_real_flag}+{n_false_raw} ✗', size=13, color=RED, anchor='start', weight=700, o=0)

    sc.text('rl-hlm', 114, 215, bi('Holm adjusted', 'Holm 校正后'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('b-hlm-t', bx, 200, w_real, 20, fill=TEAL, rx=3, o=0)
    sc.text('rv-hlm', bx + bw + 8, 215, f'{n_holm_real}+{n_holm_false} ✓', size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Takeaway banner
    sc.rect('bar', 18, 242, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 264,
            bi('Check worst-group accuracy; correct slice tests',
               '检查最差组准确率，并对切片搜索做校正'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: High overall accuracy driven by majority slices
    sc.change(bi(f'In this made-up data, overall accuracy looks strong at {ov_acc:.3f}, driven by two majority slices ({p11:.1f}% and {p00:.1f}% of rows) scoring above {acc00:.3f}.',
                 f'在这份虚构数据里，总体准确率高达 {ov_acc:.3f}，这主要靠分别占 {p11:.1f}% 和 {p00:.1f}% 的两个主流切片（均超 {acc00:.3f}）撑起。'), {
        'ov-hdr': {'o': 1, 'fill': YELLOW},
        'ov-ln': {'o': 1, 'stroke': YELLOW},
        'rl-g11': {'o': 1}, 'b-g11': {'o': 1, 'fill': YELLOW}, 'rv-g11': {'o': 1, 'fill': YELLOW},
        'rl-g00': {'o': 1}, 'b-g00': {'o': 1, 'fill': YELLOW}, 'rv-g00': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Two small rare slices fail badly (WGA 0.272)
    sc.change(bi(f'Two small slices ({p01:.1f}% of data each) where the shortcut fails crash to {acc10:.3f} and {wga:.3f}—barely denting the {ov_acc:.3f} average.',
                 f'两个各占 {p01:.1f}% 的少数切片因捷径失效跌到 {acc10:.3f} 和 {wga:.3f}，却几乎拉不动 {ov_acc:.3f} 的总体均分。'), {
        'ov-hdr': {'fill': WHITE}, 'ov-ln': {'stroke': GREY},
        'b-g11': {'fill': BLUE}, 'rv-g11': {'fill': BLUE},
        'b-g00': {'fill': BLUE}, 'rv-g00': {'fill': BLUE},
        'rl-g10': {'o': 1}, 'b-g10': {'o': 1, 'fill': YELLOW}, 'rv-g10': {'o': 1, 'fill': YELLOW},
        'rl-g01': {'o': 1}, 'b-g01': {'o': 1, 'fill': YELLOW}, 'rv-g01': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Unadjusted search across 882 slices creates 45 false alarms
    sc.change(bi(f'Scanning {m_slices} metadata slices at an unadjusted 0.05 threshold catches {n_real_flag} real problem slices—plus {n_false_raw} random false alarms.',
                 f'在 {m_slices} 个候选切片上直接按 0.05 阈值筛选，虽抓出 {n_real_flag} 个真问题，也混入 {n_false_raw} 个随机假警报。'), {
        'b-g10': {'fill': RED}, 'rv-g10': {'fill': RED},
        'b-g01': {'fill': RED}, 'rv-g01': {'fill': RED},
        'div-ln': {'o': 1},
        'rl-raw': {'o': 1},
        'b-raw-t': {'o': 1},
        'b-raw-f': {'o': 1, 'fill': YELLOW},
        'rv-raw': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Holm correction eliminates all 45 false alarms
    sc.change(bi(f'Applying Holm multiple-testing correction keeps all {n_holm_real} genuine slices and, in this run, cuts false alarms to {n_holm_false}.',
                 f'用 Holm 多重检验校正收紧门槛后，{n_holm_real} 个真问题切片全部保留，这次运行中假警报降为 {n_holm_false}。'), {
        'b-raw-f': {'fill': RED}, 'rv-raw': {'fill': RED},
        'rl-hlm': {'o': 1},
        'b-hlm-t': {'o': 1, 'fill': YELLOW},
        'rv-hlm': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Predefine critical slices, report worst-group accuracy with confidence intervals, and correct p-values when searching many slices.',
                 '事先锁定关键切片，连同置信区间报告最差组准确率；自动搜索大量切片时必须做多重检验校正。'), {
        'b-hlm-t': {'fill': TEAL}, 'rv-hlm': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, make_sc in [('hidden-slice-and-false-alarms', scene_hidden_slice_and_false_alarms)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
