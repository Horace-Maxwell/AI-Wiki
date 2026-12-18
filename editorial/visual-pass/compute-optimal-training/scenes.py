import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('compute-optimal-training')
info = ns['demo']()
loss_fn = ns['loss']
A_COEF, B_COEF = ns['A'], ns['B']
BUDGET = info['budget']
S_PROD = BUDGET / 6.0

n_small = info['curve'][0]['n']
d_small = info['curve'][0]['d']
l_small = info['curve'][0]['loss']

n_large = info['curve'][-1]['n']
d_large = info['curve'][-1]['d']
l_large = info['curve'][-1]['loss']

n_opt = info['unconstrained']['n']
d_opt = info['unconstrained']['d']
l_opt = info['unconstrained']['loss']

n_cap = info['memory_cap']['n']
d_cap = info['memory_cap']['d']
l_cap = info['memory_cap']['loss']

OUT = R / 'public' / 'anim' / 'compute-optimal-training'
dims = {}


def penalties(n):
    d = S_PROD / n
    return A_COEF / (n ** 0.5), B_COEF / (d ** 0.5)


def scene_budget_allocation():
    sc = Scene(bi('Splitting a fixed budget between size and data',
                  '把固定预算分给模型规模与训练数据'), h=296)

    p_m_small, p_d_small = penalties(n_small)
    p_m_large, p_d_large = penalties(n_large)
    p_m_opt, p_d_opt = penalties(n_opt)
    p_m_cap, p_d_cap = penalties(n_cap)

    ax = Axes(sc, 'ax', x=48, y=34, w=196, h=190,
              xlim=(0, 170), ylim=(2.0, 2.8),
              xticks=[0, 50, 100, 150], yticks=[2.0, 2.4, 2.8],
              xlabel=bi('model size', '模型规模'),
              ylabel=bi('total loss', '总损失'), shown=False)

    # Fixed-budget loss curve for N from 7 to 166
    ns_grid = [7 + i * 3.0 for i in range(54)]
    ls_grid = [loss_fn(nv, S_PROD / nv) for nv in ns_grid]
    sc.polyline('curve', ax.pts(ns_grid, ls_grid), stroke=BLUE, width=2.4, o=0)

    # Cap line at N = 20
    sc.line('cap-line', ax.X(n_cap), ax.Y(2.0), ax.X(n_cap), ax.Y(2.76),
            stroke=RED, width=1.6, dash='4 3', o=0)
    sc.text('cap-lbl', ax.X(n_cap) + 6, ax.Y(2.73),
            bi(f'cap ≤ {int(n_cap)}', f'上限 ≤ {int(n_cap)}'),
            size=13, fill=RED, anchor='start', weight=700, o=0)

    # Optimal marker (reference ghost once moved past step 3)
    sc.circle('opt-ghost', ax.X(n_opt), ax.Y(l_opt), 4.5, fill='none', stroke=TEAL, sw=1.6, o=0)

    # Moving dot and value callout
    sc.circle('dot', ax.X(n_small), ax.Y(l_small), 6.5, fill=YELLOW, o=0)
    sc.text('dlbl', ax.X(n_small) + 10, ax.Y(l_small) - 10,
            f'{l_small:.2f}', size=13, fill=YELLOW, anchor='start', weight=700, o=0)

    # Right panel: two penalty bars (model gap vs data gap)
    sc.text('phdr', 326, 30, bi('Two loss gaps', '两项剩余损失'), size=13, fill=GREY, weight=700, o=0)
    yb, h_scale = 224, 125.0  # 1.0 unit = 125 px (max 1.26 -> 158 px, top at 66)
    sc.line('pbase', 268, yb, 384, yb, stroke=GREY, width=1.5, o=0)

    c1, c2, bw = 298, 356, 34
    hm0, hd0 = p_m_small * h_scale, p_d_small * h_scale
    sc.rect('bm', c1 - bw / 2, yb - hm0, bw, hm0, fill=PURPLE, rx=4, o=0)
    sc.text('vm', c1, yb - hm0 - 8, f'{p_m_small:.2f}', size=13, fill=PURPLE, weight=700, o=0)
    sc.text('lm', c1, yb + 19, bi('size', '规模项'), size=13, fill=GREY, o=0)

    sc.rect('bd', c2 - bw / 2, yb - hd0, bw, hd0, fill=TEAL, rx=4, o=0)
    sc.text('vd', c2, yb - hd0 - 8, f'{p_d_small:.2f}', size=13, fill=TEAL, weight=700, o=0)
    sc.text('ld', c2, yb + 19, bi('data', '数据项'), size=13, fill=GREY, o=0)

    sc.text('pair', 326, 274,
            bi(f'size {int(n_small)}, data {int(d_small)}', f'规模 {int(n_small)}，数据 {int(d_small)}'),
            size=13, fill=WHITE, weight=600, o=0)

    # Step 1: Tiny model N=10, D=1000 -> loss 2.55
    s1 = ax.show(1)
    s1.update({
        'dot': {'o': 1, 'fill': YELLOW},
        'dlbl': {'o': 1, 'fill': YELLOW},
        'phdr': {'o': 1}, 'pbase': {'o': 1},
        'bm': {'o': 1, 'fill': YELLOW}, 'vm': {'o': 1, 'fill': YELLOW}, 'lm': {'o': 1},
        'bd': {'o': 1}, 'vd': {'o': 1}, 'ld': {'o': 1},
        'pair': {'o': 1},
    })
    sc.change(bi(f'In this made-up example with a fixed budget, size {int(n_small)} leaves plenty of data ({int(d_small)}), yet total loss starts high at {l_small:.2f}.',
                 f'在这个固定预算的虚构例子里，模型规模取 {int(n_small)} 时数据充裕（{int(d_small)}），但总损失高达 {l_small:.2f}。'), s1)

    # Step 2: Huge model N=160, D=62.5 -> loss 2.45
    hm2, hd2 = p_m_large * h_scale, p_d_large * h_scale
    sc.change(bi(f'Buying a huge model of size {int(n_large)} starves training data down to {d_large:.1f}, keeping total loss high at {l_large:.2f}.',
                 f'若一味买规模 {int(n_large)} 的大模型，训练数据缩水到 {d_large:.1f}，总损失仍高达 {l_large:.2f}。'), {
        'curve': {'o': 1},
        'dot': {'cx': ax.X(n_large), 'cy': ax.Y(l_large), 'fill': YELLOW},
        'dlbl': {'x': ax.X(n_large) - 8, 'y': ax.Y(l_large) - 12, 'text': f'{l_large:.2f}', 'anchor': 'end', 'fill': YELLOW},
        'bm': {'y': yb - hm2, 'height': hm2, 'fill': PURPLE},
        'vm': {'y': yb - hm2 - 8, 'text': f'{p_m_large:.2f}', 'fill': PURPLE},
        'bd': {'y': yb - hd2, 'height': hd2, 'fill': YELLOW},
        'vd': {'y': yb - hd2 - 8, 'text': f'{p_d_large:.2f}', 'fill': YELLOW},
        'pair': {'text': bi(f'size {int(n_large)}, data {d_large:.1f}', f'规模 {int(n_large)}，数据 {d_large:.1f}')},
    })

    # Step 3: Valley bottom N=44.44, D=225 -> both gaps 0.60, loss 2.20
    hm3, hd3 = p_m_opt * h_scale, p_d_opt * h_scale
    sc.change(bi(f'At size {n_opt:.2f} and data {int(d_opt)}, both loss gaps balance at {p_m_opt:.2f}, reaching the valley minimum of {l_opt:.2f}.',
                 f'当规模取 {n_opt:.2f}、数据取 {int(d_opt)} 时，两项损失都在 {p_m_opt:.2f} 处持平，总损失降至谷底 {l_opt:.2f}。'), {
        'dot': {'cx': ax.X(n_opt), 'cy': ax.Y(l_opt), 'fill': YELLOW},
        'dlbl': {'x': ax.X(n_opt) + 8, 'y': ax.Y(l_opt) + 18, 'text': f'{l_opt:.2f} ✓', 'anchor': 'start', 'fill': YELLOW},
        'bm': {'y': yb - hm3, 'height': hm3, 'fill': YELLOW},
        'vm': {'y': yb - hm3 - 8, 'text': f'{p_m_opt:.2f}', 'fill': YELLOW},
        'bd': {'y': yb - hd3, 'height': hd3, 'fill': YELLOW},
        'vd': {'y': yb - hd3 - 8, 'text': f'{p_d_opt:.2f}', 'fill': YELLOW},
        'pair': {'text': bi(f'size {n_opt:.1f}, data {int(d_opt)}', f'规模 {n_opt:.1f}，数据 {int(d_opt)}')},
    })

    # Step 4: Memory cap N <= 20 shifts optimum to (20, 500) -> loss 2.30
    hm4, hd4 = p_m_cap * h_scale, p_d_cap * h_scale
    sc.change(bi(f'Capping model size at {int(n_cap)} blocks the valley bottom, shifting the best split to {int(d_cap)} data units with loss {l_cap:.2f}.',
                 f'若规模上限卡在 {int(n_cap)}，无法到达谷底，最优分配退到 {int(d_cap)} 数据单位，损失升为 {l_cap:.2f}。'), {
        'opt-ghost': {'o': 1},
        'cap-line': {'o': 1, 'stroke': YELLOW},
        'cap-lbl': {'o': 1, 'fill': YELLOW},
        'dot': {'cx': ax.X(n_cap), 'cy': ax.Y(l_cap), 'fill': YELLOW},
        'dlbl': {'x': ax.X(n_cap) + 10, 'y': ax.Y(l_cap) - 10, 'text': f'{l_cap:.2f}', 'anchor': 'start', 'fill': YELLOW},
        'bm': {'y': yb - hm4, 'height': hm4, 'fill': PURPLE},
        'vm': {'y': yb - hm4 - 8, 'text': f'{p_m_cap:.2f}', 'fill': PURPLE},
        'bd': {'y': yb - hd4, 'height': hd4, 'fill': TEAL},
        'vd': {'y': yb - hd4 - 8, 'text': f'{p_d_cap:.2f}', 'fill': TEAL},
        'pair': {'text': bi(f'size {int(n_cap)}, data {int(d_cap)}', f'规模 {int(n_cap)}，数据 {int(d_cap)}')},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, a fixed budget needs balanced model size and training data—and caps shift that sweet spot.',
                 '在这个小例子里，固定预算需要平衡模型规模与训练数据，而规模上限会移动最优点。'), {
        'cap-line': {'stroke': RED}, 'cap-lbl': {'fill': RED},
        'dot': {'fill': TEAL}, 'dlbl': {'fill': TEAL},
    })

    return sc


dims['budget-allocation'] = scene_budget_allocation().write(OUT, 'budget-allocation')
print(json.dumps(dims))
