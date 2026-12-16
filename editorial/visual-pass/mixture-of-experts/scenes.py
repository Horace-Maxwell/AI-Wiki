import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('mixture-of-experts')
gates, experts = ns['initial']()
x_in = [1, -1]
aug = [x_in[0], x_in[1], 1.0]
scores = (gates @ aug).tolist()
s0, s1, s2 = int(round(scores[0])), int(round(scores[1])), int(round(scores[2]))

y_d, _, w_d, v_d = ns['mixture'](x_in, gates, experts, None)
y_2, _, w_2, _ = ns['mixture'](x_in, gates, experts, 2)
y_1, _, w_1, _ = ns['mixture'](x_in, gates, experts, 1)
v0, v1, v2 = int(round(v_d[0])), int(round(v_d[1])), int(round(v_d[2]))
n_params = int(gates.size + experts.size)

OUT = R / 'public' / 'anim' / 'mixture-of-experts'
dims = {}


def scene_sparse_gate_evaluation():
    sc = Scene(bi('Store three experts, run only a few',
                  '存三个专家，只计算选中的几个'), h=244)

    # Input card on the left
    sc.text('in-hdr', 52, 89, bi('input', '输入'), size=13, color=GREY, weight=600, o=0)
    sc.rect('in-box', 14, 99, 76, 46, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
    sc.text('in-lbl', 52, 127, f'({x_in[0]}, {x_in[1]})', size=14, color=BLUE, weight=700, o=0)

    ycs = [46, 122, 198]
    s_vals = [s0, s1, s2]
    e_vals = [v0, v1, v2]
    bar_max = 152.0

    for i, yc in enumerate(ycs):
        idx = i + 1
        sc.arrow(f'ar-{i}', 92, 122, 114, yc, stroke=GREY, width=1.8, o=0)
        sc.rect(f'ex-box-{i}', 116, yc - 23, 174, 46, fill='#172136', stroke=PURPLE, sw=1.5, rx=7, o=0)
        sc.rect(f'trk-{i}', 127, yc + 7, bar_max, 8, fill=DIM, rx=4, o=0)
        sc.rect(f'bar-{i}', 127, yc + 7, 0.1, 8, fill=BLUE, rx=4, o=0)
        sc.text(f'ex-lbl-{i}', 203, yc - 3,
                bi(f'expert {idx}: score {s_vals[i]}', f'专家 {idx}：分数 {s_vals[i]}'),
                size=13, color=WHITE, weight=600, o=0)
        sc.arrow(f'out-ar-{i}', 292, yc, 316, 122, stroke=GREY, width=1.8, o=0)

    # Output card on the right
    sc.text('out-hdr', 353, 86, bi('output', '输出'), size=13, color=GREY, weight=600, o=0)
    sc.rect('out-box', 318, 95, 70, 54, fill='#172136', stroke=TEAL, sw=1.6, rx=7, o=0)
    sc.text('out-val', 353, 127, f'{y_d:.2f}', size=15, color=TEAL, weight=700, o=0)

    # Step 1: Input enters gate and scores the three stored experts
    sc.change(bi(f'For this input, a gate gives the three stored experts scores of {s0}, {s1} and {s2}.',
                 f'对当前输入，门控给三个专家分别打分：{s0}、{s1} 和 {s2}。'), {
        'in-hdr': {'o': 1}, 'in-box': {'o': 1}, 'in-lbl': {'o': 1},
        'ar-0': {'o': 1, 'stroke': YELLOW}, 'ar-1': {'o': 1, 'stroke': YELLOW}, 'ar-2': {'o': 1, 'stroke': YELLOW},
        'ex-box-0': {'o': 1}, 'ex-box-1': {'o': 1}, 'ex-box-2': {'o': 1},
        'ex-lbl-0': {'o': 1, 'fill': YELLOW}, 'ex-lbl-1': {'o': 1, 'fill': YELLOW}, 'ex-lbl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Dense evaluation runs all three experts
    sc.change(bi(f'Running all three experts blends their outputs by weight ({w_d[0]:.2f}, {w_d[1]:.2f}, {w_d[2]:.2f}) into {y_d:.2f}.',
                 f'全部计算时，按权重 {w_d[0]:.2f}、{w_d[1]:.2f}、{w_d[2]:.2f} 加权合并，输出 {y_d:.2f}。'), {
        'ar-0': {'stroke': GREY}, 'ar-1': {'stroke': GREY}, 'ar-2': {'stroke': GREY},
        'trk-0': {'o': 1}, 'trk-1': {'o': 1}, 'trk-2': {'o': 1},
        'bar-0': {'o': 1, 'width': bar_max * float(w_d[0]), 'fill': YELLOW},
        'bar-1': {'o': 1, 'width': bar_max * float(w_d[1]), 'fill': YELLOW},
        'bar-2': {'o': 1, 'width': bar_max * float(w_d[2]), 'fill': YELLOW},
        'ex-lbl-0': {'fill': WHITE, 'text': bi(f'weight {w_d[0]:.2f} × {e_vals[0]}', f'权重 {w_d[0]:.2f} × {e_vals[0]}')},
        'ex-lbl-1': {'fill': WHITE, 'text': bi(f'weight {w_d[1]:.2f} × {e_vals[1]}', f'权重 {w_d[1]:.2f} × {e_vals[1]}')},
        'ex-lbl-2': {'fill': WHITE, 'text': bi(f'weight {w_d[2]:.2f} × {e_vals[2]}', f'权重 {w_d[2]:.2f} × {e_vals[2]}')},
        'out-ar-0': {'o': 1}, 'out-ar-1': {'o': 1}, 'out-ar-2': {'o': 1},
        'out-hdr': {'o': 1}, 'out-box': {'o': 1, 'stroke': YELLOW}, 'out-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Top-2 skips Expert 3 and renormalizes weights of Experts 1 & 2
    sc.change(bi(f'Keeping only the top two skips the lowest expert; the remaining weights rescale to {w_2[0]:.2f} and {w_2[1]:.2f}, giving {y_2:.2f}.',
                 f'只取前两名时，最低分专家跳过不算；其余权重重算为 {w_2[0]:.2f} 和 {w_2[1]:.2f}，输出 {y_2:.2f}。'), {
        'bar-0': {'width': bar_max * float(w_2[0]), 'fill': YELLOW},
        'bar-1': {'width': bar_max * float(w_2[1]), 'fill': YELLOW},
        'bar-2': {'width': 0.1, 'o': 0},
        'trk-2': {'o': 0.35},
        'ar-2': {'o': 0.25}, 'out-ar-2': {'o': 0},
        'ex-lbl-0': {'text': bi(f'weight {w_2[0]:.2f} × {e_vals[0]}', f'权重 {w_2[0]:.2f} × {e_vals[0]}')},
        'ex-lbl-1': {'text': bi(f'weight {w_2[1]:.2f} × {e_vals[1]}', f'权重 {w_2[1]:.2f} × {e_vals[1]}')},
        'ex-lbl-2': {'fill': YELLOW, 'text': bi('stored, skipped ×', '保留参数，跳过 ×')},
        'out-box': {'stroke': YELLOW},
        'out-val': {'fill': YELLOW, 'text': f'{y_2:.2f}'},
    })

    # Step 4: Top-1 keeps only Expert 1 with full weight 1.00
    sc.change(bi(f'Keeping only the top expert skips two experts; the winner gets full weight {w_1[0]:.2f} and outputs {y_1:.2f} alone.',
                 f'只取最高分专家时，两个专家被跳过；胜出者权重为 {w_1[0]:.2f}，单独给出输出 {y_1:.2f}。'), {
        'ex-lbl-2': {'fill': GREY},
        'bar-0': {'width': bar_max * float(w_1[0]), 'fill': YELLOW},
        'bar-1': {'width': 0.1, 'o': 0},
        'trk-1': {'o': 0.35},
        'ar-1': {'o': 0.25}, 'out-ar-1': {'o': 0},
        'ex-lbl-0': {'fill': YELLOW, 'text': bi(f'weight {w_1[0]:.2f} × {e_vals[0]} ✓', f'权重 {w_1[0]:.2f} × {e_vals[0]} ✓')},
        'ex-lbl-1': {'fill': YELLOW, 'text': bi('stored, skipped ×', '保留参数，跳过 ×')},
        'out-val': {'fill': YELLOW, 'text': f'{y_1:.2f}'},
    })

    # Step 5: Final takeaway frame
    sc.change(bi(f'All {n_params} parameters stay in memory, but sparse gating saves work by running only the selected experts per input.',
                 f'全部 {n_params} 个参数都留在内存中，但稀疏门控对每个输入只运行选中的专家。'), {
        'ar-0': {'stroke': TEAL},
        'ex-box-0': {'stroke': TEAL},
        'bar-0': {'fill': TEAL},
        'ex-lbl-0': {'fill': TEAL},
        'ex-lbl-1': {'fill': GREY},
        'out-ar-0': {'stroke': TEAL},
        'out-box': {'stroke': TEAL},
        'out-val': {'fill': TEAL},
    })

    return sc


dims['sparse-gate-evaluation'] = scene_sparse_gate_evaluation().write(OUT, 'sparse-gate-evaluation')
print(json.dumps(dims))
