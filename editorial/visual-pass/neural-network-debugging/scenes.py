import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('neural-network-debugging')
good = ns['good']
bad = ns['bad']
reference = ns['reference']
disc = float(np.max(np.abs(bad - reference)))
n_params = int(reference.size)

OUT = R / 'public' / 'anim' / 'neural-network-debugging'


def scene_nudge_gradient_check():
    sc = Scene(bi('Why falling error can still hide a bug',
                  '误差下降也可能藏着程序错误'), h=252)

    def X(v):
        return 68.0 + ((float(v) + 0.16) / 0.22) * 276.0

    x0 = X(0.0)

    # Top legend
    sc.rect('leg-b', 72, 12, 14, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-bt', 92, 21, bi('nudge test', '微调实测'),
            size=13, fill=BLUE, anchor='start', weight=600, o=0)
    sc.rect('leg-c', 206, 12, 14, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-ct', 226, 21, bi('code formula', '代码公式'),
            size=13, fill=WHITE, anchor='start', weight=600, o=0)

    # Discrepancy bracket above parameter a
    xa_bad = X(bad[0])
    xa_ref = X(reference[0])
    sc.line('gap-ln', xa_bad, 54, xa_ref, 54, stroke=YELLOW, width=2.2, o=0)
    sc.line('gap-t1', xa_bad, 50, xa_bad, 58, stroke=YELLOW, width=1.8, o=0)
    sc.line('gap-t2', xa_ref, 50, xa_ref, 58, stroke=YELLOW, width=1.8, o=0)
    sc.text('gap-txt', (xa_bad + xa_ref) / 2.0, 44, f'{disc:.3f}',
            size=13, fill=YELLOW, weight=700, o=0)

    # Zero axis
    sc.line('zero-ln', x0, 62, x0, 218, stroke=GREY, width=1.5, o=0)
    sc.text('zero-lbl', x0, 238, '0', size=13, fill=GREY, o=0)

    names = ('a', 'b', 'c', 'd')
    rys = (78, 118, 158, 198)
    ok_flags = (False, False, True, True)

    for j, (nm, ry, ok) in enumerate(zip(names, rys, ok_flags)):
        sc.text(f'p-{nm}', 38, ry + 5, nm, size=15, fill=WHITE, weight=700, o=0)

        # Nudge reference bar (starts collapsed at x0)
        sc.rect(f'ref-{nm}', x0, ry - 9, 0.5, 8, fill=BLUE, rx=2, o=0)
        # Buggy code bar (starts collapsed at x0)
        sc.rect(f'cod-{nm}', x0, ry + 2, 0.5, 8, fill=TEAL if ok else RED, rx=2, o=0)

        mark = '✓' if ok else '✗'
        sc.text(f'mk-{nm}', 368, ry + 5, mark, size=15,
                fill=TEAL if ok else RED, weight=700, o=0)

    def bar_geom(v):
        xv = X(v)
        return {'x': min(x0, xv), 'width': max(0.5, abs(xv - x0))}

    # Step 1: Nudge each of the 4 weights slightly to get true slopes
    s1 = {'zero-ln': {'o': 1}, 'zero-lbl': {'o': 1}, 'leg-b': {'o': 1, 'fill': YELLOW}, 'leg-bt': {'o': 1, 'fill': YELLOW}}
    for j, nm in enumerate(names):
        s1[f'p-{nm}'] = {'o': 1}
        s1[f'ref-{nm}'] = {'o': 1, 'fill': YELLOW, **bar_geom(reference[j])}
    sc.change(bi(f'Nudge each of the {n_params} weights slightly to measure how much the error really changes: its true slope.',
                 f'逐个微调 {n_params} 个权重，直接测出误差随之变化的真实斜率。'), s1)

    # Step 2: Check output weights c and d -> match!
    s2 = {'leg-b': {'fill': BLUE}, 'leg-bt': {'fill': BLUE},
          'leg-c': {'o': 1, 'fill': YELLOW}, 'leg-ct': {'o': 1, 'fill': YELLOW}}
    for nm in names:
        s2[f'ref-{nm}'] = {'fill': BLUE}
    for j, nm in ((2, 'c'), (3, 'd')):
        s2[f'p-{nm}'] = {'fill': YELLOW}
        s2[f'cod-{nm}'] = {'o': 1, 'fill': YELLOW, **bar_geom(bad[j])}
        s2[f'mk-{nm}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Compare a buggy formula on output weights c and d first: both match the nudge test ({reference[2]:.2f} and {reference[3]:.2f}).',
                 f'先核对输出权重 c 和 d：错误公式算出的 {reference[2]:.2f} 与 {reference[3]:.2f} 都能对上微调实测。'), s2)

    # Step 3: Check hidden weights a and b -> mismatch!
    s3 = {'leg-c': {'fill': RED}, 'leg-ct': {'fill': WHITE},
          'p-c': {'fill': WHITE}, 'p-d': {'fill': WHITE},
          'cod-c': {'fill': TEAL}, 'cod-d': {'fill': TEAL},
          'mk-c': {'fill': TEAL}, 'mk-d': {'fill': TEAL}}
    for j, nm in ((0, 'a'), (1, 'b')):
        s3[f'p-{nm}'] = {'fill': YELLOW}
        s3[f'cod-{nm}'] = {'o': 1, 'fill': YELLOW, **bar_geom(bad[j])}
        s3[f'mk-{nm}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Now check hidden weights a and b: a overshoots to {bad[0]:.2f} instead of {reference[0]:.2f}, and b falls short.',
                 f'再查隐藏权重 a 和 b：a 算成 {bad[0]:.2f}（应为 {reference[0]:.2f}），b 也偏小。'), s3)

    # Step 4: Highlight the 0.031 gap and same-side-of-zero trap
    sc.change(bi(f'Every bar still lies on the right side of 0, so the error may still fall even with a {disc:.3f} slope bug.',
                 f'所有条形仍在 0 的正确一侧，所以哪怕斜率差了 {disc:.3f}，误差仍可能下降。'), {
        'p-a': {'fill': WHITE}, 'p-b': {'fill': WHITE},
        'cod-a': {'fill': RED}, 'cod-b': {'fill': RED},
        'mk-a': {'fill': RED}, 'mk-b': {'fill': RED},
        'gap-ln': {'o': 1, 'stroke': YELLOW},
        'gap-t1': {'o': 1, 'stroke': YELLOW},
        'gap-t2': {'o': 1, 'stroke': YELLOW},
        'gap-txt': {'o': 1, 'fill': YELLOW},
        'zero-ln': {'stroke': YELLOW},
        'zero-lbl': {'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('A falling error does not prove the code is right; isolate and check every part against a tiny nudge.',
                 '误差下降不证明程序正确；必须拆开部件，逐项同微调结果核对。'), {
        'zero-ln': {'stroke': GREY},
        'zero-lbl': {'fill': GREY},
        'gap-ln': {'stroke': RED},
        'gap-t1': {'stroke': RED},
        'gap-t2': {'stroke': RED},
        'gap-txt': {'fill': RED},
    })

    return sc


dims = {'nudge-gradient-check': scene_nudge_gradient_check().write(OUT, 'nudge-gradient-check')}
print(json.dumps(dims))
