import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('belief-propagation')
belief_propagation = ns['belief_propagation']
exact_reference = ns['exact_reference']

unary = [[1, 2], [1, 1], [1, 1]]
chain = {(0, 1): [[3, 1], [1, 3]], (1, 2): [[2, 1], [1, 2]]}
triangle = {**chain, (0, 2): [[3, 1], [1, 3]]}

b_ch, it_ch, res_ch, _ = belief_propagation(unary, chain)
ex_ch = exact_reference(unary, chain)
err_ch = max(abs(r[1] - float(e[1])) for r, e in zip(b_ch, ex_ch))

b_tr, it_tr, res_tr, _ = belief_propagation(unary, triangle)
ex_tr = exact_reference(unary, triangle)
err_tr = max(abs(r[1] - float(e[1])) for r, e in zip(b_tr, ex_tr))

tr_steps = list(range(1, it_tr + 1))
tr_res = []
tr_err = []
for k in tr_steps:
    bk, _, rk, _ = belief_propagation(unary, triangle, max_steps=k)
    ek = max(abs(r[1] - float(e[1])) for r, e in zip(bk, ex_tr))
    tr_res.append(rk)
    tr_err.append(ek)

OUT = R / 'public' / 'anim' / 'belief-propagation'
dims = {}


def scene_tree_exact_vs_loopy_approx():
    sc = Scene(bi('Exact on a chain, off the mark on a loop',
                  '在直链上算得准，围成环后就有了偏差'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=136,
              xlim=(-0.6, 2.6), ylim=(0.45, 0.78),
              xticks=[], yticks=[0.5, 0.6, 0.7],
              xlabel=bi('variable', '节点变量'), ylabel=bi('chance of 1', '取 1 的概率'), shown=False)

    names = ['A', 'B', 'C']
    for i, nm in enumerate(names):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0.45), cx, ax.Y(0.45) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0.45) + 17, nm, size=13, color=GREY, o=0)

        yc = ax.Y(float(ex_ch[i][1]))
        sc.rect(f'bc-{i}', cx - 22, yc, 44, ax.Y(0.45) - yc,
                fill=TEAL, fill_opacity=0.68, stroke=TEAL, sw=1.3, rx=3, o=0)
        sc.text(f'lc-{i}', cx, yc - 6, f'{ex_ch[i][1]}', size=13, color=TEAL, weight=700, o=0)

        yt_ex = ax.Y(float(ex_tr[i][1]))
        yt_bp = ax.Y(b_tr[i][1])
        sc.rect(f'bte-{i}', cx - 28, yt_ex, 24, ax.Y(0.45) - yt_ex,
                fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.3, rx=3, o=0)
        sc.text(f'lte-{i}', cx - 20, yt_ex - 6, f'{ex_tr[i][1]}', size=13, color=BLUE, weight=700, o=0)

        sc.rect(f'btb-{i}', cx + 4, yt_bp, 24, ax.Y(0.45) - yt_bp,
                fill=RED, fill_opacity=0.72, stroke=RED, sw=1.3, rx=3, o=0)
        sc.text(f'ltb-{i}', cx + 22, yt_bp - 6, f'{b_tr[i][1]:.3f}', size=13, color=RED, weight=700, o=0)

    # Legend cleanly to the right of ylabel
    sc.rect('lg1', 126, 41, 10, 10, fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 140, 50, bi('true answer', '精确概率'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 246, 41, 10, 10, fill=RED, fill_opacity=0.72, stroke=RED, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 260, 50, bi('loop messages', '环上消息结果'), size=13, color=RED, anchor='start', o=0)

    sc.rect('bar', 12, 244, 376, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 20 + 5,
            bi(f'Loop gap = {err_tr:.4f}; message passing on loops can miss',
               f'环上最大偏差 = {err_tr:.4f}；有环图上传消息只是近似且未必收敛'),
            size=13, color=YELLOW, weight=700, o=0)

    s1 = ax.show(1)
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bc-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lc-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'On a small three-node chain A—B—C (no loops), passing neighbor messages finishes in {it_ch} rounds with exact answers and {err_ch:.0f} error.',
                 f'在没有环的三节点直链 A—B—C 小例子上，邻居间传消息 {it_ch} 轮就得出精确概率，误差为 {err_ch:.0f}。'), s1)

    s2 = {'lg1': {'o': 1}, 'lg1t': {'o': 1}}
    for i in range(3):
        s2[f'bc-{i}'] = {'o': 0}
        s2[f'lc-{i}'] = {'o': 0}
        s2[f'bte-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'lte-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Closing the chain with an A—C link creates a triangle loop, where the true probabilities are {ex_tr[0][1]}, {ex_tr[1][1]}, and {ex_tr[2][1]}.',
                 f'加上连接 A 和 C 的边围成三角形环后，逐一穷举算出的真实概率是 {ex_tr[0][1]}、{ex_tr[1][1]} 和 {ex_tr[2][1]}。'), s2)

    s3 = {'lg2': {'o': 1}, 'lg2t': {'o': 1}}
    for i in range(3):
        s3[f'bte-{i}'] = {'stroke': BLUE}
        s3[f'lte-{i}'] = {'fill': BLUE}
        s3[f'btb-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'ltb-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Running the same local message rule around the triangle settles at {b_tr[0][1]:.3f}, {b_tr[1][1]:.3f}, and {b_tr[2][1]:.3f}—too high on all three nodes.',
                 f'在三角形环上照跑同样的局部传消息规则，结果停在 {b_tr[0][1]:.3f}、{b_tr[1][1]:.3f} 和 {b_tr[2][1]:.3f}，三个点全都偏高。'), s3)

    s4 = {'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(3):
        s4[f'btb-{i}'] = {'stroke': RED}
        s4[f'ltb-{i}'] = {'fill': RED}
    sc.change(bi(f'Messages travel around the loop and echo old clues back, leaving a {err_tr:.4f} gap here; on general loops, messages may not even settle.',
                 f'消息绕环一圈会把旧线索当新证据传回来，在这里留下 {err_tr:.4f} 的偏差；一般有环图上甚至可能无法停稳。'), s4)

    return sc


def scene_residual_vs_marginal_error():
    sc = Scene(bi('Steady messages can still miss the answer',
                  '消息不再变化，答案仍可能有偏差'), h=308)

    ax = Axes(sc, 'ax', x=52, y=50, w=326, h=144,
              xlim=(0, 31), ylim=(-13.5, 0.5),
              xticks=[0, 10, 20, 30], yticks=[-12, -8, -4, 0],
              xlabel=bi('update round', '同步更新轮次'),
              ylabel=bi('log₁₀ scale', '对数尺度 log₁₀'), shown=False)

    y_tol = ax.Y(-12.0)
    sc.line('tol', ax.X(0), y_tol, ax.X(31), y_tol, color=GREY, sw=1.2, dash='4 3', o=0)
    sc.text('tol-l', ax.X(8.0), y_tol - 7, bi('stop line 10⁻¹²', '停止线 10⁻¹²'), size=13, color=GREY, o=0)

    pts_res = [(ax.X(t), ax.Y(math.log10(max(r, 1e-14)))) for t, r in zip(tr_steps, tr_res)]
    pts_err = [(ax.X(t), ax.Y(math.log10(max(e, 1e-14)))) for t, e in zip(tr_steps, tr_err)]

    sc.polyline('c-res', pts_res, color=BLUE, sw=2.2, o=0)
    sc.polyline('c-err', pts_err, color=RED, sw=2.2, o=0)

    sc.circle('d-res', pts_res[-1][0], pts_res[-1][1], r=4.2, fill=BLUE, stroke=BLUE, o=0)
    sc.circle('d-err', pts_err[-1][0], pts_err[-1][1], r=4.2, fill=RED, stroke=RED, o=0)

    # Clear-space labels with short leader lines
    ex_pt = pts_err[20]  # t=21
    sc.line('ld-err', ex_pt[0], ex_pt[1] + 2, ax.X(22.5), ax.Y(-3.3), color=RED, sw=1.1, o=0)
    sc.text('l-err', ax.X(22.5), ax.Y(-4.7), bi(f'answer gap ≈ {err_tr:.4f}', f'真实偏差 ≈ {err_tr:.4f}'),
            size=13, color=RED, weight=700, o=0)

    rx_pt = pts_res[14]  # t=15
    sc.line('ld-res', rx_pt[0] - 2, rx_pt[1] + 2, ax.X(11.5), ax.Y(-8.0), color=BLUE, sw=1.1, o=0)
    sc.text('l-res', ax.X(9.5), ax.Y(-9.3), bi('message change', '消息变化量'),
            size=13, color=BLUE, weight=700, o=0)

    sc.rect('bar', 12, 246, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Round {it_tr}: change ≤ 10⁻¹², yet answer gap = {err_tr:.4f}',
               f'第 {it_tr} 轮：消息变化 ≤ 10⁻¹²，但真实偏差仍为 {err_tr:.4f}'),
            size=13, color=YELLOW, weight=700, o=0)

    s1 = ax.show(1)
    s1.update({'tol': {'o': 1}, 'tol-l': {'o': 1},
               'c-res': {'o': 1, 'stroke': YELLOW},
               'ld-res': {'o': 1, 'stroke': YELLOW},
               'l-res': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Across {it_tr} rounds on the triangle, the step-to-step change in messages shrinks steadily downward.',
                 f'在三角形环上的 {it_tr} 轮同步更新里，前后两轮之间的消息变化量一直平稳下降。'), s1)

    sc.change(bi(f'At round {it_tr}, message change drops below the 10⁻¹² stop line, so the program reports that updates have settled.',
                 f'到第 {it_tr} 轮时，消息变化量降到了 10⁻¹² 停止线以下，程序报告消息已经稳定停止。'), {
        'c-res': {'stroke': BLUE}, 'ld-res': {'stroke': BLUE}, 'l-res': {'fill': BLUE},
        'd-res': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
    })

    sc.change(bi(f'Compare with the true probabilities, though, and the red error curve flattens out early near {err_tr:.4f} instead of shrinking.',
                 f'但拿它和真实概率一比就会发现，红色的真实偏差早就停在 {err_tr:.4f} 附近，并没有跟着缩小。'), {
        'd-res': {'fill': BLUE, 'stroke': BLUE},
        'c-err': {'o': 1, 'stroke': YELLOW},
        'd-err': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'ld-err': {'o': 1, 'stroke': YELLOW},
        'l-err': {'o': 1, 'fill': YELLOW},
    })

    sc.change(bi('Stopping only means the messages stopped shifting—on a graph with loops, a quiet fixed point is no guarantee of the right probabilities.',
                 '触发停止线只说明消息不再继续变动；在有环图上，消息停稳并不保证算出了准确的概率。'), {
        'c-err': {'stroke': RED}, 'd-err': {'fill': RED, 'stroke': RED},
        'ld-err': {'stroke': RED}, 'l-err': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('tree-exact-vs-loopy-approx', scene_tree_exact_vs_loopy_approx),
                 ('residual-vs-marginal-error', scene_residual_vs_marginal_error)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
