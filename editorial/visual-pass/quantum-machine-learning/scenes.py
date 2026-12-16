import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('quantum-machine-learning')
S = ns['S']
ys = ns['ys']
tr = ns['tr']
te = ns['te']
theta = ns['theta']
b = float(ns['b'])
circuit = ns['circuit']
expect = ns['expect']
loss_and_acc = ns['loss_and_acc']
logreg = ns['logreg']
raw = ns['raw']
pauli_feats = ns['pauli_feats']

_, acc_raw = logreg(raw[tr], raw[te])
_, acc_exact = loss_and_acc(theta, b, te)
_, acc_pauli = logreg(pauli_feats[tr], pauli_feats[te])

shots_rng = np.random.default_rng(4)
shot_means = {}
for sh in (10, 100, 1000):
    accs = []
    for _ in range(20):
        p_plus = (1 + expect(S[te], circuit(theta))) / 2
        est = 2 * shots_rng.binomial(sh, np.clip(p_plus, 0, 1)) / sh - 1
        accs.append(np.mean(np.sign(est + b) == ys[te]))
    shot_means[sh] = float(np.mean(accs))

pct_raw = round(acc_raw * 100, 1)             # 55.0
pct_s10 = round(shot_means[10] * 100, 1)      # 92.0
pct_s1000 = round(shot_means[1000] * 100, 1)  # 100.0
pct_pauli = round(acc_pauli * 100, 1)         # 100.0
n_pauli = pauli_feats.shape[1]                # 15
n_shots_lo, n_shots_hi = 10, 1000
chance_pct = 50
t0, t50, t100 = 0, 50, 100

assert (pct_raw, pct_s10, pct_s1000, pct_pauli, n_pauli) == (55.0, 92.0, 100.0, 100.0, 15)

OUT = R / 'public' / 'anim' / 'quantum-machine-learning'
dims = {}


