import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('clustering-self-supervision')
PROTOTYPES = ns['PROTOTYPES']
views = ns['views']
assignments = ns['assignments']
targets = ns['targets']
objective = ns['objective']
initial = ns['initial']
train = ns['train']

x_a, x_b = views()
n_items = len(x_a)
n_proto = len(PROTOTYPES)

w0 = initial()
h0 = np.tanh(x_a @ w0)
q0 = targets(w0)[0]

n_steps = 150
w_end, loss0, loss_end = train(n_steps)
h_end = np.tanh(x_a @ w_end)
q_end = targets(w_end)[0]
mass_end = q_end.sum(axis=0)
hard_end = np.bincount(q_end.argmax(axis=1), minlength=n_proto)

biased_scores = np.tile([2.0, 0.0, 0.0], (n_items, 1))
naive_counts = np.bincount(biased_scores.argmax(axis=1), minlength=n_proto)
bal_biased = assignments(biased_scores)
bal_share = float(bal_biased[0, 0])
bal_mass = bal_biased.sum(axis=0)

z_zero = np.zeros((2, 2))
z_loss, z_grad = objective(z_zero, targets(z_zero))
z_gnorm = float(np.linalg.norm(z_grad))
target_mass = float(n_items / n_proto)

OUT = R / 'public' / 'anim' / 'clustering-self-supervision'


