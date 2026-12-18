import json, math, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ctc')
info = ns['demo']()
infer = ns['infer']
enum_fn = ns['enumerate_outputs']

probs0 = info['probabilities'][0]   # [0.4, 0.35, 0.25]
p_blk, p_a, p_b = float(probs0[0]), float(probs0[1]), float(probs0[2])

p_greedy = float(info['enumeration']['best_path_probability'])    # 0.16
p_sum_a = float(info['enumeration']['mode']['probability'])       # 0.4025
p_aa = p_a * p_a                                                  # 0.1225
p_ab = p_a * p_blk                                                # 0.14
p_ba = p_blk * p_a                                                # 0.14

l_start = float(info['training_losses'][0])                       # ~0.91
l_end = float(info['training_losses'][-1])                        # ~0.51
p_trained_a = math.exp(-l_end)                                    # ~0.60

# Also compute trained empty path probability after the same 6 updates
x_tr = np.log([[p_blk, p_a, p_b], [p_blk, p_a, p_b]])
for _ in range(6):
    x_tr -= 0.3 * np.array(infer(x_tr, [1])['gradient'])
tr_dist = {tuple(row['labels']): float(row['probability']) for row in enum_fn(x_tr)['distribution']}
p_trained_emp = tr_dist[()]

OUT = R / 'public' / 'anim' / 'ctc'
dims = {}


