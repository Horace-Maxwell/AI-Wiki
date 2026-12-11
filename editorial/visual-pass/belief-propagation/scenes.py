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
    sc = Scene(bi('BP: exact on tree vs approximate on triangle',
                  '信念传播：树上精确，三角形环上只是近似'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=136,
              xlim=(-0.6, 2.6), ylim=(0.45, 0.78),
              xticks=[], yticks=[0.5, 0.6, 0.7],
              xlabel=bi('variable', '变量'), ylabel='P(X = 1)', shown=False)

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
    sc.rect('lg1', 130, 41, 10, 10, fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 176, 50, bi('exact', '精确边缘'), size=13, color=BLUE, o=0)
    sc.rect('lg2', 236, 41, 10, 10, fill=RED, fill_opacity=0.72, stroke=RED, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 298, 50, bi('loopy BP', '有环 BP 信念'), size=13, color=RED, o=0)

    sc.rect('bar', 16, 244, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 20 + 5,
            bi(f'Loop max error = {err_tr:.4f}; loopy BP may not converge',
               f'环图最大误差 = {err_tr:.4f}；有环 BP 近似且未必收敛'),
            size=13, color=YELLOW, weight=700, o=0)

    s1 = ax.show(1)
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bc-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lc-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'On the 3-node chain (a tree), BP stops in {it_ch} steps with residual {res_ch:.1f} and exact marginals {ex_ch[0][1]}, {ex_ch[1][1]}, {ex_ch[2][1]} (error {err_ch:.3f}).',
                 f'三节点链是树：BP 仅 {it_ch} 轮即达残差 {res_ch:.1f}，得到精确边缘 {ex_ch[0][1]}、{ex_ch[1][1]}、{ex_ch[2][1]}（误差 {err_ch:.3f}）。'), s1)

    s2 = {'lg1': {'o': 1}, 'lg1t': {'o': 1}}
    for i in range(3):
        s2[f'bc-{i}'] = {'o': 0}
        s2[f'lc-{i}'] = {'o': 0}
        s2[f'bte-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'lte-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Adding an AC agreement edge forms a triangle loop; exact enumeration gives P(1) = ({ex_tr[0][1]}, {ex_tr[1][1]}, {ex_tr[2][1]}).',
                 f'加入偏好一致的 AC 边形成三角形环；精确穷举给出 P(1) = ({ex_tr[0][1]}, {ex_tr[1][1]}, {ex_tr[2][1]})。'), s2)

    s3 = {'lg2': {'o': 1}, 'lg2t': {'o': 1}}
    for i in range(3):
        s3[f'bte-{i}'] = {'stroke': BLUE}
        s3[f'lte-{i}'] = {'fill': BLUE}
        s3[f'btb-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'ltb-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Running the same rule on the triangle settles at ({b_tr[0][1]:.3f}, {b_tr[1][1]:.3f}, {b_tr[2][1]:.3f}), overshooting every node.',
                 f'在三角形上运行相同更新规则，信念停在 ({b_tr[0][1]:.3f}, {b_tr[1][1]:.3f}, {b_tr[2][1]:.3f})，三节点全部偏高。'), s3)

    s4 = {'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(3):
        s4[f'btb-{i}'] = {'stroke': RED}
        s4[f'ltb-{i}'] = {'fill': RED}
    sc.change(bi(f'Loopy feedback recycles evidence, leaving max error {err_tr:.4f} even after stopping; on loops BP is an approximation that may not converge.',
                 f'环路反馈让证据循环回流，停止后最大误差仍达 {err_tr:.4f}；有环图上 BP 只是近似，且可能不收敛。'), s4)

    return sc


def scene_residual_vs_marginal_error():
    sc = Scene(bi('Triangle loop: message residual vs true error',
                  '三角形环：消息残差与真实边缘误差'), h=308)

    ax = Axes(sc, 'ax', x=52, y=50, w=326, h=144,
              xlim=(0, 31), ylim=(-13.5, 0.5),
              xticks=[0, 10, 20, 30], yticks=[-12, -8, -4, 0],
              xlabel=bi('synchronous iteration t', '同步迭代轮数 t'),
              ylabel=bi('log₁₀ scale', '对数尺度 log₁₀'), shown=False)

    y_tol = ax.Y(-12.0)
    sc.line('tol', ax.X(0), y_tol, ax.X(31), y_tol, color=GREY, sw=1.2, dash='4 3', o=0)
    sc.text('tol-l', ax.X(6.5), y_tol - 7, 'tol = 10⁻¹²', size=13, color=GREY, o=0)

    pts_res = [(ax.X(t), ax.Y(math.log10(max(r, 1e-14)))) for t, r in zip(tr_steps, tr_res)]
    pts_err = [(ax.X(t), ax.Y(math.log10(max(e, 1e-14)))) for t, e in zip(tr_steps, tr_err)]

    sc.polyline('c-res', pts_res, color=BLUE, sw=2.2, o=0)
    sc.polyline('c-err', pts_err, color=RED, sw=2.2, o=0)

    sc.circle('d-res', pts_res[-1][0], pts_res[-1][1], r=4.2, fill=BLUE, stroke=BLUE, o=0)
    sc.circle('d-err', pts_err[-1][0], pts_err[-1][1], r=4.2, fill=RED, stroke=RED, o=0)

    # Clear-space labels with short leader lines
    ex_pt = pts_err[20]  # t=21
    sc.line('ld-err', ex_pt[0], ex_pt[1] + 2, ax.X(22.5), ax.Y(-3.3), color=RED, sw=1.1, o=0)
    sc.text('l-err', ax.X(22.5), ax.Y(-4.7), bi(f'error ≈ {err_tr:.4f}', f'误差 ≈ {err_tr:.4f}'),
            size=13, color=RED, weight=700, o=0)

    rx_pt = pts_res[14]  # t=15
    sc.line('ld-res', rx_pt[0] - 2, rx_pt[1] + 2, ax.X(11.5), ax.Y(-8.0), color=BLUE, sw=1.1, o=0)
    sc.text('l-res', ax.X(9.5), ax.Y(-9.3), bi('residual r_t', '残差 r_t'),
            size=13, color=BLUE, weight=700, o=0)

    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Step {it_tr}: r = {res_tr:.2e} ≤ 10⁻¹², yet error = {err_tr:.4f}',
               f'第 {it_tr} 轮：r = {res_tr:.2e} ≤ 10⁻¹²，误差仍为 {err_tr:.4f}'),
            size=13, color=YELLOW, weight=700, o=0)

    s1 = ax.show(1)
    s1.update({'tol': {'o': 1}, 'tol-l': {'o': 1},
               'c-res': {'o': 1, 'stroke': YELLOW},
               'ld-res': {'o': 1, 'stroke': YELLOW},
               'l-res': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Across {it_tr} synchronous steps on the triangle, the message residual r_t falls steadily on a log₁₀ scale.',
                 f'在三角形的 {it_tr} 轮同步迭代中，消息残差 r_t 在对数坐标上持续平稳下降。'), s1)

    sc.change(bi(f'By step {it_tr}, r_t reaches {res_tr:.2e} ≤ 10⁻¹², so the stopping flag becomes True.',
                 f'到第 {it_tr} 轮时，r_t 降至 {res_tr:.2e} ≤ 10⁻¹²，停止标志变为 True。'), {
        'c-res': {'stroke': BLUE}, 'ld-res': {'stroke': BLUE}, 'l-res': {'fill': BLUE},
        'd-res': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
    })

    sc.change(bi(f'Yet the true max marginal error against exact enumeration plateaus at {err_tr:.4f} instead of shrinking with r_t.',
                 f'但对照精确穷举的真实最大边缘误差停在 {err_tr:.4f}，并未随残差 r_t 继续缩小。'), {
        'd-res': {'fill': BLUE, 'stroke': BLUE},
        'c-err': {'o': 1, 'stroke': YELLOW},
        'd-err': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'ld-err': {'o': 1, 'stroke': YELLOW},
        'l-err': {'o': 1, 'fill': YELLOW},
    })

    sc.change(bi('The stopping flag only measures message stability—not exactness, uniqueness, or global optimality on a loopy graph.',
                 '停止标志只说明消息趋于稳定，并不认证有环图上的精确性、唯一性或全局最优。'), {
        'c-err': {'stroke': RED}, 'd-err': {'fill': RED, 'stroke': RED},
        'ld-err': {'stroke': RED}, 'l-err': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('tree-exact-vs-loopy-approx', scene_tree_exact_vs_loopy_approx),
                 ('residual-vs-marginal-error', scene_residual_vs_marginal_error)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
