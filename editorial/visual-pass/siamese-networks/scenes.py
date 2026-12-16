import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('siamese-networks')
X = ns['X']
PAIRS = ns['PAIRS']
objective = ns['objective']
initial = ns['initial']
train = ns['train']

t0 = initial()
loss0, _, p0 = objective(t0)
h0 = np.tanh(X @ t0[:4].reshape(2, 2))
pos_p0 = float(np.mean([p0[k] for k, (_, _, y) in enumerate(PAIRS) if y == 1]))
neg_p0 = float(np.mean([p0[k] for k, (_, _, y) in enumerate(PAIRS) if y == 0]))

n_steps = 500
t_end, _, (loss_end, _, p_end) = train()
w_end = t_end[:4].reshape(2, 2)
h_end = np.tanh(X @ w_end)
pos_pe = float(np.mean([p_end[k] for k, (_, _, y) in enumerate(PAIRS) if y == 1]))
neg_pe = float(np.mean([p_end[k] for k, (_, _, y) in enumerate(PAIRS) if y == 0]))

gallery = np.tanh(X[[0, 2]] @ w_end)
queries = np.tanh(X[[1, 3]] @ w_end)
dist_mat = np.sum((queries[:, None, :] - gallery[None, :, :]) ** 2, axis=2)
d_match = float(dist_mat[0, 0])
d_other = float(dist_mat[0, 1])

n_pts = len(X)
n_pos = sum(1 for _, _, y in PAIRS if y == 1)
n_neg = sum(1 for _, _, y in PAIRS if y == 0)

OUT = R / 'public' / 'anim' / 'siamese-networks'


