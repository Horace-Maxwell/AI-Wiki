import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('depth-estimation')
d = ns['demo']()
truth = np.array([1., 2., 3., 2., 3., 4.])
pred_raw = 2.0 * truth
pred_scaled, scale = ns['median_scale'](pred_raw, truth)

raw_m = d['raw_twice_depth']
aln_m = d['aligned_twice_depth']

OUT = R / 'public' / 'anim' / 'depth-estimation'
dims = {}


def scene_median_scale_illusion():
    sc = Scene(bi('How rescaling hides a 2× depth error',
                  '真值中位数缩放如何抹平两倍深度误差'), h=290)

    ax = Axes(sc, 'ax', x=44, y=38, w=206, h=172,
              xlim=(-0.5, 5.5), ylim=(0.0, 8.6),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 2, 4, 6, 8],
              xlabel=bi('pixel', '像素'), ylabel=bi('depth (m)', '深度 (m)'), shown=False)

    bw = 20
    # 6 vertical bars (start at pred_raw = 2 * truth, later shrink to truth)
    for i, (tr, pr) in enumerate(zip(truth, pred_raw)):
        xc = ax.X(i)
        y_pr = ax.Y(pr)
        h_pr = ax.Y(0) - y_pr
        sc.rect(f'bar-{i}', xc - bw / 2, y_pr, bw, h_pr, fill=BLUE, rx=3, o=0)
        # True depth horizontal tick mark
        y_tr = ax.Y(tr)
        sc.line(f'tr-{i}', xc - bw / 2 - 3, y_tr, xc + bw / 2 + 3, y_tr, stroke=TEAL, width=2.5, o=0)

    # Right readout card (x=262..386)
    sc.rect('card', 262, 38, 124, 172, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c-hdr', 324, 64, bi('raw metric', '原始指标'), size=13, fill=GREY, weight=700, o=0)
    sc.text('c-sc', 324, 96, bi('scale: ×1.0', '缩放：×1.0'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('c-ar', 324, 134, bi(f'rel. error {raw_m["AbsRel"]:.2f}', f'相对误差 {raw_m["AbsRel"]:.2f}'), size=13, fill=RED, weight=700, o=0)
    sc.text('c-d1', 324, 166, bi(f'pass rate {raw_m["delta1"]:.2f} ✗', f'达标率 {raw_m["delta1"]:.2f} ✗'), size=13, fill=RED, weight=700, o=0)
    sc.text('c-note', 324, 196, bi('teal = truth', '青线 = 真值'), size=13, fill=TEAL, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 246, 368, 30, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 202, 266, bi('Rescaling tests relative shape, not raw meters',
                                 '真值缩放只检验相对形状，不代表测准米数'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Show true depths (teal bars) and 2x predictions (blue bars)
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'c-note': {'o': 1}})
    for i in range(6):
        s1[f'tr-{i}'] = {'o': 1}
        s1[f'bar-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Synthetic 6-pixel example: every guessed depth (bar) is exactly twice the true depth (teal mark).',
                 '6 个像素的合成例子：每个猜出的深度（柱子）都正好是真实深度（青线）的两倍。'), s1)

    # Step 2: Raw metrics fail completely (AbsRel=1.00, delta1=0.00)
    s2 = {'c-hdr': {'o': 1}, 'c-sc': {'o': 1},
          'c-ar': {'o': 1, 'fill': YELLOW}, 'c-d1': {'o': 1, 'fill': YELLOW},
          'card': {'stroke': YELLOW}}
    for i in range(6):
        s2[f'bar-{i}'] = {'fill': BLUE}
    sc.change(bi(f'In raw metres every pixel is off by 100%: relative error {raw_m["AbsRel"]:.2f}, and no pixel passes the closeness test.',
                 f'直接按米比较，每个像素都差 100%：相对误差 {raw_m["AbsRel"]:.2f}，没有一个像素够接近。'), s2)

    # Step 3: Apply median scaling (x 0.50) -> bars shrink smoothly onto teal marks!
    s3 = {
        'card': {'stroke': YELLOW},
        'c-hdr': {'text': bi('after scaling', '缩放后指标')},
        'c-sc': {'text': bi(f'scale: ×{scale:.1f}', f'缩放：×{scale:.1f}'), 'fill': YELLOW},
        'c-ar': {'fill': RED}, 'c-d1': {'fill': RED},
    }
    for i, sc_val in enumerate(pred_scaled):
        y_s = ax.Y(sc_val)
        s3[f'bar-{i}'] = {'y': y_s, 'height': ax.Y(0) - y_s, 'fill': YELLOW}
    sc.change(bi(f'Compare the middle values (medians) of truth and guess, then multiply every guess by {scale:.1f}: bars meet the marks.',
                 f'比较真值与猜测的中位数（中间值），把所有猜测乘 {scale:.1f}：柱子正好落到青线上。'), s3)

    # Step 4: Metrics flip to perfect (0.00 / 1.00)
    s4 = {
        'c-sc': {'fill': WHITE},
        'c-ar': {'text': bi(f'rel. error {aln_m["AbsRel"]:.2f}', f'相对误差 {aln_m["AbsRel"]:.2f}'), 'fill': YELLOW},
        'c-d1': {'text': bi(f'pass rate {aln_m["delta1"]:.2f} ✓', f'达标率 {aln_m["delta1"]:.2f} ✓'), 'fill': YELLOW},
    }
    for i in range(6):
        s4[f'bar-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Now the error is {aln_m["AbsRel"]:.2f} and the pass rate {aln_m["delta1"]:.2f}, but only because we used the true answers to rescale.',
                 f'现在误差是 {aln_m["AbsRel"]:.2f}，达标率是 {aln_m["delta1"]:.2f}，但这是借用了标准答案才缩放出来的。'), s4)

    # Step 5: Takeaway
    sc.change(bi('So a perfect score after rescaling shows the depths are right relative to each other, not in metres.',
                 '所以缩放后的满分只说明远近比例对了，不代表模型自己能测准几米。'), {
        'card': {'stroke': TEAL},
        'c-ar': {'fill': TEAL}, 'c-d1': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['median-scale-illusion'] = scene_median_scale_illusion().write(OUT, 'median-scale-illusion')
print(json.dumps(dims))