def scene_balanced_swapped_clusters():
    sc = Scene(bi('Balanced cluster totals vs true separation',
                  '平衡的聚类总量与真正的样本区分'), h=256)

    cx, cy, rad = 98, 124, 54
    bx, bscale, bh = 206, 26.0, 20
    bys = [62, 98, 134]
    tx2 = bx + bscale * target_mass

    def px(v):
        return cx + rad * float(v[0])

    def py(v):
        return cy - rad * float(v[1])

    # All rects first
    for k in range(n_proto):
        sc.rect(f'bg-{k}', bx, bys[k], bscale * 6.2, bh, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
    for k in range(n_proto):
        sc.rect(f'bar-{k}', bx, bys[k], bscale * float(mass_end[k]), bh, fill=TEAL, rx=4, o=0)

    # Unit circle & 3 fixed prototypes (hollow rings on unit circle)
    sc.circle('ring', cx, cy, rad, fill='none', stroke=DIM, sw=1.5, o=0)
    sc.line('ax-h', cx - rad, cy, cx + rad, cy, stroke=DIM, width=1, o=0)
    sc.line('ax-v', cx, cy - rad, cx, cy + rad, stroke=DIM, width=1, o=0)

    p_cols = (BLUE, TEAL, PURPLE)
    for k in range(n_proto):
        sc.circle(f'pr-{k}', px(PROTOTYPES[k]), py(PROTOTYPES[k]), 6.2,
                  fill=BG, stroke=p_cols[k], sw=2.2, o=0)

    for i in range(n_items):
        grp = i // 2
        sc.circle(f'pt-{i}', px(h0[i]), py(h0[i]), 3.8, fill=p_cols[grp], o=0)

    # Target mass = 2.0 dashed vertical line across the 3 prototype bars
    sc.line('mline', tx2, 52, tx2, 162, stroke=GREY, width=1.5, dash='4 3', o=0)

    # 6 short labels total, strictly clear of left circle [64..184] and bar rects
    sc.text('l-hdr', cx, 32, bi('3 prototypes, 6 items', '3 个原型，6 个样本'), size=13, fill=GREY, weight=600, o=0)
    sc.text('r-hdr', 292, 32, bi('Total per prototype', '各原型分配总量'), size=14, fill=GREY, weight=600, o=0)
    sc.text('m-lbl', tx2, 178, bi(f'even = {target_mass:.0f}', f'均分 = {target_mass:.0f}'), size=13, fill=GREY, weight=600, o=0)
    sc.text('loss-t', 292, 206, bi(f'swapped loss {loss0:.3f}', f'交换损失 {loss0:.3f}'), size=14, fill=WHITE, weight=700, o=0)
    sc.text('l-sub', cx, 206, bi(f'groups: {int(hard_end[0])}, {int(hard_end[1])}, {int(hard_end[2])} ✓',
                                 f'分组：{int(hard_end[0])}, {int(hard_end[1])}, {int(hard_end[2])} ✓'),
            size=13, fill=TEAL, weight=600, o=0)
    sc.text('bot', 200, 238,
            bi(f'identical rows still sum to {target_mass:.0f} each ({bal_share:.2f} share) ✗',
               f'全同分数配平后总量也各为 {target_mass:.0f}（每类 {bal_share:.2f}）✗'),
            size=13, fill=RED, weight=600, o=0)

    # Step 1: 6 items and 3 fixed prototypes on unit circle; initial swapped loss 0.915
    s1 = {
        'ring': {'o': 1}, 'ax-h': {'o': 1}, 'ax-v': {'o': 1},
        'l-hdr': {'o': 1}, 'loss-t': {'o': 1, 'fill': YELLOW},
    }
    for k in range(n_proto):
        s1[f'pr-{k}'] = {'o': 1}
    for i in range(n_items):
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Place {n_proto} fixed prototypes on the circle. The {n_items} items start crowded near the middle, with swapped loss {loss0:.3f}.',
                 f'圆周上放 {n_proto} 个固定原型；{n_items} 个样本起初挤在中间，交换预测损失为 {loss0:.3f}。'), s1)

    # Step 2: Row-and-column balancing keeps each prototype's soft total at 6 / 3 = 2
    s2 = {
        'loss-t': {'fill': WHITE},
        'r-hdr': {'o': 1, 'fill': YELLOW},
        'mline': {'o': 1}, 'm-lbl': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_items):
        s2[f'pt-{i}'] = {'fill': p_cols[i // 2]}
    for k in range(n_proto):
        s2[f'bg-{k}'] = {'o': 1}
        s2[f'bar-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Row-and-column scaling balances soft assignments so each of the {n_proto} prototypes receives total weight {target_mass:.0f}.',
                 f'行列交替缩放把软分配配平，使 {n_proto} 个原型各自获得总权重 {target_mass:.0f}。'), s2)

    # Step 3: 150 swapped-view updates pull pairs out to the 3 prototypes -> loss 0.144, counts 2, 2, 2
    s3 = {
        'r-hdr': {'fill': GREY}, 'm-lbl': {'fill': GREY},
        'l-sub': {'o': 1, 'fill': YELLOW},
        'loss-t': {'fill': YELLOW, 'text': bi(f'swapped loss {loss_end:.3f} ✓', f'交换损失 {loss_end:.3f} ✓')},
    }
    for k in range(n_proto):
        s3[f'bar-{k}'] = {'fill': TEAL}
    for i in range(n_items):
        s3[f'pt-{i}'] = {'cx': px(h_end[i]), 'cy': py(h_end[i]), 'fill': YELLOW}
    sc.change(bi(f'Over {n_steps} updates where each view predicts the other\'s group, pairs move to the {n_proto} prototypes and loss drops to {loss_end:.3f}.',
                 f'经 {n_steps} 次跨视图预测更新，成对样本聚向 {n_proto} 个原型，交换损失降至 {loss_end:.3f}。'), s3)

    # Step 4: Biased / collapsed trap — naive [6, 0, 0] vs balanced uniform 0.33 rows (totals still 2, 2, 2!)
    s4 = {
        'l-sub': {'fill': TEAL}, 'loss-t': {'fill': TEAL},
        'bot': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_items):
        s4[f'pt-{i}'] = {'fill': p_cols[i // 2]}
    for k in range(n_proto):
        s4[f'bar-{k}'] = {'fill': YELLOW}
    sc.change(bi(f'Caution: even if every item gives identical scores, balancing still reports {target_mass:.0f} per group ({bal_share:.2f} each) with no separation.',
                 f'注意：就算所有样本分数完全相同，配平后每组总量也仍是 {target_mass:.0f}（各给 {bal_share:.2f}），毫无区分度。'), s4)

    # Step 5: Takeaway
    sc.change(bi('Balancing stops one cluster from swallowing everything, yet equal group totals alone never prove items are separated.',
                 '分配平衡能防止单个聚类吞掉全部样本，但仅凭各组总量相等并不能证明样本已被真正区分。'), {
        'bar-0': {'fill': TEAL}, 'bar-1': {'fill': TEAL}, 'bar-2': {'fill': TEAL},
        'bot': {'fill': RED},
    })

    return sc


dims = {'balanced-swapped-assignments': scene_balanced_swapped_clusters().write(OUT, 'balanced-swapped-assignments')}
print(json.dumps(dims))