def scene_shared_encoder_pairs():
    sc = Scene(bi('One shared encoder for pair matching',
                  '用同一编码器比较成对样本'), h=256)

    cx, cy, u = 100, 124, 52

    def px(v):
        return cx + u * float(v[0])

    def py(v):
        return cy - u * float(v[1])

    # All rects first
    sc.rect('tbox', cx - u, cy - u, 2 * u, 2 * u, fill='#131c30', stroke=DIM, sw=1.4, rx=5, o=0)
    sc.rect('card1', 190, 48, 192, 68, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.rect('card2', 190, 128, 192, 68, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)

    sc.line('ax-h', cx - u, cy, cx + u, cy, stroke=DIM, width=1, o=0)
    sc.line('ax-v', cx, cy - u, cx, cy + u, stroke=DIM, width=1, o=0)

    # Pair lines: 2 positive (0-1, 2-3), 2 representative negative diagonals (0-2, 1-3)
    sc.line('neg-a', px(h0[0]), py(h0[0]), px(h0[2]), py(h0[2]), stroke=RED, width=1.4, dash='3 3', o=0)
    sc.line('neg-b', px(h0[1]), py(h0[1]), px(h0[3]), py(h0[3]), stroke=RED, width=1.4, dash='3 3', o=0)
    sc.line('pos-a', px(h0[0]), py(h0[0]), px(h0[1]), py(h0[1]), stroke=TEAL, width=2.2, o=0)
    sc.line('pos-b', px(h0[2]), py(h0[2]), px(h0[3]), py(h0[3]), stroke=BLUE, width=2.2, o=0)

    # Cached gallery references (0, 2 as hollow rings) & queries (1, 3 as dots)
    sc.circle('pt-0', px(h0[0]), py(h0[0]), 6.0, fill=BG, stroke=TEAL, sw=2.2, o=0)
    sc.circle('pt-1', px(h0[1]), py(h0[1]), 3.8, fill=TEAL, o=0)
    sc.circle('pt-2', px(h0[2]), py(h0[2]), 6.0, fill=BG, stroke=BLUE, sw=2.2, o=0)
    sc.circle('pt-3', px(h0[3]), py(h0[3]), 3.8, fill=BLUE, o=0)

    # 6 short labels total
    sc.text('l-hdr', cx, 32, bi('Shared tanh box', '共享编码方框'), size=14, fill=GREY, weight=600, o=0)
    sc.text('c1-a', 286, 74,
            bi(f'same-pair prob {pos_p0:.2f} ✓', f'同物配对概率 {pos_p0:.2f} ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('c1-b', 286, 100,
            bi(f'diff-pair prob {neg_p0:.2f} ✗', f'异物配对概率 {neg_p0:.2f} ✗'),
            size=13, fill=RED, weight=600, o=0)
    sc.text('c2-a', 286, 154,
            bi(f'pair loss {loss0:.3f}', f'成对损失 {loss0:.3f}'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('c2-b', 286, 180,
            bi(f'cache dist {d_match:.4f} vs {d_other:.2f}', f'缓存距离 {d_match:.4f} 对 {d_other:.2f}'),
            size=13, fill=PURPLE, weight=600, o=0)
    sc.text('bot', 200, 236,
            bi('rings = cached references · rebuild cache if weights change',
               '圆环 = 缓存参考向量 · 权重更新后须重建缓存'),
            size=13, fill=GREY, weight=600, o=0)

    # Step 1: 4 items mapped into shared tanh box; pairs still wide apart (prob 0.45, loss 0.483)
    sc.change(bi(f'One shared encoder maps {n_pts} items into the box. Matching pairs still sit apart (match prob {pos_p0:.2f}, loss {loss0:.3f}).',
                 f'同一编码器把 {n_pts} 个样本映入方框：同物配对仍隔得较开（同物概率 {pos_p0:.2f}，损失 {loss0:.3f}）。'), {
        'tbox': {'o': 1}, 'ax-h': {'o': 1}, 'ax-v': {'o': 1}, 'l-hdr': {'o': 1},
        'pos-a': {'o': 1}, 'pos-b': {'o': 1},
        'pt-0': {'o': 1, 'stroke': YELLOW}, 'pt-1': {'o': 1, 'fill': YELLOW},
        'pt-2': {'o': 1, 'stroke': YELLOW}, 'pt-3': {'o': 1, 'fill': YELLOW},
        'card1': {'o': 1}, 'c1-a': {'o': 1, 'fill': YELLOW}, 'c1-b': {'o': 1},
        'card2': {'o': 1}, 'c2-a': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: 2 matching pairs pull together & 4 non-matching pairs push apart across both branches
    sc.change(bi(f'Across {n_pos} matching and {n_neg} non-matching pairs, gradients from both ends of every pair sum into the shared weights.',
                 f'在 {n_pos} 组同物与 {n_neg} 组异物配对上，每对两端的梯度都会累加到同一套共享权重中。'), {
        'pt-0': {'stroke': TEAL}, 'pt-1': {'fill': TEAL},
        'pt-2': {'stroke': BLUE}, 'pt-3': {'fill': BLUE},
        'c1-a': {'fill': TEAL}, 'c2-a': {'fill': WHITE},
        'pos-a': {'stroke': YELLOW}, 'pos-b': {'stroke': YELLOW},
        'neg-a': {'o': 1, 'stroke': YELLOW}, 'neg-b': {'o': 1, 'stroke': YELLOW},
    })

    # Step 3: 500 updates pull same-object pairs into opposite corners -> prob 0.922 vs 0.012, loss 0.035
    sc.change(bi(f'After {n_steps} updates, matching pairs pull into opposite corners: match prob reaches {pos_pe:.3f}, non-match {neg_pe:.3f}, loss {loss_end:.3f}.',
                 f'经 {n_steps} 次更新，两组同物分别聚向对角：同物概率达 {pos_pe:.3f}，异物降至 {neg_pe:.3f}，损失 {loss_end:.3f}。'), {
        'pos-a': {'x1': px(h_end[0]), 'y1': py(h_end[0]), 'x2': px(h_end[1]), 'y2': py(h_end[1]), 'stroke': TEAL},
        'pos-b': {'x1': px(h_end[2]), 'y1': py(h_end[2]), 'x2': px(h_end[3]), 'y2': py(h_end[3]), 'stroke': BLUE},
        'neg-a': {'x1': px(h_end[0]), 'y1': py(h_end[0]), 'x2': px(h_end[2]), 'y2': py(h_end[2]), 'stroke': RED},
        'neg-b': {'x1': px(h_end[1]), 'y1': py(h_end[1]), 'x2': px(h_end[3]), 'y2': py(h_end[3]), 'stroke': RED},
        'pt-0': {'cx': px(h_end[0]), 'cy': py(h_end[0]), 'stroke': YELLOW},
        'pt-1': {'cx': px(h_end[1]), 'cy': py(h_end[1]), 'fill': YELLOW},
        'pt-2': {'cx': px(h_end[2]), 'cy': py(h_end[2]), 'stroke': YELLOW},
        'pt-3': {'cx': px(h_end[3]), 'cy': py(h_end[3]), 'fill': YELLOW},
        'card1': {'stroke': YELLOW},
        'c1-a': {'fill': YELLOW, 'text': bi(f'same-pair prob {pos_pe:.3f} ✓', f'同物配对概率 {pos_pe:.3f} ✓')},
        'c1-b': {'fill': YELLOW, 'text': bi(f'diff-pair prob {neg_pe:.3f} ✗', f'异物配对概率 {neg_pe:.3f} ✗')},
        'c2-a': {'fill': YELLOW, 'text': bi(f'pair loss {loss_end:.3f} ✓', f'成对损失 {loss_end:.3f} ✓')},
    })

    # Step 4: Cached gallery lookup (rings = cached references 0 and 2, dist 0.0006 vs 6.83)
    sc.change(bi(f'Saved reference vectors can be compared with a query (distance {d_match:.4f} vs {d_other:.2f}), but must be rebuilt when weights change.',
                 f'保存好的参考向量可与查询比距离（{d_match:.4f} 对 {d_other:.2f}），但权重一变就必须重建。'), {
        'card1': {'stroke': DIM},
        'c1-a': {'fill': TEAL}, 'c1-b': {'fill': RED}, 'c2-a': {'fill': TEAL},
        'pt-1': {'fill': TEAL}, 'pt-3': {'fill': BLUE},
        'pt-0': {'stroke': YELLOW}, 'pt-2': {'stroke': YELLOW},
        'card2': {'stroke': YELLOW},
        'c2-b': {'o': 1, 'fill': YELLOW},
        'bot': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Sharing one encoder puts references and queries in the same space—as long as both sides run the same weights.',
                 '共享同一编码器能让参考图与查询落在同一空间——前提是两端运行完全相同版本的权重。'), {
        'pt-0': {'stroke': TEAL}, 'pt-2': {'stroke': BLUE},
        'card2': {'stroke': PURPLE},
        'c2-b': {'fill': PURPLE},
        'bot': {'fill': GREY},
    })

    return sc


dims = {'shared-encoder-pair-matching': scene_shared_encoder_pairs().write(OUT, 'shared-encoder-pair-matching')}
print(json.dumps(dims))
