import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('self-attention')
scalar_self_attention = ns['scalar_self_attention']
x = ns['x']                                    # [1.0, 2.0, -1.0]
full = ns['full']                              # [1.635..., 1.874..., -0.645...]
weights = ns['weights']
causal = ns['causal']                          # [1.0, 1.880..., -0.645...]
mask_weights = ns['mask_weights']
changed = ns['changed']                        # [1.0, 1.880..., 100.0]

x_changed = [1.0, 2.0, 100.0]
_, changed_mask_weights = scalar_self_attention(x_changed, True)
w01 = weights[0][1]

OUT = R / 'public' / 'anim' / 'self-attention'
dims = {}


def _sw(w):
    return round(1.2 + 4.2 * w, 2)


def scene_mixing_and_causal_mask():
    sc = Scene(bi('How self-attention mixes and blocks items',
                  '自注意力如何混合序列并屏蔽未来'), h=298)

    xs = [92, 180, 268]
    y_in, h_box, w_box = 26, 34, 58
    y_out = 180

    # Row labels on the left
    sc.text('row-in', 50, y_in + 17 + 5, bi('input', '输入'),
            size=13, color=GREY, weight=700, anchor='end', o=0)
    sc.text('row-out', 50, y_out + 17 + 5, bi('output', '输出'),
            size=13, color=GREY, weight=700, anchor='end', o=0)

    # Attention connection lines (drawn BEFORE boxes so nothing crosses box text)
    y1 = y_in + h_box + 2
    y2 = y_out - 2
    for i in range(3):
        for j in range(3):
            sc.line(f'lnk-{i}-{j}', xs[j], y1, xs[i], y2,
                    color=BLUE, width=_sw(weights[i][j]), o=0)

    # Blocked-future legend badge on right of middle band
    sc.text('mask-tag', 386, 124,
            bi('✕ future cut', '✕ 切断未来'),
            size=13, color=RED, weight=700, anchor='end', o=0)

    # Top input boxes and values
    for j in range(3):
        sc.rect(f'in-b{j}', xs[j] - w_box / 2, y_in, w_box, h_box,
                fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
        sc.text(f'in-t{j}', xs[j], y_in + h_box / 2 + 5,
                f'{x[j]:.0f}', size=14, color=BLUE, weight=700, o=0)

    # Bottom output boxes and values
    for i in range(3):
        sc.rect(f'out-b{i}', xs[i] - w_box / 2, y_out, w_box, h_box,
                fill='#172136', stroke=TEAL, sw=1.6, rx=7, o=0)
        sc.text(f'out-t{i}', xs[i], y_out + h_box / 2 + 5,
                f'{full[i]:.2f}', size=14, color=TEAL, weight=700, o=0)

    # Takeaway banner
    sc.rect('bar', 14, 244, 372, 36, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bar-txt', 200, 244 + 18 + 5,
            bi('Each position blends allowed items; future links stay cut',
               '各位置混合允许读取的项，未来连线被阻断'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Three input numbers
    s1 = {'row-in': {'o': 1}}
    for j in range(3):
        s1[f'in-b{j}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'in-t{j}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Start with a sequence of three numbers: {x[0]:.0f}, {x[1]:.0f}, and {x[2]:.0f}.',
                 f'先看一个包含三个数的序列：{x[0]:.0f}、{x[1]:.0f} 和 {x[2]:.0f}。'), s1)

    # Step 2: Position 1 reads all three items -> 1.64
    s2 = {'row-out': {'o': 1}}
    for j in range(3):
        s2[f'in-b{j}'] = {'stroke': BLUE}
        s2[f'in-t{j}'] = {'fill': BLUE}
        s2[f'lnk-0-{j}'] = {'o': 1, 'stroke': YELLOW}
    s2['out-b0'] = {'o': 1, 'stroke': YELLOW}
    s2['out-t0'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Position 1 reads the whole row, giving weight {w01:.2f} to {x[1]:.0f} to form the blend {full[0]:.2f}.',
                 f'第 1 个位置读取整行，给 {x[1]:.0f} 分配 {w01:.2f} 的权重，混合出 {full[0]:.2f}。'), s2)

    # Step 3: Positions 2 and 3 build their own blends -> 1.87 and -0.65
    s3 = {'out-b0': {'stroke': TEAL}, 'out-t0': {'fill': TEAL}}
    for j in range(3):
        s3[f'lnk-0-{j}'] = {'stroke': TEAL, 'o': 0.55}
    for i in (1, 2):
        s3[f'out-b{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'out-t{i}'] = {'o': 1, 'fill': YELLOW}
        for j in range(3):
            s3[f'lnk-{i}-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Positions 2 and 3 read the same sequence with their own weights, getting {full[1]:.2f} and {full[2]:.2f}.',
                 f'第 2、3 个位置用各自权重读取同一序列，得到 {full[1]:.2f} 和 {full[2]:.2f}。'), s3)

    # Step 4: Causal mask cuts future links (j > i), updating outputs 1 and 2 to 1.00 and 1.88
    s4 = {'out-b2': {'stroke': TEAL}, 'out-t2': {'fill': TEAL}, 'mask-tag': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        for j in range(3):
            if j > i:
                s4[f'lnk-{i}-{j}'] = {'stroke': YELLOW, 'stroke_width': 1.5, 'dash': '4 4', 'o': 0.85}
            else:
                s4[f'lnk-{i}-{j}'] = {'stroke': TEAL, 'stroke_width': _sw(mask_weights[i][j]), 'o': 0.85}
    for i in (0, 1):
        s4[f'out-b{i}'] = {'stroke': YELLOW}
        s4[f'out-t{i}'] = {'fill': YELLOW, 'text': f'{causal[i]:.2f}'}
    sc.change(bi(f'A causal mask (a rule blocking later items) cuts future links, changing the first two outputs to {causal[0]:.2f} and {causal[1]:.2f}.',
                 f'因果掩码（禁止读取后续项的规则）切断未来连线，前两个输出变为 {causal[0]:.2f} 和 {causal[1]:.2f}。'), s4)

    # Step 5: Change final input from -1 to 100; earlier causal outputs stay 1.00 and 1.88
    s5 = {
        'mask-tag': {'fill': RED},
        'out-b0': {'stroke': TEAL}, 'out-t0': {'fill': TEAL},
        'out-b1': {'stroke': TEAL}, 'out-t1': {'fill': TEAL},
        'in-b2': {'stroke': YELLOW}, 'in-t2': {'fill': YELLOW, 'text': f'{x_changed[2]:.0f}'},
        'out-b2': {'stroke': YELLOW}, 'out-t2': {'fill': YELLOW, 'text': f'{changed[2]:.0f}'},
    }
    for i in range(3):
        for j in range(3):
            if j > i:
                s5[f'lnk-{i}-{j}'] = {'stroke': RED}
            elif i == 2:
                s5[f'lnk-2-{j}'] = {'stroke_width': _sw(changed_mask_weights[2][j]),
                                    'stroke': YELLOW if j == 2 else TEAL}
    sc.change(bi(f'Change the last input to {x_changed[2]:.0f}: the third output becomes {changed[2]:.0f}, while {changed[0]:.2f} and {changed[1]:.2f} do not change.',
                 f'把末尾输入改成 {x_changed[2]:.0f}：末尾输出变为 {changed[2]:.0f}，前两个输出仍保持 {changed[0]:.2f} 和 {changed[1]:.2f}。'), s5)

    # Step 6: Takeaway
    s6 = {
        'in-b2': {'stroke': BLUE}, 'in-t2': {'fill': BLUE},
        'out-b2': {'stroke': TEAL}, 'out-t2': {'fill': TEAL},
        'lnk-2-2': {'stroke': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    }
    sc.change(bi('Self-attention blends items from the same sequence, and a causal mask stops future items from leaking back.',
                 '自注意力按权重混合同一序列的信息，因果掩码则阻止未来信息向后泄漏。'), s6)

    return sc


dims['mixing-and-causal-mask'] = scene_mixing_and_causal_mask().write(OUT, 'mixing-and-causal-mask')
print(json.dumps(dims))
