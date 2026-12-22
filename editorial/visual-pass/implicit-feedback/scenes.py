import json, sys

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

# Exact 1D hand calculation from implicit-feedback.mdx: x = c / (c + 1 + 1)
c_cold, x_cold = 0, 0.0
c_low, x_low = 2, 2.0 / 4.0       # 0.50 (1/2)
c_high, x_high = 10, 10.0 / 12.0  # 0.83 (5/6)

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'implicit-feedback'
dims = {}


def scene_confidence_pull():
    sc = Scene(bi('More plays pull the score harder toward 1',
                  '播放越多，分数被越用力拉向 1'), h=290)

    # Top banner
    sc.rect('hdr', 18, 10, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 29, bi('new user, no plays: score stays at 0.00',
                                '新用户没有播放：分数停在 0.00'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Number line axes for user score x in [0, 1]
    ax = Axes(sc, 'ax', x=36, y=60, w=328, h=86,
              xlim=(0.0, 1.0), ylim=(0.0, 1.0),
              xticks=[0.0, 0.25, 0.5, 0.75, 1.0], yticks=[],
              xlabel=bi('user’s taste score x', '用户口味分数 x'), shown=False)

    # Target markers at 0 (unobserved + ridge) and 1 (binary preference p = 1)
    sc.line('l0', ax.X(0.0), ax.Y(0.0), ax.X(0.0), ax.Y(0.85), stroke=GREY, width=1.8, dash='3 3', o=0)
    sc.line('l1', ax.X(1.0), ax.Y(0.0), ax.X(1.0), ax.Y(0.85), stroke=TEAL, width=2.0, dash='3 3', o=0)
    sc.text('t0', ax.X(0.02), ax.Y(0.82), bi('unplayed + penalty', '未播放+惩罚'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('t1', ax.X(0.98), ax.Y(0.82), bi('target p = 1', '目标 p = 1'), size=13, fill=TEAL, anchor='end', weight=700, o=0)

    # Moving score bar & marker on the line
    y_bar = ax.Y(0.38)
    sc.line('pull', ax.X(0.0), y_bar, ax.X(0.0), y_bar, stroke=YELLOW, width=5.0, o=0)
    sc.circle('xpt', ax.X(0.0), y_bar, 6.5, fill=YELLOW, o=0)
    sc.text('xlbl', ax.X(0.0) + 12, y_bar - 10, '0.00', size=13, fill=YELLOW, anchor='start', weight=700, o=0)

    # Bottom status card (y=192..242)
    sc.rect('card', 18, 192, 364, 42, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)
    sc.text('c-l', 110, 218, bi('target p = 0', '偏好目标 p = 0'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('c-r', 290, 218, bi('no plays yet', '还没有播放'), size=13, fill=YELLOW, weight=700, o=0)

    # Bottom takeaway bar (y=246..278)
    sc.rect('tbar', 18, 246, 364, 30, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 266, bi('Plays raise the weight c, never the goal of 1',
                                 '播放次数抬高权重 c，目标始终是 1'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Cold user (no observations -> x = 0.00)
    s1 = ax.show(1)
    s1.update({'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1},
               'l0': {'o': 1}, 'l1': {'o': 1}, 't0': {'o': 1}, 't1': {'o': 1},
               'pull': {'o': 1}, 'xpt': {'o': 1}, 'xlbl': {'o': 1},
               'card': {'o': 1, 'stroke': YELLOW}, 'c-l': {'o': 1}, 'c-r': {'o': 1}})
    sc.change(bi('A toy case: two songs and one number x for a user’s taste. With no plays, nothing pulls x up, so it stays at 0.00.',
                 '一个小例子：两首歌，用一个数 x 表示用户的口味。没有任何播放，就没有力量把 x 往上拉，它停在 0.00。'), s1)

    # Step 2: Confidence c = 2 -> x = 2 / (2 + 2) = 0.50
    sc.change(bi(f'The user plays song 1: its goal is 1, with weight {c_low}. The unplayed song and a penalty on big x pull back, so x is {x_low:.2f}.',
                 f'用户播放了第 1 首：目标是 1，权重为 {c_low}。没播放的那首和对大数值的惩罚往回拉，x 停在 {x_low:.2f}。'), {
        'htxt': {'text': bi(f'c = {c_low}: x = {c_low} / ({c_low} + 2) = {x_low:.2f}', f'c = {c_low}：x = {c_low} / ({c_low} + 2) = {x_low:.2f}'), 'fill': YELLOW},
        'pull': {'x2': ax.X(x_low), 'stroke': YELLOW},
        'xpt': {'cx': ax.X(x_low), 'fill': YELLOW},
        'xlbl': {'x': ax.X(x_low), 'y': y_bar - 12, 'anchor': 'middle', 'text': f'{x_low:.2f}', 'fill': YELLOW},
        'c-l': {'text': bi('target p = 1 (fixed)', '目标 p = 1（不变）'), 'fill': TEAL},
        'c-r': {'text': bi(f'weight c = {c_low}', f'权重 c = {c_low}'), 'fill': YELLOW},
    })

    # Step 3: Confidence c = 10 -> target stays 1, x climbs to 10 / 12 = 0.83
    sc.change(bi(f'More plays raise the weight to {c_high}. The goal is still 1, but x is pulled closer to it: {x_high:.2f}.',
                 f'播放更多，权重升到 {c_high}。目标仍是 1，但 x 被拉得更近：{x_high:.2f}。'), {
        'htxt': {'text': bi(f'c = {c_high}: x = {c_high} / ({c_high} + 2) = {x_high:.2f}', f'c = {c_high}：x = {c_high} / ({c_high} + 2) = {x_high:.2f}'), 'fill': YELLOW},
        'pull': {'x2': ax.X(x_high), 'stroke': YELLOW},
        'xpt': {'cx': ax.X(x_high), 'fill': YELLOW},
        'xlbl': {'x': ax.X(x_high), 'text': f'{x_high:.2f}', 'fill': YELLOW},
        'c-r': {'text': bi(f'weight c = {c_high}', f'权重 c = {c_high}'), 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('So more plays never raise the goal above 1. Here they make missing it cost more, while the unplayed song and penalty still pull back.',
                 '所以播放再多，目标也不会超过 1。它只让“没达到目标”的代价更大，而没播放的歌和惩罚仍在往回拉。'), {
        'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE},
        'pull': {'stroke': TEAL}, 'xpt': {'fill': TEAL}, 'xlbl': {'fill': TEAL},
        'card': {'stroke': TEAL}, 'c-r': {'fill': WHITE},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['confidence-pull'] = scene_confidence_pull().write(OUT, 'confidence-pull')
print(json.dumps(dims))
