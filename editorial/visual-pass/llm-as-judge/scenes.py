import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('llm-as-judge')
n_pairs = int(ns['N'])
half = ns['half']
verdict = ns['verdict']
a_first = ns['a_first']
a_second = ns['a_second']
d01 = ns['d01']
d10 = ns['d10']
h1 = ns['h1']
agreement = ns['agreement']

w_hum = float(np.mean(h1))
w_first = float(half(a_first))
w_second = float(half(a_second))
v_avg = verdict((d01 - d10) / 2)
w_avg = float(half(v_avg))
agr_avg, _ = agreement(v_avg)
swing = w_first - w_second

assert round(w_first, 3) == 0.647 and round(w_second, 3) == 0.361 and round(w_hum, 3) == 0.509

OUT = R / 'public' / 'anim' / 'llm-as-judge'
dims = {}


def scene_position_bias_and_swapping():
    sc = Scene(bi('Canceling position bias in a model judge',
                  '消除模型评委的位置偏见'), h=288)

    bx, bw = 120, 206

    def W_bar(v):
        return max(2.0, bw * v)

    x_hum = bx + W_bar(w_hum)

    # Human benchmark vertical reference line (broken around bottom text)
    sc.text('hum-hdr', x_hum, 26,
            bi(f'Human vote: {w_hum:.3f}', f'人类投票：{w_hum:.3f}'),
            size=13, color=WHITE, weight=700, o=0)
    sc.line('hum-ln', x_hum, 34, x_hum, 198, color=GREY, sw=1.6, dash='4 3', o=0)

    rows_cfg = [
        ('1st', bi('Shown 1st', '排在第一'), w_first, 58, RED, f'{w_first:.3f} ✗'),
        ('2nd', bi('Shown 2nd', '排在第二'), w_second, 110, RED, f'{w_second:.3f} ✗'),
        ('avg', bi('Swapped avg', '互换取平均'), w_avg, 162, TEAL, f'{w_avg:.3f} ✓'),
    ]
    for key, r_lbl, val, ry, col, v_txt in rows_cfg:
        sc.text(f'rl-{key}', bx - 10, ry + 15, r_lbl, size=13, color=WHITE, anchor='end', weight=600, o=0)
        sc.rect(f'bg-{key}', bx, ry, bw, 22, fill='#1b273d', rx=4, o=0)
        sc.rect(f'fg-{key}', bx, ry, 2, 22, fill=col, rx=4, o=0)
        sc.text(f'rv-{key}', bx + bw + 8, ry + 16, v_txt,
                size=13, color=col, anchor='start', weight=700, o=0)

    sc.text('sub-note', 200, 222,
            bi(f'Slot order alone swings win rate by {swing:.3f}', f'仅先后顺序就能让胜率相差 {swing:.3f}'),
            size=13, color=GREY, weight=600, o=0)

    # Takeaway bar
    sc.rect('bar', 18, 242, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 242 + 17 + 5,
            bi('Always swap answer order—and check length bias',
               '成对评判务必交换顺序，并继续排查冗长偏好'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Human benchmark at 0.509
    sc.change(bi(f'Across {n_pairs} paired answers, simulated human raters prefer Answer A {w_hum:.3f} of the time—nearly an even split.',
                 f'在 {n_pairs} 组回答对比中，人类评分者选回答 A 的比例为 {w_hum:.3f}，几乎难分伯仲。'), {
        'hum-hdr': {'o': 1, 'fill': YELLOW},
        'hum-ln': {'o': 1, 'stroke': YELLOW},
    })

    # Step 2: Answer A shown first -> judge inflates win rate to 0.647
    sc.change(bi(f'A model judge that favors the first slot boosts Answer A to a {w_first:.3f} win rate whenever A appears first.',
                 f'偏爱第一位置的模型评委，会在回答 A 排在前面时把它的胜率抬高到 {w_first:.3f}。'), {
        'hum-hdr': {'fill': WHITE}, 'hum-ln': {'stroke': GREY},
        'rl-1st': {'o': 1}, 'bg-1st': {'o': 1},
        'fg-1st': {'o': 1, 'width': W_bar(w_first), 'fill': YELLOW},
        'rv-1st': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Exact same pairs with Answer A shown second -> plunges to 0.361
    sc.change(bi(f'Flip the order so Answer A sits second, and the same judge drops it to {w_second:.3f}—a {swing:.3f} swing from slot order alone.',
                 f'把完全相同的回答调到第二位，同一位评委给的胜率跌至 {w_second:.3f}，仅因顺序就差了 {swing:.3f}。'), {
        'fg-1st': {'fill': RED}, 'rv-1st': {'fill': RED},
        'rl-2nd': {'o': 1}, 'bg-2nd': {'o': 1},
        'fg-2nd': {'o': 1, 'width': W_bar(w_second), 'fill': YELLOW},
        'rv-2nd': {'o': 1, 'fill': YELLOW},
        'sub-note': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Judge both orders and average the score gaps -> cancels position push!
    sc.change(bi(f'Judging every pair in both orders and averaging the score gaps cancels the slot push, landing at {w_avg:.3f} ({agr_avg:.3f} agreement).',
                 f'每组都按正反两种顺序各评一次并平均分差，就能抵消位置偏见，回到 {w_avg:.3f}（与人一致率 {agr_avg:.3f}）。'), {
        'fg-2nd': {'fill': RED}, 'rv-2nd': {'fill': RED}, 'sub-note': {'fill': GREY},
        'rl-avg': {'o': 1}, 'bg-avg': {'o': 1},
        'fg-avg': {'o': 1, 'width': W_bar(w_avg), 'fill': YELLOW},
        'rv-avg': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Swapping removes position bias at double the calls, though padded long answers and close ties still need human checks.',
                 '正反互换花双倍调用消除了位置偏见，但灌水长文和势均力敌的难题仍需人工抽查。'), {
        'fg-avg': {'fill': TEAL}, 'rv-avg': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, make_sc in [('position-bias-and-swapping', scene_position_bias_and_swapping)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
