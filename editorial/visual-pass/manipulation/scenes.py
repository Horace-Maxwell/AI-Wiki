import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('manipulation')
xL = float(ns['xL'])        # 0.10 m
xR0 = float(ns['xR0'])      # 0.60 m
rows = ns['rows']           # (s, xR, c, NL, NR, mode)

by_ms = {round(r[0] * 1000): r for r in rows}
r0 = by_ms[0]               # s=0.000, xR=0.600, c=0.500, NL=0.200, NR=0.800
r200 = by_ms[200]           # s=0.200, xR=0.400, c=0.300, NL=0.333, NR=0.667, S_l R
r300 = by_ms[300]           # s=0.300, xR=0.300, c=0.200, NL=0.500, NR=0.500, S_l S_r
r400 = by_ms[400]           # s=0.400, xR=0.200, c=0.150, NL=0.500, NR=0.500, S_l S_r

OUT = R / 'public' / 'anim' / 'manipulation'
dims = {}


def scene_meter_stick_contact_mode_switch():
    sc = Scene(bi('Sliding a meter stick without dropping it',
                  '不让米尺掉下来的滑动技巧'), h=320)

    # World horizontal coordinate x in [-0.40, 1.05] -> stage x in [24, 376]
    x_lo, x_hi = -0.40, 1.05
    px_lo, px_hi = 24.0, 376.0
    scale = (px_hi - px_lo) / (x_hi - x_lo)

    def X(xm):
        return px_lo + (float(xm) - x_lo) * scale

    # Reference ruler ticks along y = 186
    y_axis = 188.0
    sc.line('w-ax', X(-0.35), y_axis, X(1.02), y_axis, stroke=DIM, width=1.2, o=0)
    for xv in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
        sc.line(f'tk-{int(xv*10)}', X(xv), y_axis - 3, X(xv), y_axis + 3, stroke=DIM, width=1.2, o=0)
        sc.text(f'tl-{int(xv*10)}', X(xv), y_axis + 16, f'{xv:.1f}', size=13, color=GREY, o=0)

    # 1.0 m stick (COM is 0.50 m from its left end, so left end is at c - 0.50, width is 1.00 * scale)
    stick_y, stick_h = 68.0, 18.0
    stick_w = 1.00 * scale
    c0 = float(r0[2])
    sc.rect('stick', X(c0 - 0.50), stick_y, stick_w, stick_h,
            fill='#263854', stroke=BLUE, sw=1.8, rx=3, o=0)

    # Centre-of-mass (COM) marker on the stick + label above stick
    sc.circle('com', X(c0), stick_y + stick_h / 2, 5.0, fill=YELLOW, o=0)
    sc.text('l-com', X(c0), stick_y - 10,
            bi(f'centre of mass {c0:.2f} m', f'质心 {c0:.2f} m'),
            size=13, color=YELLOW, weight=700, o=0)

    # Fixed left finger at xL = 0.10 and sliding right finger at xR
    fy_top = stick_y + stick_h + 2
    max_bar = 76.0  # 1.0 mg -> 76 px normal-load bar downward from fy_top + 14

    def bar_h(n_frac):
        return max(6.0, float(n_frac) * max_bar)

    # Finger contact triangles / pads + normal-force load bars
    sc.circle('fg-l', X(xL), fy_top + 4, 5.2, fill=BLUE, o=0)
    sc.circle('fg-r', X(r0[1]), fy_top + 4, 5.2, fill=TEAL, o=0)

    sc.rect('nb-l', X(xL) - 7, fy_top + 14, 14, bar_h(r0[3]), fill=BLUE, rx=2, o=0)
    sc.rect('nb-r', X(r0[1]) - 7, fy_top + 14, 14, bar_h(r0[4]), fill=TEAL, rx=2, o=0)

    # Mode tags (R = stick, S = slide) next to each finger
    sc.text('m-l', X(xL) - 12, fy_top + 14, bi('slides', '滑动'), size=13, color=BLUE, anchor='end', weight=700, o=0)
    sc.text('m-r', X(r0[1]) + 12, fy_top + 14, bi('sticks', '粘住'), size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Clean readout card below world ruler
    sc.rect('card', 12, 222, 376, 34, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('st-txt', 200, 244,
            bi(f'Start: left carries {r0[3]:.2f}, right {r0[4]:.2f} of the weight',
               f'开始：左指承担 {r0[3]:.2f}，右指 {r0[4]:.2f}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 268, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 291,
            bi('Slow moves let the weight shift decide who slides',
               '慢慢移动，由重量的转移决定谁来滑动'),
            size=13, color=YELLOW, weight=700, o=0)

    def pose_update(row, hi_r=True, both_slide=False):
        _, xR, c_pos, nL, nR, _ = row
        return {
            'stick': {'x': X(c_pos - 0.50)},
            'com': {'cx': X(c_pos), 'fill': YELLOW},
            'l-com': {'x': X(c_pos), 'text': bi(f'centre of mass {c_pos:.2f} m', f'质心 {c_pos:.2f} m'), 'fill': YELLOW},
            'fg-r': {'cx': X(xR), 'fill': YELLOW if hi_r else TEAL},
            'nb-l': {'height': bar_h(nL), 'fill': YELLOW if both_slide else BLUE},
            'nb-r': {'x': X(xR) - 7, 'height': bar_h(nR), 'fill': YELLOW},
            'm-l': {'o': 1, 'text': bi('slides', '滑动'), 'fill': YELLOW if both_slide else BLUE},
            'm-r': {'o': 1, 'x': X(xR) + 12, 'text': bi('slides', '滑动') if both_slide else bi('sticks', '粘住'), 'fill': YELLOW},
        }

    # Step 1: Initial uneven weight split (0.20 mg on left, 0.80 mg on right)
    s1 = {'w-ax': {'o': 1}, 'stick': {'o': 1}, 'com': {'o': 1}, 'l-com': {'o': 1},
          'fg-l': {'o': 1}, 'fg-r': {'o': 1, 'fill': YELLOW},
          'nb-l': {'o': 1}, 'nb-r': {'o': 1, 'fill': YELLOW},
          'card': {'o': 1}, 'st-txt': {'o': 1, 'fill': YELLOW}}
    for xv in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
        s1[f'tk-{int(xv*10)}'] = {'o': 1}
        s1[f'tl-{int(xv*10)}'] = {'o': 1}
    sc.change(bi(f'Synthetic example: a stick rests on two fingers. The right finger is closer to the stick\'s centre, so it carries {r0[4]:.2f} of the weight.',
                 f'合成例子：米尺架在两指上。右指离米尺中心更近，承担 {r0[4]:.2f} 的重量。'), s1)

    # Step 2: Move right finger 0.20 m left -> mode S_l R (right sticks, left slides; COM rides to 0.30 m)
    s2 = pose_update(r200, hi_r=True, both_slide=False)
    s2['st-txt'] = {
        'text': bi(f'Left slides, right carries it: {r200[3]:.3f} and {r200[4]:.3f}',
                   f'左指滑动，右指带着走：{r200[3]:.3f} 和 {r200[4]:.3f}'),
        'fill': YELLOW,
    }
    sc.change(bi(f'Move the right finger slowly inward. The stick rides with it while the left finger slides, and the centre moves to {r200[2]:.2f} m.',
                 f'右指慢慢向内移动。米尺跟着右指走，左指在下面滑动，中心移到 {r200[2]:.2f} 米。'), s2)

    # Step 3: At 0.30 m moved (xR = 0.30 m), COM hits midpoint 0.20 m -> loads tie at 0.500 mg!
    s3 = pose_update(r300, hi_r=True, both_slide=True)
    s3['st-txt'] = {
        'text': bi(f'Both carry {r300[3]:.3f}: the switch happens here',
                   f'两指各承担 {r300[3]:.3f}：就在这里切换'),
        'fill': YELLOW,
    }
    sc.change(bi(f'After the right finger has moved {r300[0]:.2f} m, the centre is midway between the fingers, so both carry the same share, {r300[3]:.3f}.',
                 f'右指移动 {r300[0]:.2f} 米后，中心正好在两指中间，两指承担的重量相同，都是 {r300[3]:.3f}。'), s3)

    # Step 4: Further motion (s = 0.40 m, xR = 0.20 m) -> mode S_l S_r (both slide, COM stays centered at 0.15 m)
    s4 = pose_update(r400, hi_r=True, both_slide=True)
    s4['st-txt'] = {
        'text': bi(f'Both slide; the centre stays midway ({r400[2]:.2f} m) ✓',
                   f'两指都滑动；中心始终在中间（{r400[2]:.2f} m）✓'),
        'fill': YELLOW,
    }
    sc.change(bi(f'From here both fingers slide and the centre stays midway between them: {r400[2]:.2f} m when the right finger is at {r400[1]:.2f} m.',
                 f'从这里起两指都滑动，中心始终在两指中间：右指在 {r400[1]:.2f} 米时，中心在 {r400[2]:.2f} 米。'), s4)

    # Step 5: Takeaway
    sc.change(bi('Moving slowly, the weight shifts by itself from one finger sliding to both sliding. Moving fast can make the stick fall.',
                 '慢慢移动时，重量的转移会让滑动从一根手指自动变成两根；移动太快，米尺可能掉下来。'), {
        'com': {'fill': TEAL}, 'l-com': {'fill': TEAL},
        'fg-r': {'fill': TEAL},
        'nb-l': {'fill': TEAL}, 'nb-r': {'fill': TEAL},
        'm-l': {'fill': TEAL}, 'm-r': {'fill': TEAL},
        'st-txt': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['meter-stick-contact-mode-switch'] = scene_meter_stick_contact_mode_switch().write(
    OUT, 'meter-stick-contact-mode-switch'
)
print(json.dumps(dims))
