import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('encoder-only-models')
res = ns['demo']()

bi_rec = res['models']['bidirectional']
lo_rec = res['models']['left_only']

w_bi = [float(v) for v in bi_rec['weights']]         # [~0.0003, ~0.018, ~0.982]
w_lo = [float(v) for v in lo_rec['weights']]         # [~0.018, ~0.982, 0.0]
loss_bi = float(bi_rec['loss'])                      # ~0.3251
loss_lo = float(lo_rec['loss'])                      # ~0.6931
p_bi_1 = float(bi_rec['probabilities'][1])           # context [0, MASK, 1] -> ~0.90
p_lo_1 = float(lo_rec['probabilities'][1])           # context [0, MASK, 1] -> 0.50
pseudo_sum = float(res['product_of_conditionals_mass'])  # 1.64
joint_sum = float(res['joint_mass'])                     # 1.00

OUT = R / 'public' / 'anim' / 'encoder-only-models'
dims = {}


def scene_bidirectional_clue_and_pseudolikelihood():
    sc = Scene(bi('Reading both sides unlocks right-hand clues',
                  '读取两侧才能用上右边的线索'), h=306)

    cx = [68, 178, 288]
    cy = 68

    # Three token boxes: Left (0), Middle ([MASK], value 0), Right (1, holds target clue)
    t_specs = [
        ('t0', cx[0], bi('left: 0', '左: 0'), BLUE),
        ('t1', cx[1], bi('[MASK]', '遮盖位'), PURPLE),
        ('t2', cx[2], bi('right: 1', '右: 1'), TEAL),
    ]
    for tid, xx, lbl, col in t_specs:
        sc.rect(f'bx-{tid}', xx - 42, cy - 16, 84, 32, fill='#172136', stroke=col, sw=1.5, rx=6, o=0)
        sc.text(f'tx-{tid}', xx, cy + 5, lbl, size=13, fill=WHITE, weight=700, o=0)

    # Arcs from left and right into middle [MASK] query
    sc.path('ar-l', f'M {cx[0]} {cy - 18} Q {(cx[0] + cx[1]) / 2} 22 {cx[1] - 10} {cy - 18}',
            stroke=BLUE, width=1.8, o=0)
    sc.path('ar-r', f'M {cx[2]} {cy - 18} Q {(cx[1] + cx[2]) / 2} 22 {cx[1] + 10} {cy - 18}',
            stroke=TEAL, width=2.4, o=0)

    # Readout comparison cards (y = 104..166)
    sc.rect('c-lo', 20, 106, 174, 62, fill='#172136', stroke=RED, sw=1.4, rx=7, o=0)
    sc.text('tlo-1', 107, 127, bi(f'Left-only: p = {p_lo_1:.2f}', f'仅看左侧: p = {p_lo_1:.2f}'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('tlo-2', 107, 152, bi(f'loss = {loss_lo:.3f}', f'损失 = {loss_lo:.3f}'),
            size=13, fill=WHITE, weight=700, o=0)

    sc.rect('c-bi', 206, 106, 174, 62, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('tbi-1', 293, 127, bi(f'Both sides: p = {p_bi_1:.2f}', f'双侧可见: p = {p_bi_1:.2f}'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('tbi-2', 293, 152, bi(f'loss = {loss_bi:.3f}', f'损失 = {loss_bi:.3f}'),
            size=13, fill=WHITE, weight=700, o=0)

    # Pseudo-likelihood product sum bar (y = 186..226)
    sc.rect('pbox', 20, 186, 360, 42, fill='#172136', stroke=PURPLE, sw=1.4, rx=7, o=0)
    sc.text('ptxt-1', 200, 204,
            bi(f'True joint sum = {joint_sum:.2f} ✓', f'真实联合总和 = {joint_sum:.2f} ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('ptxt-2', 200, 222,
            bi(f'P(x|y)·P(y|x) sum = {pseudo_sum:.2f} ✗ (not a joint)',
               f'双向条件直乘总和 = {pseudo_sum:.2f} ✗（非联合分布）'),
            size=13, fill=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 18 + 5,
            bi('Read both sides for context; product sum ≠ 1',
               '双向读取适合提取表示，但条件概率直乘总和不为 1'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 3-token input [0, MASK, 1] where right bit determines target 0.90
    sc.change(bi('In this 3-position synthetic task, the masked middle target depends on the right bit (target chance 0.90 when right is 1).',
                 '在这个三位置合成任务里，中间遮盖位的目标概率由右侧比特决定（右为 1 时目标概率为 0.90）。'), {
        'bx-t0': {'o': 1}, 'tx-t0': {'o': 1},
        'bx-t1': {'o': 1, 'stroke': YELLOW}, 'tx-t1': {'o': 1, 'fill': YELLOW},
        'bx-t2': {'o': 1, 'stroke': YELLOW}, 'tx-t2': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Left-only blocks right key -> stuck at p = 0.50, loss = 0.693
    sc.change(bi(f'Blocking the right position leaves the reader blind to the clue, predicting {p_lo_1:.2f} with loss {loss_lo:.3f}.',
                 f'屏蔽右侧位置后，读出头看不到线索，只能预测 {p_lo_1:.2f}，损失停在 {loss_lo:.3f}。'), {
        'bx-t1': {'stroke': PURPLE}, 'tx-t1': {'fill': WHITE},
        'bx-t2': {'stroke': GREY, 'o': 0.45}, 'tx-t2': {'fill': GREY, 'o': 0.45},
        'ar-l': {'o': 1, 'stroke': YELLOW},
        'c-lo': {'o': 1, 'stroke': YELLOW}, 'tlo-1': {'o': 1, 'fill': YELLOW}, 'tlo-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Bidirectional opens right key (weight 0.98) -> p = 0.90, loss = 0.325
    sc.change(bi(f'Allowing bidirectional attention puts {w_bi[2]:.2f} weight on the right bit, reaching {p_bi_1:.2f} and the lowest possible loss, {loss_bi:.3f}.',
                 f'开启双向可见性后，注意力给右侧分配 {w_bi[2]:.2f} 权重，预测达 {p_bi_1:.2f}、损失降到最低可能值 {loss_bi:.3f}。'), {
        'ar-l': {'stroke': BLUE},
        'c-lo': {'stroke': RED}, 'tlo-1': {'fill': RED}, 'tlo-2': {'fill': WHITE},
        'bx-t2': {'stroke': YELLOW, 'o': 1}, 'tx-t2': {'fill': YELLOW, 'o': 1},
        'ar-r': {'o': 1, 'stroke': YELLOW},
        'c-bi': {'o': 1, 'stroke': YELLOW}, 'tbi-1': {'o': 1, 'fill': YELLOW}, 'tbi-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Multiplying two bidirectional conditionals gives 1.64 != 1.00
    sc.change(bi(f'In a separate two-bit check, multiplying each bit’s chance given the other sums to {pseudo_sum:.2f}, not {joint_sum:.2f}: not a true probability.',
                 f'在另一个双比特检验里，把“已知对方时”的两个概率相乘，总和是 {pseudo_sum:.2f} 而非 {joint_sum:.2f}，不是真正的概率。'), {
        'bx-t2': {'stroke': TEAL}, 'tx-t2': {'fill': WHITE},
        'ar-r': {'stroke': TEAL},
        'c-bi': {'stroke': TEAL}, 'tbi-1': {'fill': TEAL}, 'tbi-2': {'fill': WHITE},
        'pbox': {'o': 1, 'stroke': YELLOW}, 'ptxt-1': {'o': 1}, 'ptxt-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, bidirectional encoders use both sides for representations, not to multiply token conditionals directly.',
                 '在这个小例子里，双向编码器适合综合两侧信息提取表示，而不是把各位置条件预测直接乘成句子概率。'), {
        'pbox': {'stroke': PURPLE}, 'ptxt-2': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['bidirectional-clue-and-pseudolikelihood'] = scene_bidirectional_clue_and_pseudolikelihood().write(
    OUT, 'bidirectional-clue-and-pseudolikelihood')
print(json.dumps(dims))
