import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('nesterov')
nag = ns['nag']
cm = ns['cm']

th_0 = nag[0][0]      # 1
th_1 = nag[1][0]      # 3/4
p_1 = nag[1][2]       # 5/8
nag_2 = nag[2][0]     # 15/32
cm_2 = cm[2][0]       # 7/16

OUT = R / 'public' / 'anim' / 'nesterov'


def scene_lookahead_slope_point():
    sc = Scene(bi('Measure the slope after coasting ahead',
                  '先顺着惯性滑一步，再测那里的坡度'), h=248)

    def X(v):
        return 44.0 + (float(v) / 1.05) * 326.0

    def Yf(v):
        fv = 0.5 * float(v) * float(v)
        return 142.0 - (fv / 0.55) * 108.0

    # Smooth quadratic bowl f(theta) = theta^2 / 2
    curve_pts = [(X(i / 60.0 * 1.04), Yf(i / 60.0 * 1.04)) for i in range(61)]
    sc.polyline('bowl', curve_pts, color=GREY, sw=2.2, o=0)

    # Minimum at 0 and starting point at 1
    sc.circle('pt-min', X(0), Yf(0), 4.0, fill=GREY, o=0)
    sc.text('lbl-min', X(0), 128, '0', size=13, fill=GREY, o=0)

    sc.circle('pt-0', X(th_0), Yf(th_0), 4.8, fill=BLUE, o=0)
    sc.text('lbl-0', X(th_0), Yf(th_0) - 14, f'{th_0}', size=14, fill=BLUE, weight=700, o=0)

    # Step 1 curved-hill jump arrow 1 -> 3/4 and point at 3/4
    sc.arrow('step1-arr', X(th_0) - 7, Yf(th_0) + 4, X(th_1) + 7, Yf(th_1) - 4,
             stroke=BLUE, width=2.0, o=0)
    sc.circle('pt-1', X(th_1), Yf(th_1), 5.0, fill=BLUE, o=0)
    sc.text('lbl-1', X(th_1), Yf(th_1) - 18, f'{th_1}', size=14, fill=BLUE, weight=700, o=0)

    # Tangent slope segment at 3/4 (slope = 3/4)
    d1 = 0.09
    t1_a, t1_b = float(th_1) - d1, float(th_1) + d1
    f1 = 0.5 * float(th_1) ** 2
    y1_a = 142.0 - ((f1 - float(th_1) * d1) / 0.55) * 108.0
    y1_b = 142.0 - ((f1 + float(th_1) * d1) / 0.55) * 108.0
    sc.line('tan-1', X(t1_a), y1_a, X(t1_b), y1_b, stroke=BLUE, width=2.6, o=0)

    # Lookahead point at 5/8 and its gentler tangent segment (slope = 5/8)
    sc.circle('pt-p1', X(p_1), Yf(p_1), 5.2, fill=PURPLE, o=0)
    sc.text('lbl-p1', 188, 86, bi(f'peek {p_1}', f'前瞻 {p_1}'),
            size=13, fill=PURPLE, weight=700, o=0)

    dp = 0.09
    tp_a, tp_b = float(p_1) - dp, float(p_1) + dp
    fp = 0.5 * float(p_1) ** 2
    yp_a = 142.0 - ((fp - float(p_1) * dp) / 0.55) * 108.0
    yp_b = 142.0 - ((fp + float(p_1) * dp) / 0.55) * 108.0
    sc.line('tan-p', X(tp_a), yp_a, X(tp_b), yp_b, stroke=PURPLE, width=2.6, o=0)

    # Vertical dashed alignment guides at 3/4 and 5/8
    sc.line('vg-1', X(th_1), Yf(th_1) + 8, X(th_1), 226, stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.line('vg-p', X(p_1), Yf(p_1) + 8, X(p_1), 226, stroke=DIM, width=1.2, dash='3 3', o=0)

    # Bottom comparison track 1: Classical momentum (3/4 -> 7/16)
    y_cm = 180.0
    sc.text('cm-nm', 22, y_cm + 5, bi('classical', '经典动量'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.arrow('cm-arr', X(th_1), y_cm, X(cm_2) + 6, y_cm, stroke=BLUE, width=2.3, o=0)
    sc.circle('cm-dot', X(cm_2), y_cm, 4.8, fill=BLUE, o=0)
    sc.text('cm-val', X(cm_2) - 10, y_cm + 5, f'{cm_2}',
            size=14, fill=BLUE, anchor='end', weight=700, o=0)

    # Bottom comparison track 2: Nesterov (coast 3/4 -> 5/8, then gentler slope 5/8 -> 15/32)
    y_nag = 218.0
    sc.text('nag-nm', 22, y_nag + 5, bi('Nesterov', '前瞻动量'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.arrow('nag-coast', X(th_1), y_nag, X(p_1) + 5, y_nag, stroke=PURPLE, width=2.2, o=0)
    sc.circle('nag-pdot', X(p_1), y_nag, 4.2, fill=PURPLE, o=0)
    sc.arrow('nag-step', X(p_1), y_nag, X(nag_2) + 6, y_nag, stroke=TEAL, width=2.3, o=0)
    sc.circle('nag-dot', X(nag_2), y_nag, 4.8, fill=TEAL, o=0)
    sc.text('nag-val', X(nag_2) - 10, y_nag + 5, f'{nag_2}',
            size=14, fill=TEAL, anchor='end', weight=700, o=0)

    # Step 1: First step from 1 to 3/4 builds leftward speed
    sc.change(bi(f'Start at {th_0} on a curved hill aiming for 0. Step 1 lands at {th_1} and builds leftward speed.',
                 f'在通向 0 的弯坡上从 {th_0} 出发。第 1 步走到 {th_1}，并攒下向左的速度。'), {
        'bowl': {'o': 1},
        'pt-min': {'o': 1}, 'lbl-min': {'o': 1},
        'pt-0': {'o': 1}, 'lbl-0': {'o': 1},
        'step1-arr': {'o': 1, 'stroke': YELLOW},
        'pt-1': {'o': 1, 'fill': YELLOW},
        'lbl-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Classical momentum measures slope at 3/4 -> 7/16
    sc.change(bi(f'Classical momentum measures the slope right at {th_1} and adds its carried speed, reaching {cm_2}.',
                 f'经典动量直接在当前位置 {th_1} 测坡度，叠加上一步惯性后走到 {cm_2}。'), {
        'step1-arr': {'stroke': GREY},
        'pt-1': {'fill': BLUE}, 'lbl-1': {'fill': BLUE},
        'tan-1': {'o': 1, 'stroke': YELLOW},
        'vg-1': {'o': 1},
        'cm-nm': {'o': 1, 'fill': YELLOW},
        'cm-arr': {'o': 1, 'stroke': YELLOW},
        'cm-dot': {'o': 1, 'fill': YELLOW},
        'cm-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Nesterov first coasts ahead to 5/8 and measures the gentler slope there
    sc.change(bi(f'Nesterov first coasts ahead using its carried speed to {p_1}, then measures the gentler slope there.',
                 f'前瞻动量先顺着已有惯性滑到暂定点 {p_1}，再测那里更缓的坡度。'), {
        'tan-1': {'stroke': BLUE},
        'cm-nm': {'fill': BLUE}, 'cm-arr': {'stroke': BLUE},
        'cm-dot': {'fill': BLUE}, 'cm-val': {'fill': BLUE},
        'pt-p1': {'o': 1, 'fill': YELLOW},
        'lbl-p1': {'o': 1, 'fill': YELLOW},
        'tan-p': {'o': 1, 'stroke': YELLOW},
        'vg-p': {'o': 1},
        'nag-nm': {'o': 1, 'fill': YELLOW},
        'nag-coast': {'o': 1, 'stroke': YELLOW},
        'nag-pdot': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Gentler slope at 5/8 brakes slightly, landing at 15/32 instead of 7/16
    sc.change(bi(f'That gentler slope at {p_1} brakes slightly, landing at {nag_2} instead of {cm_2} with one slope check.',
                 f'{p_1} 处更缓的坡度提前轻踩刹车，同样只测一次坡度，落点变为 {nag_2}。'), {
        'pt-p1': {'fill': PURPLE}, 'lbl-p1': {'fill': PURPLE},
        'tan-p': {'stroke': PURPLE},
        'nag-coast': {'stroke': PURPLE}, 'nag-pdot': {'fill': PURPLE},
        'nag-nm': {'fill': YELLOW},
        'nag-step': {'o': 1, 'stroke': YELLOW},
        'nag-dot': {'o': 1, 'fill': YELLOW},
        'nag-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Nesterov reuses stored speed to peek ahead and measure one slope where momentum is taking it.',
                 '前瞻动量复用已有速度向前看一步，在动量即将到达的位置测一次坡度。'), {
        'nag-nm': {'fill': TEAL},
        'nag-step': {'stroke': TEAL},
        'nag-dot': {'fill': TEAL},
        'nag-val': {'fill': TEAL},
    })

    return sc


dims = {'lookahead-slope-point': scene_lookahead_slope_point().write(OUT, 'lookahead-slope-point')}
print(json.dumps(dims))
