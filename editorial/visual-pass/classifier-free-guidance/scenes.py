import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('classifier-free-guidance')
potential = ns['potential']
moments = ns['moments']

xs = np.linspace(-3.0, 3.0, 61)
scales = [0, 1, 3, 7]
moms = {s: moments(s) for s in scales}


def density(s):
    lp = potential(xs, s)
    p = np.exp(lp - lp.max())
    area = float(np.trapezoid(p, xs)) if hasattr(np, 'trapezoid') else float(np.trapz(p, xs))
    return p / area


dens = {s: density(s) for s in scales}

OUT = R / 'public' / 'anim' / 'classifier-free-guidance'
dims = {}


def scene_guidance_morph():
    sc = Scene(bi('How higher guidance shifts the peak',
                  '调高引导强度如何推移并收窄分布'), h=288)

    ax = Axes(sc, 'ax', x=48, y=42, w=324, h=148,
              xlim=(-3.0, 3.0), ylim=(0.0, 0.85),
              xticks=[-3, -1.5, 0, 1.5, 3], yticks=[0, 0.4, 0.8],
              xlabel=bi('x', 'x'), ylabel=bi('density', '密度'), shown=False)

    # Zero divider line
    sc.line('zline', ax.X(0), ax.Y(0), ax.X(0), ax.Y(0.82), stroke=DIM, width=1.3, dash='3 3', o=0)

    # Reference curve for s=1 (true conditional), revealed from step 2 onward
    sc.polyline('ref-s1', ax.pts(xs, dens[1]), color=DIM, sw=1.8, dash='4 3', o=0)

    # Morphing active density curve (starts at s=0)
    sc.polyline('curve', ax.pts(xs, dens[0]), color=BLUE, sw=2.8, o=0)

    # Moving mean line
    sc.line('mean-ln', ax.X(moms[0]['mean']), ax.Y(0), ax.X(moms[0]['mean']), ax.Y(0.76),
            stroke=YELLOW, width=2.0, dash='4 2', o=0)

    # Top-right readout badge (clear of peak)
    sc.rect('badge', 18, 228, 364, 42, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)
    sc.text('b-s', 78, 254, 's = 0', size=14, fill=YELLOW, weight=700, o=0)
    sc.text('b-m', 196, 254, bi(f'mean {moms[0]["mean"]:.2f}', f'均值 {moms[0]["mean"]:.2f}'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('b-v', 318, 254, bi(f'var {moms[0]["variance"]:.3f}', f'方差 {moms[0]["variance"]:.3f}'),
            size=13, fill=GREY, weight=700, o=0)

    # Step 1: s = 0 (unconditional mixture)
    s1 = ax.show(1)
    s1.update({
        'zline': {'o': 1},
        'curve': {'o': 1, 'stroke': YELLOW},
        'mean-ln': {'o': 1},
        'badge': {'o': 1, 'stroke': YELLOW},
        'b-s': {'o': 1}, 'b-m': {'o': 1, 'fill': YELLOW}, 'b-v': {'o': 1},
    })
    sc.change(bi(f's is guidance strength. At s = 0 the label is ignored: centre {moms[0]["mean"]:.2f}, spread (variance) {moms[0]["variance"]:.3f}.',
                 f's 是引导强度。s = 0 时不看类别标签：中心 {moms[0]["mean"]:.2f}，分散程度（方差）{moms[0]["variance"]:.3f}。'), s1)

    # Step 2: s = 1 (ordinary positive conditional)
    m1, v1 = moms[1]['mean'], moms[1]['variance']
    sc.change(bi(f'At s = 1 we get the real positive group: the centre moves to {m1:.2f} and the spread drops to {v1:.3f}.',
                 f's = 1 得到真实的正类：中心移到 {m1:.2f}，方差降到 {v1:.3f}。'), {
        'ref-s1': {'o': 1},
        'curve': {'points': pts_str(ax.pts(xs, dens[1])), 'stroke': YELLOW},
        'mean-ln': {'x1': ax.X(m1), 'x2': ax.X(m1)},
        'b-s': {'text': 's = 1', 'fill': YELLOW},
        'b-m': {'text': bi(f'mean {m1:.2f}', f'均值 {m1:.2f}'), 'fill': YELLOW},
        'b-v': {'text': bi(f'var {v1:.3f}', f'方差 {v1:.3f}'), 'fill': WHITE},
    })

    # Step 3: s = 3 (extrapolating past conditional)
    m3, v3 = moms[3]['mean'], moms[3]['variance']
    sc.change(bi(f'Turn s up to 3: the peak moves past the dashed real group. Centre {m3:.2f}, variance {v3:.2f}.',
                 f'调到 s = 3，峰值越过虚线所示的真实正类：中心 {m3:.2f}，方差 {v3:.2f}。'), {
        'curve': {'points': pts_str(ax.pts(xs, dens[3])), 'stroke': YELLOW},
        'mean-ln': {'x1': ax.X(m3), 'x2': ax.X(m3)},
        'b-s': {'text': 's = 3', 'fill': YELLOW},
        'b-m': {'text': bi(f'mean {m3:.2f}', f'均值 {m3:.2f}'), 'fill': YELLOW},
        'b-v': {'text': bi(f'var {v3:.2f}', f'方差 {v3:.2f}'), 'fill': WHITE},
    })

    # Step 4: s = 7 (strong guidance narrows and pulls further away from overlap)
    m7, v7 = moms[7]['mean'], moms[7]['variance']
    sc.change(bi(f'At s = 7 almost nothing is left below zero: the centre reaches {m7:.2f} and the variance shrinks to {v7:.2f}.',
                 f's = 7 时零以下几乎什么都不剩：中心到 {m7:.2f}，方差缩到 {v7:.2f}。'), {
        'curve': {'points': pts_str(ax.pts(xs, dens[7])), 'stroke': YELLOW},
        'mean-ln': {'x1': ax.X(m7), 'x2': ax.X(m7)},
        'b-s': {'text': 's = 7', 'fill': YELLOW},
        'b-m': {'text': bi(f'mean {m7:.2f}', f'均值 {m7:.2f}'), 'fill': YELLOW},
        'b-v': {'text': bi(f'var {v7:.2f}', f'方差 {v7:.2f}'), 'fill': WHITE},
    })

    # Step 5: Takeaway
    sc.change(bi('In this example at one noise level, strong guidance does not copy the real group better; it changes it.',
                 '在这个固定噪声水平的例子里，强引导并没有更好地还原真实类别，而是改变了它。'), {
        'curve': {'stroke': TEAL},
        'mean-ln': {'stroke': TEAL},
        'badge': {'stroke': TEAL},
        'b-s': {'fill': TEAL},
        'b-m': {'fill': WHITE},
        'b-v': {'fill': GREY},
    })

    return sc


dims['guidance-morph'] = scene_guidance_morph().write(OUT, 'guidance-morph')
print(json.dumps(dims))
