import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('autoregressive-models')
res = ns['demo']()

q = np.array(res['distribution'], dtype=float)
q_sum = float(res['total'])
causal_err = float(res['causal_error'])
leaky_scores = np.array(res['leaky']['scores'], dtype=float)
leaky_sum = float(res['leaky']['total'])
leaky_nll = float(res['leaky']['per_row_reconstruction_nll'])

q0 = float(q[0])
s0 = float(leaky_scores[0])

OUT = R / 'public' / 'anim' / 'autoregressive-models'
dims = {}


def scene_peeking_breaks_normalization():
    sc = Scene(bi('Why peeking breaks the total probability',
                  '偷看答案为何会破坏概率总和'), h=300)

    x0, y_top, y_bot = 46, 48, 196
    h_span = y_bot - y_top

    # Y-axis and baseline for the 16 four-bit strings
    sc.line('y-ax', x0 - 4, y_top, x0 - 4, y_bot, stroke=GREY, width=1.5, o=0)
    sc.line('x-ax', x0 - 4, y_bot, x0 + 16 * 12, y_bot, stroke=GREY, width=1.5, o=0)
    for idx, val in enumerate([0.0, 0.5, 1.0]):
        yy = y_bot - val * h_span
        sc.text(f'yt-{idx}', x0 - 9, yy + 4, fmt(val), size=13, fill=GREY, anchor='end', o=0)
    sc.text('yl', x0 - 4, y_top - 12, bi('prob / score', '概率 / 分数'),
            size=13, fill=GREY, anchor='start', o=0)

    sc.text('xl-0', x0 + 5, y_bot + 18, '0·0·0·0', size=13, fill=GREY, o=0)
    sc.text('xl-7', x0 + 7 * 12 + 5, y_bot + 18, '0·1·1·1', size=13, fill=GREY, o=0)
    sc.text('xl-15', x0 + 15 * 12 + 5, y_bot + 18, '1·1·1·1', size=13, fill=GREY, o=0)
    sc.text('xl-cap', x0 + 8 * 12, y_bot + 36, bi('16 four-bit strings', '16 种四比特字符串'),
            size=13, fill=GREY, o=0)

    # 16 masked bars (left of each slot) and 16 peeking bars (right of each slot, starting at height 0)
    for i in range(16):
        bx = x0 + i * 12
        hm = max(1.5, float(q[i]) * h_span)
        sc.rect(f'bm-{i}', bx, y_bot - hm, 4.8, hm, fill=TEAL, rx=1, o=0)
        sc.rect(f'bp-{i}', bx + 5.2, y_bot, 4.8, 0.0, fill=RED, rx=1, o=0)

    # Right summary card
    sc.rect('card', 250, 38, 136, 166, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 60, bi('16-string total', '16 串总和'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 88, bi(f'masked: {q_sum:.2f} ✓', f'掩码: {q_sum:.2f} ✓'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 318, 116, bi(f'leak err: {causal_err:.0f}', f'泄漏误差: {causal_err:.0f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 318, 144, bi(f'peek loss: {leaky_nll:.2f}', f'偷看损失: {leaky_nll:.2f}'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 318, 172, bi(f'peek sum: {leaky_sum:.2f} ✗', f'偷看总和: {leaky_sum:.2f} ✗'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('No peeking: all 16 string chances add up to 1',
               '不偷看答案，16 种字符串的概率之和才为 1'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Masked network distribution across 16 strings
    s1 = {
        'y-ax': {'o': 1}, 'x-ax': {'o': 1},
        'yt-0': {'o': 1}, 'yt-1': {'o': 1}, 'yt-2': {'o': 1}, 'yl': {'o': 1},
        'xl-0': {'o': 1}, 'xl-7': {'o': 1}, 'xl-15': {'o': 1}, 'xl-cap': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
    }
    for i in range(16):
        s1[f'bm-{i}'] = {'o': 1, 'fill': YELLOW if i in (0, 15) else TEAL}
    sc.change(bi(f'In this 4-bit example, a masked network gives high chance to all-zeros and all-ones ({q0:.2f} each) and small chances to mixed strings.',
                 f'在这个 4 比特例子里，掩码网络给全 0 串和全 1 串高概率（各 {q0:.2f}），混合串概率很小。'), s1)

    # Step 2: Total mass sums to 1.00
    s2 = {f'bm-{i}': {'fill': YELLOW} for i in range(16)}
    s2['r1'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Because each bit is predicted only from earlier bits, the probabilities across all 16 strings add up to {q_sum:.2f}.',
                 f'因为每一位只靠更早的比特来预测，全部 16 种字符串的概率加起来恰好是 {q_sum:.2f}。'), s2)

    # Step 3: Causal check (flipping later bits leaves prefix unchanged)
    s3 = {f'bm-{i}': {'fill': YELLOW if i in (12, 15) else TEAL} for i in range(16)}
    s3.update({'r1': {'fill': TEAL}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Flipping later bits cannot change earlier bit predictions (leak error {causal_err:.0f}): future answers have no path back.',
                 f'翻转后面的比特不会改变前面比特的预测（泄漏误差为 {causal_err:.0f}），未来答案没有回传路径。'), s3)

    # Step 4: Peeking network shoots all 16 bars up to 0.93, sum = 14.88
    s4 = {'bm-12': {'fill': TEAL}, 'bm-15': {'fill': TEAL}, 'r2': {'fill': BLUE},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(16):
        hp = float(leaky_scores[i]) * h_span
        s4[f'bp-{i}'] = {'o': 1, 'y': y_bot - hp, 'height': hp, 'fill': YELLOW}
    sc.change(bi(f'A copying network that peeks at each bit gets tiny loss ({leaky_nll:.2f}), yet scores every string {s0:.2f} for an invalid sum of {leaky_sum:.2f}.',
                 f'偷看当前比特的复制网络损失虽小（{leaky_nll:.2f}），却给每串都打 {s0:.2f}，总和高达非法的 {leaky_sum:.2f}。'), s4)

    # Step 5: Takeaway
    s5 = {'r3': {'fill': GREY}, 'r4': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(16):
        s5[f'bp-{i}'] = {'fill': RED}
    sc.change(bi('In this small example, tiny reconstruction loss is not enough: hiding each bit and the bits after it is what makes a valid distribution.',
                 '在这个小例子里，光看重建损失小还不够；挡住当前及后面的比特，才能构成合法的概率分布。'), s5)

    return sc


dims['peeking-breaks-normalization'] = scene_peeking_breaks_normalization().write(OUT, 'peeking-breaks-normalization')
print(json.dumps(dims))
