import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bm25')
rank = ns['rank']
stats = ns['stats']

s_info = stats()
avg_len = s_info['average']  # 4.25
q = 'bicycle brake cable'

r_b0 = {row['doc']: row for row in rank(q, b=0.0)}
r_b75 = {row['doc']: row for row in rank(q, b=0.75)}

d0_b0, d5_b0 = r_b0[0], r_b0[5]
d0_b75, d5_b75 = r_b75[0], r_b75[5]

s0_0 = round(d0_b0['score'], 2)
s5_0 = round(d5_b0['score'], 2)
s0_75 = round(d0_b75['score'], 2)
s5_75 = round(d5_b75['score'], 2)

c0_0 = round(d0_b0['terms']['cable'], 2)
c5_0 = round(d5_b0['terms']['cable'], 2)
c5_75 = round(d5_b75['terms']['cable'], 2)

OUT = R / 'public' / 'anim' / 'bm25'
dims = {}


def scene_repetition_and_length():
    sc = Scene(bi('Why repeating a word barely lifts the score',
                  '多重复两次词，总分为何只涨一点'), h=276)

    # Horizontal stacked bars for Doc 0 and Doc 5
    x0 = 98
    scale = 105.0  # 2.2 score -> 231 px (ends at 329, leaving room for total label)

    def segs(row):
        w_bi = row['terms']['bicycle'] * scale
        w_br = row['terms']['brake'] * scale
        w_ca = row['terms']['cable'] * scale
        return w_bi, w_br, w_ca

    # Legend at top
    sc.rect('lg-bi', 48, 16, 12, 12, fill=BLUE, rx=2, o=0)
    sc.text('lt-bi', 66, 26, bi('bicycle', '词 bicycle'), size=13, fill=GREY, anchor='start', o=0)
    sc.rect('lg-br', 158, 16, 12, 12, fill=PURPLE, rx=2, o=0)
    sc.text('lt-br', 176, 26, bi('brake', '词 brake'), size=13, fill=GREY, anchor='start', o=0)
    sc.rect('lg-ca', 260, 16, 12, 12, fill=TEAL, rx=2, o=0)
    sc.text('lt-ca', 278, 26, bi('cable', '词 cable'), size=13, fill=GREY, anchor='start', o=0)

    # Mode badge
    sc.rect('mode-bg', 18, 46, 364, 30, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('mode-txt', 200, 66, bi('length penalty off (b = 0)', '关闭长度惩罚（b = 0）'),
            size=13, fill=WHITE, weight=700, o=0)

    # Doc 0 row (y=102)
    y0 = 102
    bh = 34
    sc.text('lbl-0', 88, y0 + 14, bi('Doc 0', '文档 0'), size=13, fill=WHITE, anchor='end', weight=700, o=0)
    sc.text('sub-0', 88, y0 + 30, bi('1× cable', '1 次 cable'), size=13, fill=GREY, anchor='end', o=0)

    w0_bi, w0_br, w0_ca = segs(d0_b0)
    sc.rect('b0-bi', x0, y0, w0_bi, bh, fill=BLUE, rx=2, o=0)
    sc.rect('b0-br', x0 + w0_bi, y0, w0_br, bh, fill=PURPLE, rx=2, o=0)
    sc.rect('b0-ca', x0 + w0_bi + w0_br, y0, w0_ca, bh, fill=TEAL, rx=2, o=0)
    sc.text('val-0', x0 + w0_bi + w0_br + w0_ca + 8, y0 + 22, f'{s0_0:.2f}',
            size=13, fill=WHITE, anchor='start', weight=700, o=0)

    # Doc 5 row (y=164) — starts identical to Doc 0 so we watch it grow when cable repeats!
    y5 = 164
    sc.text('lbl-5', 88, y5 + 14, bi('Doc 5', '文档 5'), size=13, fill=WHITE, anchor='end', weight=700, o=0)
    sc.text('sub-5', 88, y5 + 30, bi('3× cable', '3 次 cable'), size=13, fill=GREY, anchor='end', o=0)

    sc.rect('b5-bi', x0, y5, w0_bi, bh, fill=BLUE, rx=2, o=0)
    sc.rect('b5-br', x0 + w0_bi, y5, w0_br, bh, fill=PURPLE, rx=2, o=0)
    sc.rect('b5-ca', x0 + w0_bi + w0_br, y5, w0_ca, bh, fill=TEAL, rx=2, o=0)
    sc.text('val-5', x0 + w0_bi + w0_br + w0_ca + 8, y5 + 22, f'{s0_0:.2f}',
            size=13, fill=WHITE, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 224, 364, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('bt', 200, 246, bi(f'3× cable lifts score only {s0_75:.2f} → {s5_75:.2f}',
                               f'3 次 cable 仅把总分从 {s0_75:.2f} 推到 {s5_75:.2f}'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Doc 0 baseline with b=0
    sc.change(bi(f'In this made-up example, ignoring length, Doc 0 has bicycle, brake and cable once each: score {s0_0:.2f}.',
                 f'虚构例子：先不管长度，文档 0 里 bicycle、brake、cable 各出现一次，得 {s0_0:.2f} 分。'), {
        'lg-bi': {'o': 1}, 'lt-bi': {'o': 1},
        'lg-br': {'o': 1}, 'lt-br': {'o': 1},
        'lg-ca': {'o': 1}, 'lt-ca': {'o': 1},
        'mode-bg': {'o': 1}, 'mode-txt': {'o': 1},
        'lbl-0': {'o': 1}, 'sub-0': {'o': 1},
        'b0-bi': {'o': 1}, 'b0-br': {'o': 1}, 'b0-ca': {'o': 1, 'fill': YELLOW},
        'val-0': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Doc 5 adds two more "cable" (3x total), still b=0 -> cable grows, not 3x
    w5_bi0, w5_br0, w5_ca0 = segs(d5_b0)
    sc.change(bi(f'Doc 5 has "cable" 3 times, yet the score for that word rises only from {c0_0:.2f} to {c5_0:.2f}, far below triple.',
                 f'文档 5 里 cable 出现 3 次，这个词的得分只从 {c0_0:.2f} 涨到 {c5_0:.2f}，远不到三倍。'), {
        'b0-ca': {'fill': TEAL}, 'val-0': {'fill': WHITE},
        'lbl-5': {'o': 1}, 'sub-5': {'o': 1, 'fill': YELLOW},
        'b5-bi': {'o': 1, 'width': w5_bi0},
        'b5-br': {'o': 1, 'x': x0 + w5_bi0, 'width': w5_br0},
        'b5-ca': {'o': 1, 'x': x0 + w5_bi0 + w5_br0, 'width': w5_ca0, 'fill': YELLOW},
        'val-5': {'o': 1, 'x': x0 + w5_bi0 + w5_br0 + w5_ca0 + 8, 'text': f'{s5_0:.2f}', 'fill': YELLOW},
    })

    # Step 3: Turn on length penalty b=0.75 -> Doc 5 (6 words > avg 4.25) shrinks across all three words
    w5_bi75, w5_br75, w5_ca75 = segs(d5_b75)
    sc.change(bi(f'Now length counts too. Doc 5 is longer, so all three word scores shrink and its total drops to {s5_75:.2f}.',
                 f'现在把长度也算进来：文档 5 更长，三个词的得分都缩水，总分降到 {s5_75:.2f}。'), {
        'sub-5': {'fill': GREY},
        'mode-bg': {'stroke': YELLOW},
        'mode-txt': {'text': bi('length penalty on (b = 0.75)', '开启长度惩罚（b = 0.75）'), 'fill': YELLOW},
        'b5-bi': {'width': w5_bi75},
        'b5-br': {'x': x0 + w5_bi75, 'width': w5_br75},
        'b5-ca': {'x': x0 + w5_bi75 + w5_br75, 'width': w5_ca75, 'fill': YELLOW},
        'val-5': {'x': x0 + w5_bi75 + w5_br75 + w5_ca75 + 8, 'text': f'{s5_75:.2f}', 'fill': YELLOW},
    })

    # Step 4: Doc 0 (4 words < avg 4.25) nudges slightly up to 1.72
    w0_bi75, w0_br75, w0_ca75 = segs(d0_b75)
    sc.change(bi(f'Shorter Doc 0 sits below the {avg_len:.2f}-word average, so its score nudges up slightly to {s0_75:.2f}.',
                 f'较短的文档 0 低于平均长度 {avg_len:.2f}，因此总分略微升到 {s0_75:.2f}。'), {
        'mode-bg': {'stroke': DIM}, 'mode-txt': {'fill': WHITE},
        'b5-ca': {'fill': TEAL}, 'val-5': {'fill': WHITE},
        'b0-bi': {'width': w0_bi75},
        'b0-br': {'x': x0 + w0_bi75, 'width': w0_br75},
        'b0-ca': {'x': x0 + w0_bi75 + w0_br75, 'width': w0_ca75, 'fill': YELLOW},
        'val-0': {'x': x0 + w0_bi75 + w0_br75 + w0_ca75 + 8, 'text': f'{s0_75:.2f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'In this example, each repeat adds less and the longer document is marked down, so Doc 5 wins only narrowly.',
                 f'在这个小例子里，越重复加分越少，长文档还要打折，所以文档 5 只领先一点。'), {
        'b0-ca': {'fill': TEAL}, 'val-0': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['repetition-and-length'] = scene_repetition_and_length().write(OUT, 'repetition-and-length')
print(json.dumps(dims))
