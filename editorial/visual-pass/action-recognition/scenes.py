import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('action-recognition')
demo_out = ns['demo']()

tiou_wide = float(demo_out['long_interval_tiou'])
thresh = 0.5
ap_val = float(demo_out['duplicate_temporal_detection']['ap'])
ap_f = F(ap_val).limit_denominator(12)

OUT = R / 'public' / 'anim' / 'action-recognition'
dims = {}


def scene_temporal_bounds_and_duplicates():
    sc = Scene(bi('Why wide or duplicate time boxes lose credit',
                  '为什么过宽或重复的时间框会丢分'), h=262)

    tx0, tw = 56, 310

    def X(t):
        return tx0 + t / 10.0 * tw

    # Timeline header and 0..10s axis
    sc.text('t-hdr', 211, 18, bi('time (seconds)', '时间（秒）'),
            size=13, color=GREY, weight=700, o=0)
    sc.line('t-axis', tx0, 48, tx0 + tw, 48, stroke=GREY, width=1.5, o=0)
    for k, t in enumerate([0, 2, 4, 6, 8, 10]):
        sc.text(f'tk{k}', X(t), 37, str(t), size=13, color=GREY, o=0)

    # Ground-truth track
    sc.text('l-gt', 46, 78, bi('true', '真值'), size=13, color=TEAL, anchor='end', weight=700, o=0)
    sc.rect('gt-a', X(2), 62, X(4) - X(2), 22, fill=TEAL, rx=4, o=0)
    sc.rect('gt-b', X(4), 62, X(6) - X(4), 22, fill=TEAL, rx=4, o=0)

    # Prediction tracks
    sc.text('l-pr', 46, 114, bi('guess', '预测'), size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('p1', X(0), 98, X(10) - X(0), 22, fill=RED, rx=4, o=0)
    sc.text('s1', 132, 114,
            bi('#1 (0.9): match ✓', '#1 (0.9)：命中 ✓'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    sc.rect('p2', X(0), 128, X(2) - X(0), 22, fill=RED, rx=4, o=0)
    sc.text('s2', 132, 144,
            bi('#2 (0.8): duplicate ✗', '#2 (0.8)：重复 ✗'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    sc.rect('p3', X(4), 158, X(6) - X(4), 22, fill=TEAL, rx=4, o=0)
    sc.text('s3', 254, 174,
            bi('#3 (0.7): match ✓', '#3 (0.7)：命中 ✓'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    sc.text('res-lbl', 200, 203,
            bi(f'overlap = {tiou_wide} < {thresh} ✗', f'交并比 = {tiou_wide} < {thresh} ✗'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 218, 364, 34, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('bt', 200, 240,
            bi('Detection demands tight bounds and unique matches',
               '时间检测既要求区间贴合，也会惩罚重复命中同一事件'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Wide [0, 10] guess around [2, 4] true action -> tIoU = 0.2 < 0.5
    s1 = {'t-hdr': {'o': 1}, 't-axis': {'o': 1}, 'l-gt': {'o': 1}, 'l-pr': {'o': 1},
          'gt-a': {'o': 1}, 'p1': {'o': 1, 'fill': YELLOW}, 'res-lbl': {'o': 1, 'fill': YELLOW}}
    for k in range(6):
        s1[f'tk{k}'] = {'o': 1}
    sc.change(bi(f'In this synthetic clip, a 2-second action sits inside a 10-second guess: overlap is only {tiou_wide}, failing the {thresh} cutoff.',
                 f'在这个合成片段里，用 10 秒猜测包住 2 秒真动作，交并比只有 {tiou_wide}，未过 {thresh} 门槛。'), s1)

    # Step 2: Two true events [0, 2] and [4, 6]; prediction #1 (0.9) matches [0, 2]
    sc.change(bi('Now test 2 true actions: top prediction (score 0.9) tightly matches the first action, starting precision at 1.',
                 '再看含 2 个真动作的视频：最高分预测（0.9）精准命中第一处动作，此时精确率为 1。'), {
        'gt-a': {'x': X(0), 'width': X(2) - X(0)},
        'gt-b': {'o': 1},
        'p1': {'x': X(0), 'width': X(2) - X(0), 'fill': YELLOW},
        's1': {'o': 1, 'fill': YELLOW},
        'res-lbl': {'text': bi('precision = 1, recall = 1/2', '精确率 = 1，召回率 = 1/2'), 'fill': TEAL},
    })

    # Step 3: Prediction #2 (0.8) duplicates [0, 2] -> false alarm, precision drops to 1/2
    sc.change(bi('Next (score 0.8) hits that same first action again: claiming it twice is a false alarm, cutting precision to 1/2.',
                 '第二条预测（0.8）又落回第一处动作：已被认领的事件算重复误报，精确率跌至 1/2。'), {
        'p1': {'fill': TEAL}, 's1': {'fill': TEAL},
        'p2': {'o': 1, 'fill': YELLOW},
        's2': {'o': 1, 'fill': YELLOW},
        'res-lbl': {'text': bi('precision drops to 1/2', '精确率跌至 1/2'), 'fill': YELLOW},
    })

    # Step 4: Prediction #3 (0.7) matches [4, 6] -> AP = 5/6
    sc.change(bi(f'The third prediction (score 0.7) finds the second action at precision 2/3, leaving average precision at {ap_f} instead of 1.',
                 f'第三条预测（0.7）找到第二处动作（精确率 2/3），平均精度最终停在 {ap_f} 而非 1。'), {
        'p2': {'fill': RED}, 's2': {'fill': RED},
        'p3': {'o': 1, 'fill': YELLOW},
        's3': {'o': 1, 'fill': YELLOW},
        'res-lbl': {
            'text': bi(f'both found, yet duplicate drops score to {ap_f}',
                       f'虽找齐两处，重复框仍把平均精度拉低到 {ap_f}'),
            'fill': YELLOW,
        },
    })

    # Step 5: Takeaway
    sc.change(bi(f'In this small synthetic check, naming an action is not enough: wide guesses miss {thresh} overlap, and duplicates lower the {ap_f} score.',
                 f'在这个合成小评测里，光猜对类别还不够：过宽区间过不了 {thresh} 门槛，重复框也会拉低 {ap_f} 得分。'), {
        'p3': {'fill': TEAL}, 's3': {'fill': TEAL},
        'res-lbl': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('temporal-bounds-and-duplicates', scene_temporal_bounds_and_duplicates)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