def scene_summed_alignments():
    sc = Scene(bi('Summing frame paths beats the greedy path',
                  '累加多条帧对齐路径胜过单帧贪心'), h=296)

    pb, pa, pbb = p_blk, p_a, p_b
    pg, psa = p_greedy, p_sum_a
    paa, pab, pba = p_aa, p_ab, p_ba
    ls, le = l_start, l_end
    pta, pte = p_trained_a, p_trained_emp
    n_up = 6

    # Left panel (x = 18..224): Two frames & alignment paths
    sc.text('lhdr', 120, 22,
            bi(f'Each frame: — {pb:.2f}, a {pa:.2f}, b {pbb:.2f}',
               f'每帧概率：空白 {pb:.2f}，a {pa:.2f}，b {pbb:.2f}'),
            size=13, fill=BLUE, weight=700, o=0)

    # Greedy path card: (—, —) -> empty
    sc.rect('gp-bx', 18, 44, 206, 40, fill='#172136', stroke=RED, sw=1.5, rx=6, o=0)
    sc.text('gp-tx', 28, 69,
            bi(f'(—, —): {pg:.2f} → empty ✗', f'(空, 空): {pg:.2f} → 空串 ✗'),
            size=13, fill=RED, anchor='start', weight=700, o=0)

    # Three valid alignments that collapse to "a"
    a_paths = [
        ('(a, a)', paa, 102),
        ('(a, —)', pab, 148),
        ('(—, a)', pba, 194),
    ]
    for idx, (ptxt, pval, py) in enumerate(a_paths):
        sc.rect(f'ap-bx-{idx}', 18, py, 206, 36, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
        sc.text(f'ap-tx-{idx}', 28, py + 23,
                bi(f'{ptxt}: {pval:.2f} → "a" ✓', f'{ptxt}: {pval:.2f} → “a” ✓'),
                size=13, fill=TEAL, anchor='start', weight=600, o=0)

    sc.text('rule-note', 121, 258,
            bi('Merge repeats first, then drop —', '先合并相邻重复，再删空白 —'),
            size=13, fill=GREY, o=0)

    # Right panel (x = 248..384): Output probability bars (empty vs "a")
    sc.text('rhdr', 316, 22, bi('Output mass', '合并后总概率'), size=13, fill=GREY, weight=700, o=0)
    yb, h_scale = 236, 280.0   # 0.60 * 280 = 168 px (top at 68)
    sc.line('rbase', 246, yb, 386, yb, stroke=GREY, width=1.5, o=0)

    c_emp, c_a, bw = 282, 350, 40
    he0 = pg * h_scale
    sc.rect('b-emp', c_emp - bw / 2, yb - he0, bw, he0, fill=RED, rx=4, o=0)
    sc.text('v-emp', c_emp, yb - he0 - 8, f'{pg:.2f}', size=13, fill=RED, weight=700, o=0)
    sc.text('l-emp', c_emp, yb + 20, bi('empty', '空串'), size=13, fill=GREY, o=0)

    ha0 = psa * h_scale
    sc.rect('b-a', c_a - bw / 2, yb - ha0, bw, ha0, fill=TEAL, rx=4, o=0)
    sc.text('v-a', c_a, yb - ha0 - 8, f'{psa:.4f} ✓', size=13, fill=TEAL, weight=700, o=0)
    sc.text('l-a', c_a, yb + 20, bi('"a"', '“a”'), size=13, fill=WHITE, weight=700, o=0)

    sc.text('loss-lbl', 316, 280,
            bi(f'loss for "a": {ls:.2f}', f'目标“a”损失: {ls:.2f}'),
            size=13, fill=PURPLE, weight=700, o=0)

    # Step 1: Two frames where blank leads (0.40 vs 0.35 and 0.25)
    sc.change(bi(f'In this made-up two-frame clip, blank leads in both frames ({pb:.2f}), ahead of "a" ({pa:.2f}) and "b" ({pbb:.2f}).',
                 f'在这个两帧虚构片段里，空白在每一帧都占最高概率（{pb:.2f}），高于“a”（{pa:.2f}）和“b”（{pbb:.2f}）。'), {
        'lhdr': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Greedy path (—, —) = 0.16 collapses to empty
    sc.change(bi(f'Picking each frame\'s top symbol gives (blank, blank) with probability {pg:.2f}, collapsing to an empty output.',
                 f'若逐帧只挑最高分符号，会选出（空白, 空白），概率 {pg:.2f}，合并后变成空串。'), {
        'lhdr': {'fill': BLUE},
        'gp-bx': {'o': 1, 'stroke': YELLOW}, 'gp-tx': {'o': 1, 'fill': YELLOW},
        'rhdr': {'o': 1}, 'rbase': {'o': 1},
        'b-emp': {'o': 1, 'fill': YELLOW}, 'v-emp': {'o': 1, 'fill': YELLOW}, 'l-emp': {'o': 1},
    })

    # Step 3: Three alignments collapse to "a" and sum to 0.40 (> 0.16!)
    sc.change(bi(f'Merging repeats before dropping blanks makes three paths spell "a"; together they total {psa:.4f}, beating {pg:.2f}.',
                 f'先合并重复再删空白后，三条路径都会拼出“a”；总概率达 {psa:.4f}，反超空串的 {pg:.2f}。'), {
        'gp-bx': {'stroke': RED}, 'gp-tx': {'fill': RED},
        'b-emp': {'fill': RED}, 'v-emp': {'fill': RED},
        'ap-bx-0': {'o': 1, 'stroke': YELLOW}, 'ap-tx-0': {'o': 1, 'fill': YELLOW},
        'ap-bx-1': {'o': 1, 'stroke': YELLOW}, 'ap-tx-1': {'o': 1, 'fill': YELLOW},
        'ap-bx-2': {'o': 1, 'stroke': YELLOW}, 'ap-tx-2': {'o': 1, 'fill': YELLOW},
        'rule-note': {'o': 1},
        'b-a': {'o': 1, 'fill': YELLOW}, 'v-a': {'o': 1, 'fill': YELLOW}, 'l-a': {'o': 1},
        'loss-lbl': {'o': 1},
    })

    # Step 4: 6 gradient steps on summed-path loss (0.91 -> 0.51) lift "a" mass to 0.60
    he_tr = pte * h_scale
    ha_tr = pta * h_scale
    sc.change(bi(f'Updating frame scores {n_up} times lowers summed-path loss from {ls:.2f} to {le:.2f}, lifting total "a" probability to {pta:.2f}.',
                 f'对多路径汇总损失做 {n_up} 次梯度更新后，损失从 {ls:.2f} 降至 {le:.2f}，“a”的总概率升至 {pta:.2f}。'), {
        'ap-bx-0': {'stroke': TEAL}, 'ap-tx-0': {'fill': TEAL},
        'ap-bx-1': {'stroke': TEAL}, 'ap-tx-1': {'fill': TEAL},
        'ap-bx-2': {'stroke': TEAL}, 'ap-tx-2': {'fill': TEAL},
        'b-emp': {'y': yb - he_tr, 'height': he_tr},
        'v-emp': {'y': yb - he_tr - 8, 'text': f'{pte:.2f}'},
        'b-a': {'y': yb - ha_tr, 'height': ha_tr, 'fill': YELLOW},
        'v-a': {'y': yb - ha_tr - 8, 'text': f'{pta:.2f} ✓', 'fill': YELLOW},
        'loss-lbl': {'text': bi(f'loss: {ls:.2f} → {le:.2f}', f'损失: {ls:.2f} → {le:.2f}'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, summing every alignment that collapses to the target beats greedy decoding and trains without boundaries.',
                 '在这个小例子里，把所有能合并出目标串的帧路径相加，既胜过逐帧贪心，也无需逐帧标注边界。'), {
        'b-a': {'fill': TEAL}, 'v-a': {'fill': TEAL},
        'loss-lbl': {'fill': PURPLE},
    })

    return sc


dims['summed-alignments'] = scene_summed_alignments().write(OUT, 'summed-alignments')
print(json.dumps(dims))
