import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('encoder-decoder-llm')
res = ns['demo']()
x_data, y_data = ns['dataset']()
theta = np.array(res['parameters'], dtype=float)

# Inspect source pair row 1: (-1, +1), and its swapped version (+1, -1) (row 2)
src_orig = x_data[1]                        # [-1., +1.]
p_untr, _, _, a_untr = ns['forward']([0.0, theta[1], theta[2]], x_data)
p_tr = np.array(res['probabilities'], dtype=float)
att = np.array(res['attention'], dtype=float)

a_opp = float(att[0, 1])                    # ~0.958
a_same = float(att[0, 0])                   # ~0.042
p_orig = [float(v) for v in p_tr[1]]        # [~0.891, ~0.109]
p_swap = [float(v) for v in p_tr[2]]        # [~0.109, ~0.891]
swap_diff = float(res['source_change'])     # ~0.782
loss_end = float(res['trace'][-1][1])       # ~0.3255
loss_flr = float(res['entropy_floor'])      # ~0.3251

OUT = R / 'public' / 'anim' / 'encoder-decoder-llm'
dims = {}


def scene_cross_attention_source_swap():
    sc = Scene(bi('Cross-attention reads the full source',
                  '交叉注意力读取整个源序列'), h=306)

    # Top row: Encoder source slots x0 (left) and x1 (right)
    sx = [120, 280]
    sy_top, dy_bot = 62, 184

    sc.text('lbl-enc', 18, 67, bi('source', '源序列'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.rect('s-0', sx[0] - 42, sy_top - 16, 84, 32, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('ts-0', sx[0], sy_top + 5, 'x₀ = −1', size=13, fill=WHITE, weight=700, o=0)

    sc.rect('s-1', sx[1] - 42, sy_top - 16, 84, 32, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('ts-1', sx[1], sy_top + 5, 'x₁ = +1', size=13, fill=WHITE, weight=700, o=0)

    # Cross-attention lines from source (top) to decoder queries t=0 (left) and t=1 (right)
    # Crossing diagonals (strong 0.96 after training) and vertical straight lines (weak 0.04)
    sc.arrow('ca-00', sx[0], sy_top + 18, sx[0], dy_bot - 22, stroke=GREY, width=1.4, dash='3 3', o=0)
    sc.arrow('ca-11', sx[1], sy_top + 18, sx[1], dy_bot - 22, stroke=GREY, width=1.4, dash='3 3', o=0)
    sc.arrow('ca-10', sx[1] - 12, sy_top + 18, sx[0] + 12, dy_bot - 22, stroke=PURPLE, width=2.6, o=0)
    sc.arrow('ca-01', sx[0] + 12, sy_top + 18, sx[1] - 12, dy_bot - 22, stroke=PURPLE, width=2.6, o=0)

    # Attention weight badges placed safely outside the X intersection (left and right margins!)
    sc.text('aw-l', 76, 124, f'{a_same:.2f}', size=13, fill=GREY, anchor='end', weight=700, o=0)
    sc.text('aw-r', 324, 124, f'{a_opp:.2f}', size=13, fill=PURPLE, anchor='start', weight=700, o=0)

    # Bottom row: Decoder target probabilities p0 and p1
    sc.text('lbl-dec', 18, 189, bi('target', '目标侧'), size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.rect('d-0', sx[0] - 46, dy_bot - 18, 92, 36, fill='#172136', stroke=TEAL, sw=1.6, rx=6, o=0)
    sc.text('td-0', sx[0], dy_bot + 5, 'p₀ = 0.50', size=13, fill=WHITE, weight=700, o=0)

    sc.rect('d-1', sx[1] - 46, dy_bot - 18, 92, 36, fill='#172136', stroke=TEAL, sw=1.6, rx=6, o=0)
    sc.text('td-1', sx[1], dy_bot + 5, 'p₁ = 0.50', size=13, fill=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 18 + 5,
            bi('Target steps read any available source token',
               '解码器预测第一位时即可读取已就绪的任意源位置'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Both source positions (-1, +1) are available before target step 0 begins
    sc.change(bi('In this 2-position reversal toy, the entire source (−1, +1) is already available before target step 0 predicts.',
                 '在这个双位置倒序小实验里，整个源序列（−1, +1）在目标第 0 步开始预测前就已经全部就绪。'), {
        'lbl-enc': {'o': 1},
        's-0': {'o': 1, 'stroke': YELLOW}, 'ts-0': {'o': 1, 'fill': YELLOW},
        's-1': {'o': 1, 'stroke': YELLOW}, 'ts-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: At alpha=0, 0.50 / 0.50 cross-attention averages (-1, +1) to 0 -> p = (0.50, 0.50)
    sc.change(bi('With every attention score scaled to zero, cross-attention splits 0.50 and 0.50 across both source tokens, so both outputs stay at 0.50.',
                 '当注意力分数尺度为 0 时，交叉注意力对两个源位置各取 0.50，使两个目标输出都停在 0.50。'), {
        's-0': {'stroke': BLUE}, 'ts-0': {'fill': WHITE},
        's-1': {'stroke': BLUE}, 'ts-1': {'fill': WHITE},
        'ca-00': {'o': 1, 'stroke': YELLOW}, 'ca-11': {'o': 1, 'stroke': YELLOW},
        'ca-10': {'o': 1, 'stroke': YELLOW, 'sw': 1.6}, 'ca-01': {'o': 1, 'stroke': YELLOW, 'sw': 1.6},
        'lbl-dec': {'o': 1},
        'd-0': {'o': 1, 'stroke': YELLOW}, 'td-0': {'o': 1, 'fill': YELLOW},
        'd-1': {'o': 1, 'stroke': YELLOW}, 'td-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Trained 3-scalar reader focuses 0.96 on opposite source position -> p = (0.89, 0.11)
    sc.change(bi(f'Training puts {a_opp:.2f} weight on the opposite source token (only {a_same:.2f} on same), yielding ({p_orig[0]:.2f}, {p_orig[1]:.2f}).',
                 f'训练后交叉注意力给相反源位置分配 {a_opp:.2f} 权重（同位置仅 {a_same:.2f}），输出变为（{p_orig[0]:.2f}, {p_orig[1]:.2f}）。'), {
        'ca-00': {'stroke': GREY}, 'ca-11': {'stroke': GREY},
        'ca-10': {'stroke': YELLOW, 'sw': 2.8}, 'ca-01': {'stroke': YELLOW, 'sw': 2.8},
        'aw-l': {'o': 1}, 'aw-r': {'o': 1, 'fill': YELLOW},
        'd-0': {'stroke': TEAL}, 'd-1': {'stroke': TEAL},
        'td-0': {'text': f'p₀ = {p_orig[0]:.2f}', 'fill': YELLOW},
        'td-1': {'text': f'p₁ = {p_orig[1]:.2f}', 'fill': YELLOW},
    })

    # Step 4: Swap source to (+1, -1) -> outputs flip by 0.78 to (0.11, 0.89)
    sc.change(bi(f'Swapping the two source tokens flips the output probabilities by {swap_diff:.2f} to ({p_swap[0]:.2f}, {p_swap[1]:.2f}).',
                 f'交换两个源词元的位置后，目标输出概率随之翻转 {swap_diff:.2f}，变为（{p_swap[0]:.2f}, {p_swap[1]:.2f}）。'), {
        'ca-10': {'stroke': PURPLE, 'sw': 2.6}, 'ca-01': {'stroke': PURPLE, 'sw': 2.6},
        'aw-r': {'fill': PURPLE},
        's-0': {'stroke': YELLOW}, 's-1': {'stroke': YELLOW},
        'ts-0': {'text': 'x₀ = +1', 'fill': YELLOW},
        'ts-1': {'text': 'x₁ = −1', 'fill': YELLOW},
        'td-0': {'text': f'p₀ = {p_swap[0]:.2f}', 'fill': YELLOW},
        'td-1': {'text': f'p₁ = {p_swap[1]:.2f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, target causality never hides an already available source—cross-attention can read the end first.',
                 '在这个小例子里，目标侧的因果限制不会遮挡已就绪的源序列——生成第一个词时就能读源句末尾。'), {
        's-0': {'stroke': BLUE}, 's-1': {'stroke': BLUE},
        'ts-0': {'fill': WHITE}, 'ts-1': {'fill': WHITE},
        'td-0': {'fill': WHITE}, 'td-1': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['cross-attention-source-swap'] = scene_cross_attention_source_swap().write(OUT, 'cross-attention-source-swap')
print(json.dumps(dims))
