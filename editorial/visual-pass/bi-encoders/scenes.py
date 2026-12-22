import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bi-encoders')
d = ns['demo']()

# Gradient descent subtracts the score gradient: push = -grad
g_one = np.array(d['false_negative_gradient'], dtype=float)
g_multi = np.array(d['multi_positive_gradient'], dtype=float)
push_one = -g_one      # [+2/3, -1/3, -1/3]
push_multi = -g_multi  # [+1/6, +1/6, -1/3]

OUT = R / 'public' / 'anim' / 'bi-encoders'


def scene_false_negative_flips_push():
    sc = Scene(bi('How one label flips a document’s push',
                  '一个标签如何翻转文档评分的推动方向'), h=304)

    # Zero baseline across the middle of the chart (y = 148)
    MID_Y = 148
    SCALE = 92.0  # 1.0 unit = 92 px -> +0.67 is 61.6px up, -0.33 is 30.7px down
    XS = [84, 200, 316]

    sc.text('hdr', 200, 24,
            bi('3 tied documents: how each score is pushed',
               '3 篇同分文档：每个评分往哪边推'),
            size=13, fill=GREY, weight=700, o=0)

    # Label badges above each column
    sc.rect('lb-0', XS[0] - 42, 38, 84, 24, fill='#172136', stroke=TEAL, sw=1.3, rx=5, o=0)
    sc.text('lt-0', XS[0], 55, bi('Doc 0: +', '文档 0：正'), size=13, fill=TEAL, weight=700, o=0)

    sc.rect('lb-1', XS[1] - 48, 38, 96, 24, fill='#172136', stroke=RED, sw=1.3, rx=5, o=0)
    sc.text('lt-1', XS[1], 55, bi('Doc 1: − ?', '文档 1：误负'), size=13, fill=RED, weight=700, o=0)

    sc.rect('lb-2', XS[2] - 42, 38, 84, 24, fill='#172136', stroke=DIM, sw=1.3, rx=5, o=0)
    sc.text('lt-2', XS[2], 55, bi('Doc 2: −', '文档 2：负'), size=13, fill=GREY, weight=700, o=0)

    # Zero axis line
    sc.line('z-ax', 30, MID_Y, 370, MID_Y, stroke=GREY, sw=1.4, o=0)
    sc.text('z-lbl', 24, MID_Y + 4, '0', size=13, fill=GREY, anchor='end', o=0)

    # Three push bars starting at height 0 on the zero line (morph up/down in place!)
    for i, cx in enumerate(XS):
        sc.rect(f'bar-{i}', cx - 22, MID_Y, 44, 0, fill=BLUE, rx=4, o=0)
        sc.text(f'val-{i}', cx, MID_Y - 10, '0.00', size=13, fill=WHITE, weight=700, o=0)

    # Direction cue below chart
    sc.text('cue', 200, 224,
            bi('Up (+) = score rises · Down (−) = score drops',
               '向上（+）= 提分 · 向下（−）= 压分'),
            size=13, fill=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('The loss follows labels, not hidden relevance',
               '损失只服从标签，不会自动识别未标出的相关文档'),
            size=13, fill=YELLOW, weight=700, o=0)

    def bar_attrs(val, color):
        h = abs(val) * SCALE
        y = MID_Y - h if val >= 0 else MID_Y
        return {'o': 1, 'y': y, 'height': max(2.0, h), 'fill': color}

    def val_attrs(val, color):
        h = abs(val) * SCALE
        y = (MID_Y - h - 8) if val >= 0 else (MID_Y + h + 16)
        sign = '+' if val > 0 else ''
        return {'o': 1, 'y': y, 'text': f'{sign}{val:.2f}', 'fill': color}

    # Step 1: 3 tied docs at score 0
    sc.change(
        bi('In this made-up example, three documents start tied at score 0; the first two are relevant.',
           '在这个虚构例子里，三篇文档初始评分都为 0；实际上前两篇都相关。'),
        {
            'hdr': {'o': 1}, 'z-ax': {'o': 1}, 'z-lbl': {'o': 1}, 'cue': {'o': 1},
            'lb-0': {'o': 1, 'stroke': YELLOW}, 'lt-0': {'o': 1, 'fill': YELLOW},
            'lb-1': {'o': 1, 'stroke': YELLOW}, 'lt-1': {'o': 1, 'text': bi('Doc 1: tied', '文档 1：同分'), 'fill': YELLOW},
            'lb-2': {'o': 1}, 'lt-2': {'o': 1},
            'bar-0': {'o': 1}, 'bar-1': {'o': 1}, 'bar-2': {'o': 1},
            'val-0': {'o': 1}, 'val-1': {'o': 1}, 'val-2': {'o': 1},
        },
    )

    # Step 2: Only Doc 0 marked positive -> Doc 1 is a false negative, pushed DOWN (-0.33)!
    sc.change(
        bi(f'Label only Doc 0 as relevant (+). Its score is pushed up by {push_one[0]:.2f}; relevant Doc 1, left out, is pushed down by {-push_one[1]:.2f}.',
           f'只把文档 0 标为相关（正）：它的评分被推高 {push_one[0]:.2f}；相关却漏标的文档 1 被压低 {-push_one[1]:.2f}。'),
        {
            'lb-0': {'stroke': TEAL}, 'lt-0': {'fill': TEAL},
            'lb-1': {'stroke': YELLOW}, 'lt-1': {'text': bi('Doc 1: − ?', '文档 1：误负'), 'fill': YELLOW},
            'bar-0': bar_attrs(push_one[0], TEAL), 'val-0': val_attrs(push_one[0], TEAL),
            'bar-1': bar_attrs(push_one[1], YELLOW), 'val-1': val_attrs(push_one[1], YELLOW),
            'bar-2': bar_attrs(push_one[2], RED), 'val-2': val_attrs(push_one[2], RED),
        },
    )

    # Step 3: Mark Doc 1 positive too -> Doc 1's bar FLIPS from -0.33 (down) to +0.17 (up)!
    sc.change(
        bi(f'Now mark Doc 1 positive too: its push flips from {push_one[1]:.2f} to +{push_multi[1]:.2f}, lifting both relevant docs.',
           f'改把文档 1 也标为正：它的推动从 {push_one[1]:.2f} 翻转为 +{push_multi[1]:.2f}，两篇相关文档一起提分。'),
        {
            'lb-1': {'stroke': YELLOW}, 'lt-1': {'text': bi('Doc 1: +', '文档 1：正'), 'fill': YELLOW},
            'bar-0': bar_attrs(push_multi[0], TEAL), 'val-0': val_attrs(push_multi[0], TEAL),
            'bar-1': bar_attrs(push_multi[1], YELLOW), 'val-1': val_attrs(push_multi[1], YELLOW),
            'bar-2': bar_attrs(push_multi[2], RED), 'val-2': val_attrs(push_multi[2], RED),
        },
    )

    # Step 4: Takeaway
    sc.change(
        bi(f'In this 3-doc example, one missing label reverses a relevant doc’s update from +{push_multi[1]:.2f} to {push_one[1]:.2f}.',
           f'在这个 3 文档例子里，漏标一个正例就会把相关文档的更新从 +{push_multi[1]:.2f} 反转为 {push_one[1]:.2f}。'),
        {
            'lb-1': {'stroke': TEAL}, 'lt-1': {'fill': TEAL},
            'bar-1': {'fill': TEAL}, 'val-1': {'fill': TEAL},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'false-negative-flips-push': scene_false_negative_flips_push().write(OUT, 'false-negative-flips-push')}
print(json.dumps(dims))
