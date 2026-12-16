import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('mcmc')
F = ns['F']
metropolis_matrix = ns['metropolis_matrix']
sample_mh = ns['sample_mh']

w = [1, 2, 4]
q = [[F(1, 2), F(1, 3), F(1, 6)] for _ in w]
p_mat = metropolis_matrix(w, q)
pi = [F(x, sum(w)) for x in w]
n_steps = 12000
n_burn = 1000
counts, changes = sample_mh(w, q, steps=n_steps, burn=n_burn)
freqs = [c / sum(counts) for c in counts]
repeats = sum(counts) - changes

# Wrong invariant distribution when Hastings ratio is omitted: proportional to w_i * q_i
wq = [F(wi) * qi for wi, qi in zip(w, q[0])]
pi_wrong = [x / sum(wq, F(0)) for x in wq]

OUT = R / 'public' / 'anim' / 'mcmc'
dims = {}


def scene_detailed_balance_and_hastings_ratio():
    sc = Scene(bi('Balancing proposals to hit target shares',
                  '校正提议偏向才能采样出目标比例'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=136,
              xlim=(-0.6, 2.6), ylim=(0, 0.72),
              xticks=[], yticks=[0, 0.2, 0.4, 0.6],
              xlabel=bi('state', '状态'), ylabel=bi('share', '占比'), shown=False)

    for i in range(3):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, f'{i}', size=13, color=GREY, o=0)

        # Target pi (left), MH sample freq (middle), Wrong no-proposal-fix (right)
        y_t = ax.Y(float(pi[i]))
        sc.rect(f'bt-{i}', cx - 33, y_t, 20, ax.Y(0) - y_t,
                fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'lt-{i}', cx - 23, y_t - 6, f'{pi[i]}', size=13, color=BLUE, weight=700, o=0)

        y_f = ax.Y(freqs[i])
        sc.rect(f'bf-{i}', cx - 10, y_f, 20, ax.Y(0) - y_f,
                fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.2, rx=2, o=0)

        y_w = ax.Y(float(pi_wrong[i]))
        sc.rect(f'bw-{i}', cx + 13, y_w, 20, ax.Y(0) - y_w,
                fill=RED, fill_opacity=0.72, stroke=RED, sw=1.2, rx=2, o=0)
        sc.text(f'lw-{i}', cx + 23, y_w - 6, f'{pi_wrong[i]}', size=13, color=RED, weight=700, o=0)

    # Legend placed cleanly above axes
    sc.rect('lg1', 52, 25, 10, 10, fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 66, 34, bi('target', '目标比例'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 140, 25, 10, 10, fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 154, 34, bi('sampler run', '实际采样'), size=13, color=TEAL, anchor='start', o=0)
    sc.rect('lg3', 236, 25, 10, 10, fill=RED, fill_opacity=0.72, stroke=RED, sw=1.1, rx=2, o=0)
    sc.text('lg3t', 250, 34, bi('no proposal fix', '漏掉提议比'), size=13, color=RED, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 257,
            bi(f'Two-way flow match: ({pi[2]})({p_mat[2][0]}) = ({pi[0]})({p_mat[0][2]})',
               f'双向流量相等：({pi[2]})({p_mat[2][0]}) = ({pi[0]})({p_mat[0][2]})'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Flow balance still needs connected moves',
               '流量平衡之外，还须保证状态之间能走通'),
            size=13, color=YELLOW, weight=700, o=0)

    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bt-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Three made-up states have target shares {pi[0]}, {pi[1]}, and {pi[2]}; a valid sampler must still visit the smaller-weight states in proportion.',
                 f'三个虚构状态的目标占比分别为 {pi[0]}、{pi[1]} 与 {pi[2]}；合格的采样器必须按比例访问权重较小的状态。'), s1)

    s2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1},
          'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'bt-{i}'] = {'stroke': BLUE}
        s2[f'lt-{i}'] = {'fill': BLUE}
        s2[f'bf-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Our proposal favors state 0, so the accept rule adds a reverse-proposal correction. Flows balance and {n_steps} steps land near the target.',
                 f'提议本身偏向状态 0，所以接受规则要加上反向提议比的修正。双向流量配平后，{n_steps} 步的频率接近目标。'), s2)

    s3 = {'lg3': {'o': 1}, 'lg3t': {'o': 1}, 'bar': {'stroke': DIM}, 'bt': {'fill': GREY}}
    for i in range(3):
        s3[f'bf-{i}'] = {'stroke': TEAL}
        s3[f'bw-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'lw-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Dropping that proposal-ratio fix tilts the chain’s steady split to ({pi_wrong[0]}, {pi_wrong[1]}, {pi_wrong[2]}), over-visiting the over-proposed states.',
                 f'若漏掉提议比修正，链的稳定比例会偏到 ({pi_wrong[0]}, {pi_wrong[1]}, {pi_wrong[2]})，过度访问被频繁提议的状态。'), s3)

    s4 = {'bt': {'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW}, 'bar': {'stroke': YELLOW}}
    for i in range(3):
        s4[f'bw-{i}'] = {'stroke': RED}
        s4[f'lw-{i}'] = {'fill': RED}
    sc.change(bi('In this small example, a longer run cannot repair the missing ratio. Balanced flows alone do not prove every state can be reached.',
                 '在这个小例子里，多跑也补不回漏掉的提议比。光有平衡的双向流量，也不能保证每个状态都走得到。'), s4)

    return sc


def scene_correlated_samples_and_diagnostics():
    sc = Scene(bi('Repeated stays link consecutive draws',
                  '保留原地停留使相邻样本彼此相关'), h=308)

    rows = [
        ('tr', 48, bi(f'{n_steps} steps', f'{n_steps} 步'),
         bi(f'{changes} moves', f'{changes} 次换状态'),
         bi(f'{repeats} repeats kept', f'{repeats} 次原地保留'),
         TEAL),
        ('st', 104, bi('Stay chance', '原地停留率'),
         bi(f'0: {p_mat[0][0]},  1: {p_mat[1][1]}', f'状态 0: {p_mat[0][0]}, 1: {p_mat[1][1]}'),
         bi(f'state 2: {p_mat[2][2]}', f'状态 2: {p_mat[2][2]}'),
         BLUE),
        ('va', 160, bi('Error spread', '误差波动'),
         bi('draws stay linked', '相邻样本彼此相关'),
         bi('error is wider', '不能套独立误差式'),
         RED),
    ]

    for key, y0, tag, c1, c2, col in rows:
        cy = y0 + 23
        sc.rect(f'box-{key}', 16, y0, 368, 46, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
        sc.text(f't-{key}', 58, cy + 5, tag, size=13, color=col, weight=700, o=0)
        sc.text(f'c1-{key}', 178, cy + 5, c1, size=13, color=WHITE, weight=700, o=0)
        sc.text(f'c2-{key}', 310, cy + 5, c2, size=13, color=col, weight=700, o=0)

    sc.rect('bar', 16, 224, 368, 56, fill='#172136', stroke=YELLOW, sw=1.3, rx=8, o=0)
    sc.text('bt1', 200, 246,
            bi('Checks spot trouble, not full convergence',
               '诊断能发现问题，却不是充分混合的普遍证明'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 268,
            bi('Warm-up or thinning cannot guarantee mix',
               '预热或隔步抽样都不能保证已经充分混合'),
            size=13, color=GREY, o=0)

    def show_row(key, col, hl=True):
        st = YELLOW if hl else col
        return {
            f'box-{key}': {'o': 1, 'stroke': YELLOW if hl else DIM},
            f't-{key}': {'o': 1, 'fill': st},
            f'c1-{key}': {'o': 1, 'fill': YELLOW if hl else WHITE},
            f'c2-{key}': {'o': 1, 'fill': st},
        }

    sc.change(bi(f'In this simulated run, {n_steps} steps are kept after a warm-up. Only {changes} switch state; {repeats} stay put and are kept too.',
                 f'在这次模拟运行中，预热之后保留了 {n_steps} 步。只有 {changes} 步换了状态，另外 {repeats} 步原地不动，也都保留。'),
              show_row('tr', TEAL, hl=True))

    s2 = show_row('tr', TEAL, hl=False)
    s2.update(show_row('st', BLUE, hl=True))
    sc.change(bi(f'Because states often stay put (state 1 with chance {p_mat[1][1]}, state 2 with chance {p_mat[2][2]}), consecutive kept draws are linked, not independent.',
                 f'由于原地停留概率很高（状态 1 为 {p_mat[1][1]}，状态 2 达 {p_mat[2][2]}），前后相邻的保留样本并不独立。'), s2)

    s3 = show_row('st', BLUE, hl=False)
    s3.update(show_row('va', RED, hl=True))
    sc.change(bi('When nearby steps are positively linked, a sample average wiggles more than the independent-sample error formula says.',
                 '相邻步骤正相关时，样本均值的波动会比独立样本的误差公式所说的更大。'), s3)

    s4 = show_row('va', RED, hl=False)
    s4.update({'bar': {'o': 1, 'stroke': YELLOW}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Warm-up, skipping steps or a high accept rate do not prove the chain explored all states fairly. Checks can spot trouble, not prove health.',
                 '预热、隔步保留或高接受率，都不能证明链已公平地走遍所有状态。诊断只能发现问题，不能证明没有问题。'), s4)

    return sc


for name, fn in [('detailed-balance-and-hastings-ratio', scene_detailed_balance_and_hastings_ratio),
                 ('correlated-samples-and-diagnostics', scene_correlated_samples_and_diagnostics)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
