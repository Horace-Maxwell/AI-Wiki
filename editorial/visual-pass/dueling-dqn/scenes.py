import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

v_val = 2.0
raw_a = np.array([1.0, 2.0, 3.0])
mean_a = float(raw_a.mean())           # 2.0
cent_a = raw_a - mean_a                # [-1, 0, 1]
q_vals = v_val + cent_a                # [1, 2, 3]

shift = 7.0
raw_shifted = raw_a + shift            # [8, 9, 10]
mean_shifted = float(raw_shifted.mean())  # 9.0
q_shifted = v_val + (raw_shifted - mean_shifted)
assert np.allclose(q_vals, q_shifted)

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'dueling-dqn'
dims = {}


def scene_mean_centering_shift():
    sc = Scene(bi('Why adding 7 to every score changes nothing',
                  '为什么每个原始分同加 7，结果不变'), h=290)

    # Top mode banner
    sc.rect('hdr', 18, 12, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 31, bi('situation score = 2',
                                '局面分 = 2'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Left: 3 bars for the advantage stream (values in [-2, 10])
    # Zero line at zy = 188, scale = 11 px per unit (10 -> 110 px up to y=78; -1 -> 11 px down to y=199)
    zy = 188.0
    sc_y = 11.0
    bw = 30.0
    xs_a = [54, 102, 150]
    xs_q = [242, 290, 338]

    sc.line('zln', 28, zy, 378, zy, stroke=GREY, width=1.4, o=0)
    sc.line('div', 206, 56, 206, 212, stroke=DIM, width=1.3, dash='3 3', o=0)
    sc.text('lbl-l', 117, 58, bi('raw scores', '原始分'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('lbl-r', 305, 58, bi('final action values', '动作最终价值'), size=13, fill=TEAL, weight=700, o=0)

    def vbar(val):
        h = max(3.0, abs(val) * sc_y)
        y = zy - h if val >= 0 else zy
        return y, h

    # Advantage bars (start at raw_a = [1, 2, 3]) — value labels sit cleanly in a row below axis
    for i, val in enumerate(raw_a):
        y, h = vbar(val)
        sc.rect(f'ab-{i}', xs_a[i], y, bw, h, fill=BLUE, rx=3, o=0)
        sc.text(f'al-{i}', xs_a[i] + bw / 2, 214, f'a{i}', size=13, fill=GREY, o=0)
        sc.text(f'av-{i}', xs_a[i] + bw / 2, 232, f'{val:.0f}', size=13, fill=WHITE, weight=700, o=0)

    # Dashed mean line over advantage bars
    sc.line('mln', 42, zy - mean_a * sc_y, 192, zy - mean_a * sc_y, stroke=PURPLE, width=1.8, dash='4 3', o=0)

    # Final Q bars (Q = [1, 2, 3])
    for i, val in enumerate(q_vals):
        y, h = vbar(val)
        sc.rect(f'qb-{i}', xs_q[i], y, bw, h, fill=TEAL, rx=3, o=0)
        sc.text(f'ql-{i}', xs_q[i] + bw / 2, 214, f'a{i}', size=13, fill=GREY, o=0)
        sc.text(f'qv-{i}', xs_q[i] + bw / 2, 232, f'{val:.0f}', size=13, fill=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 248, 364, 30, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 268, bi('Raw scores +7, final values still 1, 2, 3',
                                 '原始分都加 7，最终价值仍是 1、2、3'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Raw advantages [1, 2, 3] with mean 2
    s1 = {'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1},
          'zln': {'o': 1}, 'div': {'o': 1}, 'lbl-l': {'o': 1}, 'mln': {'o': 1, 'stroke': YELLOW}}
    for i in range(3):
        s1[f'ab-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'av-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'al-{i}'] = {'o': 1}
    sc.change(bi('A network gives the situation one score, 2, and each of three actions a raw score. The dashed line is their average.',
                 '网络给当前局面打一个分 2，再给三个动作各打一个原始分。虚线是原始分的平均。'), s1)

    # Step 2: Subtract mean (2) -> centered advantages [-1, 0, 1]
    s2 = {'htxt': {'text': bi('subtract the average, 2', '减去平均值 2'), 'fill': YELLOW},
          'mln': {'y1': zy, 'y2': zy, 'stroke': PURPLE}}
    for i, val in enumerate(cent_a):
        y, h = vbar(val)
        s2[f'ab-{i}'] = {'y': y, 'height': h, 'fill': YELLOW}
        s2[f'av-{i}'] = {'text': f'{val:+.0f}' if val != 0 else '0', 'fill': YELLOW}
    sc.change(bi('Subtract that average from every raw score. Now one action is below zero, one at zero and one above.',
                 '每个原始分都减去这个平均。现在一个低于零，一个等于零，一个高于零。'), s2)

    # Step 3: Add V = 2 -> final Q = [1, 2, 3] (mean Q equals V = 2)
    s3 = {'htxt': {'text': bi('add the situation score, 2', '加上局面分 2'), 'fill': YELLOW},
          'lbl-r': {'o': 1}}
    for i in range(3):
        s3[f'ab-{i}'] = {'fill': BLUE}; s3[f'av-{i}'] = {'fill': WHITE}
        s3[f'qb-{i}'] = {'o': 1, 'fill': YELLOW}
        s3[f'qv-{i}'] = {'o': 1, 'fill': YELLOW}
        s3[f'ql-{i}'] = {'o': 1}
    sc.change(bi('Add the situation score, 2, to get the final action values. Their average is 2, not the highest value.',
                 '再加上局面分 2，得到各动作的最终价值。它们的平均是 2，而不是最高值。'), s3)

    # Step 4: Shift every raw advantage by +7 -> [8, 9, 10], mean jumps to 9, Q stays [1, 2, 3]!
    s4 = {'htxt': {'text': bi('raw scores +7: average is now 9', '原始分都加 7：平均变为 9'), 'fill': YELLOW},
          'mln': {'y1': zy - mean_shifted * sc_y, 'y2': zy - mean_shifted * sc_y, 'stroke': YELLOW}}
    for i, val in enumerate(raw_shifted):
        y, h = vbar(val)
        s4[f'ab-{i}'] = {'y': y, 'height': h, 'fill': YELLOW}
        s4[f'av-{i}'] = {'text': f'{val:.0f}', 'fill': YELLOW}
        s4[f'qb-{i}'] = {'fill': TEAL}; s4[f'qv-{i}'] = {'fill': TEAL}
    sc.change(bi('Now add 7 to every raw score. Their average rises by 7 too, so subtracting it leaves the final values unchanged.',
                 '现在给每个原始分都加 7。平均也升高 7，一减就抵消，最终价值不变。'), s4)

    # Step 5: Takeaway
    s5 = {'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE}, 'mln': {'stroke': PURPLE},
          'tbar': {'o': 1}, 'ttxt': {'o': 1}}
    for i in range(3):
        s5[f'ab-{i}'] = {'fill': BLUE}; s5[f'av-{i}'] = {'fill': WHITE}
    sc.change(bi('With this rule, the situation score is the average action value, and a shift shared by all raw scores cancels.',
                 '按这个规则，局面分就是各动作价值的平均；所有原始分共同的偏移会抵消。'), s5)

    return sc


dims['mean-centering-shift'] = scene_mean_centering_shift().write(OUT, 'mean-centering-shift')
print(json.dumps(dims))