def scene_two_qubit_feature_comparison():
    sc = Scene(bi('A quantum score a laptop can match',
                  '量子线路的高分，电脑也能做到'), h=292)

    x0, bw = 152.0, 168.0

    def W_p(pct):
        return bw * (pct / 100.0)

    # Bottom percentage scale (0%, 50%, 100%) + 50% random-guess line
    sc.line('ax-x', x0, 192, x0 + bw, 192, color=GREY, sw=1.4, o=0)
    for tv in (t0, t50, t100):
        tx = x0 + W_p(tv)
        sc.line(f'tk-{tv}', tx, 192, tx, 198, color=GREY, sw=1.3, o=0)
        sc.text(f'tl-{tv}', tx, 214, f'{tv}%', size=13, color=GREY, o=0)
    sc.text('ax-lbl', 76, 214, bi('Test accuracy', '测试准确率'), size=13, color=GREY, o=0)
    sc.line('ch-ln', x0 + W_p(chance_pct), 28, x0 + W_p(chance_pct), 192,
            color=DIM, sw=1.3, dash='3 3', o=0)

    # Row 1 (y=46): Classical linear model on raw (x1, x2) -> 55.0%
    sc.text('r1-l', 142, 60, bi('Raw inputs', '原始坐标线性'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('r1-bg', x0, 46, bw, 20, fill='#172136', rx=4, o=0)
    sc.rect('r1-b', x0, 46, W_p(pct_raw), 20, fill=RED, rx=4, o=0)
    sc.text('r1-v', x0 + bw + 8, 61, f'{pct_raw:.1f}%',
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Row 2 (y=98): Simulated 2-qubit variational circuit (10 shots 92.0% -> 1000 shots 100.0%)
    sc.text('r2-l', 142, 112, bi('Circuit, 10 shots', '线路（10 次采样）'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('r2-bg', x0, 98, bw, 20, fill='#172136', rx=4, o=0)
    sc.rect('r2-b', x0, 98, W_p(pct_s10), 20, fill=BLUE, rx=4, o=0)
    sc.text('r2-v', x0 + bw + 8, 113, f'{pct_s10:.1f}%',
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Row 3 (y=150): Classical linear model on the 15 Pauli feature expectations -> 100.0%
    sc.text('r3-l', 142, 164, bi(f'Laptop, {n_pauli} numbers', f'电脑算 {n_pauli} 个数'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('r3-bg', x0, 150, bw, 20, fill='#172136', rx=4, o=0)
    sc.rect('r3-b', x0, 150, W_p(pct_pauli), 20, fill=TEAL, rx=4, o=0)
    sc.text('r3-v', x0 + bw + 8, 165, f'✓ {pct_pauli:.0f}%',
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 236, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 259,
            bi('Built to suit the circuit: no speedup shown',
               '数据为线路量身定做：没有显示出加速'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Raw coordinates score 55.0%, near 50% guessing
    s1 = {'ax-x': {'o': 1}, 'ax-lbl': {'o': 1}, 'ch-ln': {'o': 1},
          'r1-l': {'o': 1, 'fill': YELLOW}, 'r1-bg': {'o': 1},
          'r1-b': {'o': 1, 'fill': YELLOW}, 'r1-v': {'o': 1, 'fill': YELLOW}}
    for tv in (t0, t50, t100):
        s1[f'tk-{tv}'] = {'o': 1}
        s1[f'tl-{tv}'] = {'o': 1}
    sc.change(bi(f'Synthetic data, simulated on a laptop with 2 qubits (quantum bits). A basic classifier on the raw inputs scores only {pct_raw:.1f}%, near chance.',
                 f'合成数据，在电脑上模拟 2 个量子比特。直接用原始输入的基础分类器，测试准确率只有 {pct_raw:.1f}%，接近瞎猜。'), s1)

    # Step 2: Simulated 2-qubit circuit with 10 shots reaches 92.0% (shot noise)
    sc.change(bi(f'Now send each point through the simulated circuit first. With just {n_shots_lo} measurements (shots) per point, it scores {pct_s10:.1f}% on average.',
                 f'现在先让每个点通过模拟的量子线路。每个点只测 {n_shots_lo} 次（采样），平均准确率为 {pct_s10:.1f}%。'), {
        'r1-l': {'fill': GREY}, 'r1-b': {'fill': RED}, 'r1-v': {'fill': RED},
        'r2-l': {'o': 1, 'fill': YELLOW}, 'r2-bg': {'o': 1},
        'r2-b': {'o': 1, 'fill': YELLOW}, 'r2-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Raising simulated shots to 1000 reaches 100%
    sc.change(bi(f'With {n_shots_hi} measurements per point the noise averages out, and the circuit scores {pct_s1000:.0f}% on the test points.',
                 f'每个点测 {n_shots_hi} 次，噪声被平均掉，线路在测试点上的准确率达到 {pct_s1000:.0f}%。'), {
        'r2-l': {'text': bi(f'Circuit, {n_shots_hi} shots', f'线路（{n_shots_hi} 次采样）'), 'fill': YELLOW},
        'r2-b': {'width': W_p(pct_s1000), 'fill': YELLOW},
        'r2-v': {'text': f'✓ {pct_s1000:.0f}%', 'fill': YELLOW},
    })

    # Step 4: Classical linear model on the 15 feature-state coordinates computed on a laptop ALSO hits 100%!
    sc.change(bi(f'But a basic classifier fed {n_pauli} numbers worked out exactly on a laptop from the same circuit state also scores {pct_pauli:.0f}%.',
                 f'但把同一线路状态在电脑上精确算出的 {n_pauli} 个数交给基础分类器，准确率同样是 {pct_pauli:.0f}%。'), {
        'r2-l': {'fill': GREY}, 'r2-b': {'fill': BLUE}, 'r2-v': {'fill': BLUE},
        'r3-l': {'o': 1, 'fill': YELLOW}, 'r3-bg': {'o': 1},
        'r3-b': {'o': 1, 'fill': YELLOW}, 'r3-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy, the data were built to suit the circuit, and a laptop matched it. So the score shows no quantum speedup.',
                 '在这个玩具例子里，数据是为这条线路量身定做的，而电脑也能做到同样的准确率。所以这个分数并不显示量子加速。'), {
        'r3-l': {'fill': GREY}, 'r3-b': {'fill': TEAL}, 'r3-v': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['two-qubit-feature-comparison'] = scene_two_qubit_feature_comparison().write(
    OUT, 'two-qubit-feature-comparison'
)
print(json.dumps(dims))
