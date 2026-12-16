import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('deepfakes')
n = int(ns['n'])
real = ns['real']
fam_a = ns['fam_a']
fam_b = ns['fam_b']
fam_c = ns['fam_c']
faces = ns['faces']
train_logreg = ns['train_logreg']
accuracy = ns['accuracy']
compress = ns['compress']

# Replay the deterministic test sequence from seed 2020
ns['rng'] = np.random.default_rng(2020)
x_tr = np.vstack([faces(n, real), faces(n, fam_a)])
y_tr = np.r_[np.zeros(n), np.ones(n)]
w, b = train_logreg(x_tr, y_tr)
test_real = faces(n, real)

acc_a = float(accuracy(w, b, test_real, faces(n, fam_a)))
acc_b = float(accuracy(w, b, test_real, faces(n, fam_b)))
_acc_c = float(accuracy(w, b, test_real, faces(n, fam_c)))
acc_comp = float(accuracy(w, b, compress(test_real, 0.4), compress(faces(n, fam_a), 0.4)))

tpr = float(ns['tpr'])
fpr = float(ns['fpr'])
wp_1 = tpr / (tpr + 1 * fpr)
wp_10k = tpr / (tpr + 10000 * fpr)
fa_1 = 1.0 - wp_1
fa_10k = 1.0 - wp_10k
coin = 0.5

assert round(acc_a, 3) == 0.872 and round(acc_comp, 3) == 0.659 and round(acc_b, 3) == 0.498 and round(wp_10k, 3) == 0.006

OUT = R / 'public' / 'anim' / 'deepfakes'
dims = {}


