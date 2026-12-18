import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('contextual-embeddings')
res = ns['demo']()

q0, q1 = res['queries']
b0 = np.array(q0['before_bank_layers'], dtype=float)
b1 = np.array(q1['before_bank_layers'], dtype=float)
a0 = np.array(q0['after_bank_layers'], dtype=float)
a1 = np.array(q1['after_bank_layers'], dtype=float)
m0 = np.array(q0['mixed_bank_vector'], dtype=float)
m1 = np.array(q1['mixed_bank_vector'], dtype=float)

d_static = float(np.linalg.norm(a0[0] - a1[0]))      # 0.0
d_l1_tr = float(np.linalg.norm(a0[1] - a1[1]))       # ~0.014709
d_l1_un = float(np.linalg.norm(b0[1] - b1[1]))       # ~0.017212
d_l2_tr = float(np.linalg.norm(a0[2] - a1[2]))       # ~0.005057
d_mix = float(np.linalg.norm(m0 - m1))               # ~0.0035

OUT = R / 'public' / 'anim' / 'contextual-embeddings'
dims = {}


def scene_neighbors_split_word_vector():
    sc = Scene(bi('Neighbors split one word into two vectors',
                  '上下文如何把同一个词拆成不同向量'), h=306)

    # Top context flow: left & right words feeding into 'bank'
    sc.rect('c1-l', 24, 42, 80, 24, fill='#172136', stroke=BLUE, sw=1.3, rx=5, o=0)
    sc.text('t1-l', 64, 59, bi('river', '河岸语境'), size=13, fill=BLUE, weight=700, o=0)
    sc.arrow('a1-l', 106, 54, 148, 54, stroke=BLUE, width=1.6, o=0)

    sc.rect('c1-m', 150, 42, 76, 24, fill='#172136', stroke=BLUE, sw=1.6, rx=5, o=0)
    sc.text('t1-m', 188, 59, bi('bank (1)', '词 bank₁'), size=13, fill=WHITE, weight=700, o=0)

    sc.arrow('a1-r', 270, 54, 228, 54, stroke=BLUE, width=1.6, o=0)
    sc.rect('c1-r', 272, 42, 84, 24, fill='#172136', stroke=BLUE, sw=1.3, rx=5, o=0)
    sc.text('t1-r', 314, 59, bi('floods', '泛滥'), size=13, fill=BLUE, weight=700, o=0)

    sc.rect('c2-l', 24, 74, 80, 24, fill='#172136', stroke=TEAL, sw=1.3, rx=5, o=0)
    sc.text('t2-l', 64, 91, bi('central', '央行语境'), size=13, fill=TEAL, weight=700, o=0)
    sc.arrow('a2-l', 106, 86, 148, 86, stroke=TEAL, width=1.6, o=0)

    sc.rect('c2-m', 150, 74, 76, 24, fill='#172136', stroke=TEAL, sw=1.6, rx=5, o=0)
    sc.text('t2-m', 188, 91, bi('bank (2)', '词 bank₂'), size=13, fill=WHITE, weight=700, o=0)

    sc.arrow('a2-r', 270, 86, 228, 86, stroke=TEAL, width=1.6, o=0)
    sc.rect('c2-r', 272, 74, 84, 24, fill='#172136', stroke=TEAL, sw=1.3, rx=5, o=0)
    sc.text('t2-r', 314, 91, bi('lends', '放贷'), size=13, fill=TEAL, weight=700, o=0)

    # Bottom distance comparison bars (scale 0 to 0.020 -> width 200 px, x = 114..314)
    bx0, bw_max, d_max = 116, 190, 0.020

    def W_d(val):
        return max(2.0, round((val / d_max) * bw_max, 2))

    rows = [
        ('l0', 132, bi('static L0', '静态层 0'), d_static, GREY),
        ('l1', 164, bi('context L1', '双向层 1'), d_l1_tr, BLUE),
        ('l2', 196, bi('context L2', '双向层 2'), d_l2_tr, PURPLE),
        ('mx', 224, bi('3-layer mix', '三层混合'), d_mix, TEAL),
    ]
    for rid, yy, lbl, val, col in rows:
        sc.text(f'rl-{rid}', 106, yy + 11, lbl, size=13, fill=GREY, anchor='end', weight=700, o=0)
        sc.rect(f'bg-{rid}', bx0, yy, bw_max, 14, fill='#172136', stroke=DIM, sw=1.1, rx=3, o=0)
        sc.rect(f'fg-{rid}', bx0, yy, W_d(val), 14, fill=col, rx=3, o=0)
        sc.text(f'vl-{rid}', bx0 + bw_max + 8, yy + 12, f'{val:.4f}',
                size=13, fill=col, anchor='start', weight=700, o=0)

    # Untrained L1 vertical tick marker at d_l1_un = 0.0172
    ux = bx0 + W_d(d_l1_un)
    sc.line('un-mk', ux, 158, ux, 184, stroke=RED, width=2.2, dash='3 2', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 18 + 5,
            bi('Context separates vectors; task tests meaning',
               '语境拉开同形词向量，但语义好坏仍需下游任务检验'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Static lookup Layer 0 gives distance 0
    sc.change(bi(f'In these two made-up phrases, static lookup layer 0 assigns the exact same row to bank (distance {d_static:.4f}).',
                 f'在这两个虚构短语中，静态查表层 0 给两次出现的 bank 分配同一行向量（距离 {d_static:.4f}）。'), {
        'c1-m': {'o': 1, 'stroke': YELLOW}, 't1-m': {'o': 1, 'fill': YELLOW},
        'c2-m': {'o': 1, 'stroke': YELLOW}, 't2-m': {'o': 1, 'fill': YELLOW},
        'rl-l0': {'o': 1}, 'bg-l0': {'o': 1}, 'fg-l0': {'o': 1, 'fill': YELLOW}, 'vl-l0': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Forward and backward neighbors pull Layer 1 apart to 0.0147
    sc.change(bi(f'Reading the different neighbors on both sides gives the two banks different trained layer-1 vectors (distance {d_l1_tr:.4f}).',
                 f'从左右两侧读入不同邻词后，训练后的第 1 层给两个 bank 不同的向量（距离 {d_l1_tr:.4f}）。'), {
        'c1-m': {'stroke': BLUE}, 't1-m': {'fill': WHITE},
        'c2-m': {'stroke': TEAL}, 't2-m': {'fill': WHITE},
        'fg-l0': {'fill': GREY}, 'vl-l0': {'fill': GREY},
        'c1-l': {'o': 1}, 't1-l': {'o': 1}, 'a1-l': {'o': 1, 'stroke': YELLOW},
        'c1-r': {'o': 1}, 't1-r': {'o': 1}, 'a1-r': {'o': 1, 'stroke': YELLOW},
        'c2-l': {'o': 1}, 't2-l': {'o': 1}, 'a2-l': {'o': 1, 'stroke': YELLOW},
        'c2-r': {'o': 1}, 't2-r': {'o': 1}, 'a2-r': {'o': 1, 'stroke': YELLOW},
        'rl-l1': {'o': 1}, 'bg-l1': {'o': 1}, 'fg-l1': {'o': 1, 'fill': YELLOW}, 'vl-l1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Layer 2 (0.0051) and equal 3-layer mixture (0.0035)
    sc.change(bi(f'Layer 2 separates them by {d_l2_tr:.4f}, and averaging all three layers yields distinct mixed vectors (distance {d_mix:.4f}).',
                 f'第 2 层距离为 {d_l2_tr:.4f}，对三层做等权平均后得到不同的混合向量（距离 {d_mix:.4f}）。'), {
        'a1-l': {'stroke': BLUE}, 'a1-r': {'stroke': BLUE},
        'a2-l': {'stroke': TEAL}, 'a2-r': {'stroke': TEAL},
        'fg-l1': {'fill': BLUE}, 'vl-l1': {'fill': BLUE},
        'rl-l2': {'o': 1}, 'bg-l2': {'o': 1}, 'fg-l2': {'o': 1, 'fill': YELLOW}, 'vl-l2': {'o': 1, 'fill': YELLOW},
        'rl-mx': {'o': 1}, 'bg-mx': {'o': 1}, 'fg-mx': {'o': 1, 'fill': YELLOW}, 'vl-mx': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Untrained marker on L1 (0.0172 > 0.0147) warns distance != semantic proof
    sc.change(bi(f'Before training, random weights already gave layer-1 distance {d_l1_un:.4f} (dashed mark)—so raw distance alone is not proof.',
                 f'训练前的随机权重在第 1 层就已有 {d_l1_un:.4f} 的距离（虚线标出），可见距离大小本身不证明词义质量。'), {
        'fg-l2': {'fill': PURPLE}, 'vl-l2': {'fill': PURPLE},
        'fg-mx': {'fill': TEAL}, 'vl-mx': {'fill': TEAL},
        'un-mk': {'o': 1, 'stroke': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small run, bidirectional layers make vectors depend on context, while real disambiguation still needs a held-out task.',
                 '在这次小规模运行里，双向层让词向量随语境变化，但真正的词义消歧仍需留出任务来验证。'), {
        'un-mk': {'stroke': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['neighbors-split-word-vector'] = scene_neighbors_split_word_vector().write(OUT, 'neighbors-split-word-vector')
print(json.dumps(dims))
