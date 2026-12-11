import sys; from pathlib import Path; R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / 'scripts')); from figkit import *
import contextlib
import io
import json
import re


def load_article_namespace():
    mdx = (R / 'src' / 'content' / 'articles' / 'en' / 'hopfield-networks.mdx').read_text(encoding='utf-8')
    m = re.search(r'```python\n(.*?)```', mdx, re.S)
    assert m, 'Python code block not found in hopfield-networks.mdx'
    ns = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(m.group(1), ns)
    return ns


def build_figures(ns):
    np = ns['np']
    hebb = ns['hebb']
    settle = ns['settle']
    softmax = ns['softmax']
    Xm = ns['Xm']
    q = ns['q']

    # Figure 1: Concept diagram of asynchronous energy-descent recall
    fig1 = Figure(
        bi('Asynchronous flips lower energy until recall settles',
           '逐个翻转压低能量，直到回忆稳定下来'),
        bi('Classical Hopfield recall: symmetric weights turn stored patterns into energy valleys',
           '经典 Hopfield 回忆：对称权重把已存模式变成能量低谷'),
        [
            Diagram(
                bi('How a classical Hopfield network recalls a pattern',
                   '经典 Hopfield 网络如何回忆已存模式'),
                nodes=[
                    Node('mem', 78, 30, bi('Stored patterns → Hebbian weights W', '已存模式 → 赫布权重 W'), 'box'),
                    Node('cue', 222, 30, bi('Damaged or partial cue s', '受损或残缺线索 s'), 'box'),
                    Node('flip', 222, 95, bi('Update one unit: s_i = sign(W_i·s)', '更新单个单元：s_i = sign(W_i·s)'), 'accent'),
                    Node('energy', 78, 95, bi('Energy E never rises (ΔE ≤ 0)', '能量 E 从不升高（ΔE ≤ 0）'), 'accent'),
                    Node('stop', 150, 160, bi('Stable minimum (recalled pattern)', '稳定极小点（回忆出的模式）'), 'box'),
                ],
                edges=[
                    Edge('mem', 'flip', bi('fixed W', '固定 W')),
                    Edge('cue', 'flip', bi('start', '起点')),
                    Edge('flip', 'energy', bi('repeat', '重复'), both=True),
                    Edge('energy', 'stop', bi('no unit flips', '不再翻转')),
                ],
            ),
            Note(
                bi('Classical iterative recall vs modern softmax update',
                   '经典迭代回忆与现代 softmax 更新'),
                [
                    bi('Classical networks flip binary units one at a time until a local energy minimum is reached. Modern continuous Hopfield networks compare a query with all stored patterns via softmax; Ramsauer et al. identify this update with transformer attention.',
                       '经典网络逐个翻转二值单元直到落入局部能量极小点；现代连续 Hopfield 网络用 softmax 把查询与全部已存模式比较；Ramsauer 等人把这一更新等同于 Transformer 的注意力。')
                ],
            ),
        ],
        wide=[0, 1],
    )

    # Figure 2: Recall and exact stability vs load P/N (N = 100 and 400)
    alphas = [0.05, 0.10, 0.12, 0.14, 0.16, 0.20, 0.30]
    rec_by_n, stab_by_n = {}, {}
    for N, trials in ((100, 10), (400, 4)):
        recs, stabs = [], []
        for alpha in alphas:
            P = int(round(alpha * N))
            rec = stab = 0
            for trial in range(trials):
                r = np.random.default_rng(1000 * N + 10 * P + trial)
                X = r.choice([-1.0, 1.0], size=(P, N))
                W = hebb(X)
                stab += int(np.sum(np.all(np.where(W @ X.T >= 0, 1.0, -1.0) == X.T, axis=0)))
                S, _ = settle(W, X.T, r)
                errs = np.sum(S != X.T, axis=0)
                rec += int(np.sum(errs < 5))
            tot = trials * P
            recs.append(rec / tot)
            stabs.append(stab / tot)
        rec_by_n[N] = recs
        stab_by_n[N] = stabs

    fig2 = Figure(
        bi('Recall falls as load grows, sharply for N = 400 past 0.14',
           '负载越大回忆越差，N = 400 时过 0.14 急剧下降'),
        bi('Toy example from this article\'s code on random ±1 patterns (N = 100 and 400)',
           '本文代码中的玩具示例：随机 ±1 模式，N = 100 与 400'),
        [
            LinePlot(
                bi('Recalled (< 5 bit errors)', '回忆成功（误差少于 5 位）'),
                series=[
                    Series(bi('N = 100', 'N = 100'), alphas, rec_by_n[100]),
                    Series(bi('N = 400', 'N = 400'), alphas, rec_by_n[400]),
                ],
                xlabel=bi('Load P/N', '负载 P/N'),
                ylabel=bi('Fraction recalled', '回忆比例'),
                xlim=(0.05, 0.30),
                ylim=(0, 1.05),
                marks=[(0.15, bi("Hopfield's ~0.15 N", 'Hopfield 的约 0.15 N'))],
            ),
            LinePlot(
                bi('Exactly stable (0 bit errors)', '精确稳定（0 位误差）'),
                series=[
                    Series(bi('N = 100', 'N = 100'), alphas, stab_by_n[100]),
                    Series(bi('N = 400', 'N = 400'), alphas, stab_by_n[400]),
                ],
                xlabel=bi('Load P/N', '负载 P/N'),
                ylabel=bi('Fraction stable', '稳定比例'),
                xlim=(0.05, 0.30),
                ylim=(0, 1.05),
                marks=[(0.15, bi("Hopfield's ~0.15 N", 'Hopfield 的约 0.15 N'))],
            ),
        ],
    )

    # Figure 3: Modern continuous update vs beta at d = 100, P = 50 (P/d = 0.50)
    betas = (0.01, 0.05, 0.10, 1.00)
    beta_labels = [bi(f'β={b:.2f}', f'β={b:.2f}') for b in betas]
    cosines, max_weights = [], []
    for beta in betas:
        p = softmax(beta * Xm.T @ q)
        new = Xm @ p
        cos = float(new @ Xm[:, 0] / (np.linalg.norm(new) * np.linalg.norm(Xm[:, 0])))
        cosines.append(cos)
        max_weights.append(float(p.max()))

    fig3 = Figure(
        bi('Higher β retrieves in one step where the classical net fails',
           '增大 β，经典网络失效处也能一步取回'),
        bi('Toy example from this article\'s code: d = 100, P = 50 (P/d = 0.50), 20 bits flipped',
           '本文代码中的玩具示例：d = 100，P = 50，P/d = 0.50，翻转 20 位'),
        [
            Bars(
                bi('Cosine to pattern 0 after 1 update', '单步更新后与模式 0 的余弦'),
                labels=beta_labels,
                values=cosines,
                ylabel=bi('Cosine similarity', '余弦相似度'),
                ylim=(0, 1.15),
                highlight=[2, 3],
                value_fmt='{:.3f}',
            ),
            Bars(
                bi('Max softmax weight on pattern 0', '模式 0 上的最大 softmax 权重'),
                labels=beta_labels,
                values=max_weights,
                ylabel=bi('Weight', '权重'),
                ylim=(0, 1.15),
                highlight=[2, 3],
                value_fmt='{:.3f}',
            ),
        ],
    )

    return {
        'recall-loop': fig1,
        'capacity-cliff': fig2,
        'modern-beta-retrieval': fig3,
    }


def main():
    ns = load_article_namespace()
    figs = build_figures(ns)
    out_dir = R / 'public' / 'figures' / 'hopfield-networks'
    dims = {}
    for name, fig in figs.items():
        dims[name] = fig.write(out_dir, name)
    print(json.dumps(dims))


if __name__ == '__main__':
    main()