def scene_why_detectors_break():
    sc = Scene(bi('Why deepfake detectors break outside the lab',
                  '为什么深度伪造检测器出实验室就失灵'), h=296)

    # Top panel: Detector accuracy across conditions (bx0 = 140, bw = 180)
    bx0, bw = 140.0, 180.0
    sc.text('top-hd', 18, 20, bi('Detector accuracy', '检测准确率'),
            size=13, fill=GREY, anchor='start', weight=600, o=0)
    sc.text('coin-lbl', bx0 + bw * coin, 20, bi('0.5 coin flip', '0.5 抛硬币'),
            size=13, fill=GREY, o=0)
    sc.line('coin-ln', bx0 + bw * coin, 28, bx0 + bw * coin, 122,
            stroke=GREY, width=1.4, dash='3 3', o=0)

    rows = [
        ('a', bi('Known A', '已知家族 A'), acc_a, TEAL, 34),
        ('c', bi('Compressed A', '重度压缩 A'), acc_comp, BLUE, 66),
        ('b', bi('Unseen B', '未见家族 B'), acc_b, RED, 98),
    ]
    for key, lbl, val, col, ry in rows:
        sc.text(f'rl-{key}', 132, ry + 13, lbl, size=13, fill=WHITE, anchor='end', weight=600, o=0)
        sc.rect(f'rb-{key}', bx0, ry, bw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
        sc.rect(f'rf-{key}', bx0, ry, bw * val, 16, fill=col, rx=4, o=0)
        sc.text(f'rv-{key}', bx0 + bw + 8, ry + 13, f'{val:.3f}',
                size=13, fill=col, anchor='start', weight=700, o=0)

    # Bottom panel: Share of alarms that are real fakes vs false alarms
    ax0, aw = 32.0, 336.0
    sc.text('alm-hd', 200, 158,
            bi('Alarms at 1 : 1 real-to-fake', '1 : 1 流量下的警报构成'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.rect('alm-true', ax0, 172, aw * wp_1, 22, fill=TEAL, rx=3, o=0)
    sc.rect('alm-false', ax0 + aw * wp_1, 172, aw * fa_1, 22, fill=RED, rx=3, o=0)
    sc.text('alm-tl', ax0, 214,
            bi(f'✓ Real fake: {wp_1:.3f}', f'✓ 真伪造: {wp_1:.3f}'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.text('alm-fl', ax0 + aw, 214,
            bi(f'✗ False alarm: {fa_1:.3f}', f'✗ 误报真人: {fa_1:.3f}'),
            size=13, fill=RED, anchor='end', weight=700, o=0)

    # Bottom takeaway banner
    sc.rect('take-bg', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 250 + 17 + 5,
            bi('Combine detectors with provenance and context',
               '不要只看单个检测分，需结合来源证明与上下文'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Lab test on training generator A at 1:1 mix
    sc.change(bi(f'In a 1-to-1 lab test on its training generator, this synthetic detector reaches {acc_a:.3f} accuracy, and {wp_1:.3f} of alarms are real fakes.',
                 f'在 1 比 1 的同源实验室测试中，这个合成检测器准确率为 {acc_a:.3f}，警报中有 {wp_1:.3f} 是真伪造。'), {
        'top-hd': {'o': 1}, 'coin-lbl': {'o': 1}, 'coin-ln': {'o': 1},
        'rl-a': {'o': 1}, 'rb-a': {'o': 1}, 'rf-a': {'o': 1, 'fill': YELLOW}, 'rv-a': {'o': 1, 'fill': YELLOW},
        'alm-hd': {'o': 1},
        'alm-true': {'o': 1, 'fill': YELLOW},
        'alm-false': {'o': 1},
        'alm-tl': {'o': 1, 'fill': YELLOW},
        'alm-fl': {'o': 1},
    })

    # Step 2: Heavy compression drops accuracy on A from 0.872 to 0.659
    sc.change(bi(f'Heavy compression blurs the subtle traces the detector learned, pulling accuracy on that same generator down from {acc_a:.3f} to {acc_comp:.3f}.',
                 f'重度压缩会冲淡检测器学到的细微痕迹，同一生成器的准确率从 {acc_a:.3f} 跌到 {acc_comp:.3f}。'), {
        'rf-a': {'fill': TEAL}, 'rv-a': {'fill': TEAL},
        'alm-true': {'fill': TEAL}, 'alm-tl': {'fill': TEAL},
        'rl-c': {'o': 1, 'fill': YELLOW}, 'rb-c': {'o': 1},
        'rf-c': {'o': 1, 'fill': YELLOW}, 'rv-c': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Unseen generator B drops accuracy to 0.498 (coin flip)
    sc.change(bi(f'Facing an unseen generator that leaves different traces, accuracy drops to {acc_b:.3f}—no better than a {coin:.1f} coin flip.',
                 f'面对留下不同痕迹的新生成器，准确率跌至 {acc_b:.3f}，和 {coin:.1f} 的抛硬币猜测差不多。'), {
        'rl-c': {'fill': WHITE}, 'rf-c': {'fill': BLUE}, 'rv-c': {'fill': BLUE},
        'rl-b': {'o': 1, 'fill': YELLOW}, 'rb-b': {'o': 1},
        'rf-b': {'o': 1, 'fill': YELLOW}, 'rv-b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Base-rate trap at 10,000 : 1 real-to-fake -> precision collapses to 0.006
    sc.change(bi(f'Even on known fakes, when real faces outnumber fakes 10,000 to 1, false alarms flood in and only {wp_10k:.3f} of alarms are real fakes.',
                 f'即便面对已知伪造，当真人比伪造多 10,000 比 1 时，误报也会淹没警报，真伪造仅占 {wp_10k:.3f}。'), {
        'rl-b': {'fill': WHITE}, 'rf-b': {'fill': RED}, 'rv-b': {'fill': RED},
        'alm-hd': {'fill': YELLOW,
                   'text': bi('Alarms at 10,000 : 1 real-to-fake', '10,000 : 1 流量下的警报构成')},
        'alm-true': {'width': max(2.0, aw * wp_10k), 'fill': TEAL},
        'alm-false': {'x': ax0 + max(2.0, aw * wp_10k), 'width': aw - max(2.0, aw * wp_10k), 'fill': YELLOW},
        'alm-tl': {'fill': YELLOW,
                   'text': bi(f'✓ Real fake: {wp_10k:.3f}', f'✓ 真伪造: {wp_10k:.3f}')},
        'alm-fl': {'fill': YELLOW,
                   'text': bi(f'✗ False alarm: {fa_10k:.3f}', f'✗ 误报真人: {fa_10k:.3f}')},
    })

    # Step 5: Takeaway
    sc.change(bi('Compression, new generators and rare fakes all break standalone detectors, so verification needs provenance and context too.',
                 '压缩、新生成器和低基率都会击穿单一检测器，核验真伪还需结合来源证明与上下文。'), {
        'alm-hd': {'fill': WHITE},
        'alm-false': {'fill': RED},
        'alm-tl': {'fill': TEAL},
        'alm-fl': {'fill': RED},
        'take-bg': {'o': 1},
        'take-txt': {'o': 1},
    })

    return sc


dims['why-detectors-break'] = scene_why_detectors_break().write(OUT, 'why-detectors-break')
print(json.dumps(dims))
