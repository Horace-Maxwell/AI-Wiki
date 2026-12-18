import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('few-shot-prompting')
res = ns['demo']()
acc_fn = ns['accuracy']

examples = [(-1, 0), (-0.7, 0), (0.7, 1), (1, 1)]
rev_examples = list(reversed(examples))
queries = np.array([-1.0, -0.5, 0.5, 1.0])
truth = (queries > 0).astype(int)
gamma = 0.5

a_pos_last = acc_fn(examples, queries, truth, gamma)
a_neg_last = acc_fn(rev_examples, queries, truth, gamma)

raw_pos_last = float(a_pos_last['raw'])                  # 0.50
raw_neg_last = float(a_neg_last['raw'])                  # 1.00
cor_bal = float(res['comparison']['balanced']['ratio'])  # 1.00
cor_pos = float(res['comparison']['positive_only']['ratio'])  # 0.50
cor_flp = float(res['comparison']['flipped']['ratio'])   # 0.00
rec_weights = [gamma ** (3 - i) for i in range(4)]       # [0.125, 0.25, 0.5, 1.0]

OUT = R / 'public' / 'anim' / 'few-shot-prompting'
dims = {}


def scene_order_recency_and_calibration():
    sc = Scene(bi('Example order and recency tilt predictions',
                  '示例顺序与近因权重如何改变预测'), h=306)

    cx = [54, 128, 202, 276]

    # Top row: 4 prompt slots with recency weights [0.125, 0.25, 0.50, 1.00]
    sc.text('hdr', 20, 36, bi('Prompt slots (γ = 0.5 recency weight):', '提示槽位（γ = 0.5 近因权重）：'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)

    init_lbls = ['−1 (−)', '−0.7 (−)', '+0.7 (+)', '+1 (+)']
    rev_lbls = ['+1 (+)', '+0.7 (+)', '−0.7 (−)', '−1 (−)']

    for i in range(4):
        col = BLUE if i < 2 else TEAL
        sc.rect(f'sl-{i}', cx[i] - 33, 46, 66, 44, fill='#172136', stroke=col, sw=1.5, rx=6, o=0)
        sc.text(f'st-{i}', cx[i], 65, init_lbls[i], size=13, fill=WHITE, weight=700, o=0)
        sc.text(f'sw-{i}', cx[i], 83, f'×{rec_weights[i]:.3g}', size=13, fill=GREY, weight=700, o=0)

    # Accuracy comparison bars (x = 152..306, scale 0..1 -> 154 px)
    bx0, bmax = 152, 154.0
    rows = [
        ('r0', 112, bi('raw (+ last)', '原始(正类靠后)'), raw_pos_last, RED),
        ('r1', 142, bi('raw (− last)', '原始(负类靠后)'), raw_neg_last, BLUE),
        ('r2', 172, bi('ratio calibrated', '基线比值修正'), cor_bal, TEAL),
        ('r3', 202, bi('+ only / flipped', '仅正类 / 翻标签'), cor_pos, PURPLE),
    ]
    for rid, yy, lbl, val, col in rows:
        sc.text(f'rl-{rid}', 144, yy + 13, lbl, size=13, fill=GREY, anchor='end', weight=700, o=0)
        sc.rect(f'bg-{rid}', bx0, yy, bmax, 16, fill='#172136', stroke=DIM, sw=1.1, rx=3, o=0)
        sc.rect(f'fg-{rid}', bx0, yy, max(2.5, round(val * bmax, 2)), 16, fill=col, rx=3, o=0)
        vtxt = f'{cor_pos:.2f} / {cor_flp:.2f}' if rid == 'r3' else f'{val:.2f}'
        sc.text(f'vl-{rid}', bx0 + bmax + 8, yy + 13, vtxt,
                size=13, fill=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 18 + 5,
            bi('Order shifts recency; calibration needs valid labels',
               '次序会改变近因偏向，但修正无法替代均衡正确的标签'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Positives last get weights 0.5 and 1.0 -> raw accuracy drops to 0.50
    s1 = {'hdr': {'o': 1}, 'rl-r0': {'o': 1}, 'bg-r0': {'o': 1},
          'fg-r0': {'o': 1, 'fill': YELLOW}, 'vl-r0': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s1[f'sl-{i}'] = {'o': 1, 'stroke': YELLOW if i >= 2 else BLUE}
        s1[f'st-{i}'] = {'o': 1}
        s1[f'sw-{i}'] = {'o': 1, 'fill': YELLOW if i >= 2 else GREY}
    sc.change(bi(f'In this authored classifier, later slots count more. Placing positives last gives them the top weights and drops raw accuracy to {raw_pos_last:.2f}.',
                 f'在这个人为设定的分类器里，越靠后的槽位权重越大；正类放最后会获得高权重，使原始准确率跌至 {raw_pos_last:.2f}。'), s1)

    # Step 2: Reverse the exact same 4 examples so negatives sit at the end -> raw accuracy 1.00
    s2 = {'fg-r0': {'fill': RED}, 'vl-r0': {'fill': RED},
          'rl-r1': {'o': 1}, 'bg-r1': {'o': 1},
          'fg-r1': {'o': 1, 'fill': YELLOW}, 'vl-r1': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'st-{i}'] = {'text': rev_lbls[i], 'fill': YELLOW}
        s2[f'sl-{i}'] = {'stroke': YELLOW}
        s2[f'sw-{i}'] = {'fill': GREY}
    sc.change(bi(f'Reversing the exact same four examples puts negatives in the recent slots and lifts raw accuracy to {raw_neg_last:.2f}.',
                 f'把完全相同的四个示例倒序排列，让负类占据靠后位置，原始准确率就升到 {raw_neg_last:.2f}。'), s2)

    # Step 3: Content-free baseline ratio correction restores 1.00 across all 24 orders at gamma=0.5
    s3 = {'fg-r1': {'fill': BLUE}, 'vl-r1': {'fill': BLUE},
          'rl-r2': {'o': 1}, 'bg-r2': {'o': 1},
          'fg-r2': {'o': 1, 'fill': YELLOW}, 'vl-r2': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s3[f'st-{i}'] = {'fill': WHITE}
        s3[f'sl-{i}'] = {'stroke': TEAL if i < 2 else BLUE}
    sc.change(bi(f'Dividing by the answer with no query shown cancels the tilt here: all 24 orders score {cor_bal:.2f} at this recency strength.',
                 f'除以不给查询时的基线答案，可抵消这里的偏向：在这一近因强度下，全部 24 种顺序都达到 {cor_bal:.2f}。'), s3)

    # Step 4: Positive-only (0.50) and flipped labels (0.00) fail even after ratio correction
    sc.change(bi(f'Calibration has limits: positive-only examples still score {cor_pos:.2f}, and flipping all labels scores {cor_flp:.2f}.',
                 f'基线修正也有边界：只给正类示例仍只得 {cor_pos:.2f}，翻转全部标签则跌至 {cor_flp:.2f}。'), {
        'fg-r2': {'fill': TEAL}, 'vl-r2': {'fill': TEAL},
        'rl-r3': {'o': 1}, 'bg-r3': {'o': 1},
        'fg-r3': {'o': 1, 'fill': YELLOW}, 'vl-r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, prompt order changes recency bias, while class coverage and accurate labels remain essential.',
                 '在这个小例子里，示例次序会改变近因偏差，但覆盖各类别与保持正确标签依然不可或缺。'), {
        'fg-r3': {'fill': PURPLE}, 'vl-r3': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['order-recency-and-calibration'] = scene_order_recency_and_calibration().write(
    OUT, 'order-recency-and-calibration')
print(json.dumps(dims))
