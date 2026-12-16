import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('domain-adaptation')
fit_constant = ns['fit_constant']
audit = ns['audit']

target_x = [F(1, 10), F(9, 10)]
counts = [[81, 9], [1, 9]]
sep_best, wgt_best, ps, eta, ratios = fit_constant(counts, target_x)
candidates = [[0, 0], [1, 1], [0, 1]]
_, rows_same = audit(ps, target_x, eta, candidates, eta)
_, rows_flip = audit(ps, target_x, eta, candidates, [1 - v for v in eta])

OUT = R / 'public' / 'anim' / 'domain-adaptation'
dims = {}

# Shared colour convention across both scenes (one colour per meaning):
# BLUE = source, PURPLE = weighted, TEAL = World 1, RED = World 2


def scene_reweighting_flips_constant_winner():
    sc = Scene(bi('Covariate shift flips best constant, not h(x)=x',
                  '协变量漂移翻转最佳常数，不改变 h(x)=x'), h=318)

    # Legend at top clear of y-axis label
    sc.rect('leg-s', 112, 22, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-st', 126, 31, bi('source', '源分布'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-w', 194, 22, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-wt', 208, 31, bi('weighted', '重加权'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=60, w=178, h=122,
              xlim=(-0.6, 2.6), ylim=(0.0, 1.0),
              xticks=[], yticks=[0, 0.5, 1],
              xlabel='', ylabel=bi('error rate', '错误率'), shown=False)

    labels = [bi('[0,0]', '[0,0]'), bi('[1,1]', '[1,1]'), bi('[0,1]', '[0,1]')]
    for i, (lbl, row) in enumerate(zip(labels, rows_same)):
        cx = ax.X(i)
        s_err, w_err, _ = row
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, weight=700, o=0)
        ys = ax.Y(float(s_err))
        yw = ax.Y(float(w_err))
        sc.rect(f'bs-{i}', cx - 16, ys, 14, ax.Y(0) - ys,
                fill=BLUE, fill_opacity=0.82, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.rect(f'bw-{i}', cx + 2, yw, 14, ax.Y(0) - yw,
                fill=PURPLE, fill_opacity=0.82, stroke=PURPLE, sw=1.2, rx=2, o=0)

    # Right summary card
    sc.rect('card', 232, 54, 160, 154, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 74, bi(f'Weights w=({ratios[0]}, {ratios[1]})', f'权重 w=({ratios[0]}, {ratios[1]})'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 100, bi(f'[0,0]: {rows_same[0][0]} → {rows_same[0][2]}', f'[0,0]: {rows_same[0][0]}→{rows_same[0][2]}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 312, 124, bi(f'[1,1]: {rows_same[1][0]} → {rows_same[1][2]}', f'[1,1]: {rows_same[1][0]}→{rows_same[1][2]}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 312, 148, bi(f'Const best: {sep_best} → {wgt_best}', f'最佳常数: {sep_best} → {wgt_best}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 312, 174, bi(f'[0,1]: {rows_same[2][0]} both', f'[0,1]: 两域均为 {rows_same[2][0]}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 312, 196, bi('Same η=(1/10, 9/10)', '条件同为 (1/10,9/10)'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar (revealed in step 2, where Bayes unchanged is stated)
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Same loss & conditionals ⇒ Bayes rule unchanged',
               '同损失且条件分布一致时，逐点贝叶斯规则不变'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1 (step 0): Source errors -> constant 0 wins at 9/50 vs constant 1 at 41/50
    s1 = ax.show(1)
    s1.update({
        'leg-s': {'o': 1}, 'leg-st': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'bs-0': {'o': 1, 'stroke': YELLOW}, 'bs-1': {'o': 1, 'stroke': YELLOW},
    })
    sc.change(bi(f'On source mixture p_S = (9/10, 1/10), constant [0, 0] has error {rows_same[0][0]} while [1, 1] has {rows_same[1][0]}, so unweighted fitting picks {sep_best}.',
                 f'在源分布 p_S = (9/10, 1/10) 下，常数 [0, 0] 错误为 {rows_same[0][0]}，[1, 1] 为 {rows_same[1][0]}，不加权拟合选 {sep_best}。'), s1)

    # Step 2 (step 1): Reweighting flips constant winner -> reveal card, ch, r1, r2, r3
    sc.change(bi(f'Reweighting by p_T/p_S = ({ratios[0]}, {ratios[1]}) reverses constant risks to {rows_same[0][1]} vs {rows_same[1][1]}, matching target risk and flipping the constant winner to {wgt_best}.',
                 f'按 p_T/p_S = ({ratios[0]}, {ratios[1]}) 重加权把常数风险反转为 {rows_same[0][1]} 对 {rows_same[1][1]}，与目标风险一致，胜者翻为 {wgt_best}。'), {
        'bs-0': {'stroke': BLUE}, 'bs-1': {'stroke': BLUE},
        'leg-w': {'o': 1}, 'leg-wt': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'bw-0': {'o': 1, 'stroke': YELLOW}, 'bw-1': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3 (step 2): Richer h(x)=x ([0,1]) -> reveal Bayes-unchanged bar here
    sc.change(bi(f'For h(x) = x ([0, 1]), error is {rows_same[2][0]} in both domains: under the same classification loss, where the conditionals agree, the pointwise Bayes rule is unchanged.',
                 f'h(x) = x（[0, 1]）在两域错误均为 {rows_same[2][0]}：在相同分类损失下、条件分布一致时，逐点贝叶斯规则不变。'), {
        'bw-0': {'stroke': PURPLE}, 'bw-1': {'stroke': PURPLE},
        'r1': {'fill': WHITE}, 'r2': {'fill': WHITE}, 'r3': {'fill': WHITE},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'bs-2': {'o': 1, 'stroke': YELLOW}, 'bw-2': {'o': 1, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    # Step 4 (step 3): Exact article sentence (return step-2 yellow elements to normal; highlight constant bars & r3)
    sc.change(bi('Reweighting can still matter for a restricted model family, regularization, finite data or evaluation.',
                 '对受限模型族、正则化、有限数据或评估，重加权仍可能有影响。'), {
        'bs-2': {'stroke': BLUE}, 'bw-2': {'stroke': PURPLE}, 'r4': {'fill': WHITE}, 'r5': {'fill': GREY},
        'bar': {'stroke': DIM}, 'bt': {'fill': GREY},
        'bw-0': {'stroke': YELLOW}, 'bw-1': {'stroke': YELLOW}, 'r3': {'fill': YELLOW},
    })

    return sc


def scene_two_target_worlds_ambiguity():
    sc = Scene(bi('Same unlabeled inputs, opposite target risks',
                  '无标签目标输入相同，真实目标风险却相反'), h=318)

    # Legend at top matching palette: PURPLE=weighted, TEAL=World 1, RED=World 2
    sc.rect('leg-w', 100, 22, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-wt', 114, 31, bi('weighted', '重加权'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('leg-1', 186, 22, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-1t', 200, 31, bi('World 1', '世界 1'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-2', 268, 22, 10, 10, fill=RED, rx=2, o=0)
    sc.text('leg-2t', 282, 31, bi('World 2', '世界 2'), size=13, color=RED, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=60, w=178, h=122,
              xlim=(-0.6, 2.6), ylim=(0.0, 1.05),
              xticks=[], yticks=[0, 0.5, 1],
              xlabel='', ylabel=bi('risk', '风险'), shown=False)

    labels = [bi('[0,0]', '[0,0]'), bi('[1,1]', '[1,1]'), bi('[0,1]', '[0,1]')]
    for i, (lbl, r_same, r_flip) in enumerate(zip(labels, rows_same, rows_flip)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, weight=700, o=0)
        # 3 thin bars: weighted source (PURPLE), World 1 actual (GREEN), World 2 actual (RED)
        vals = [
            ('w', cx - 18, float(r_same[1]), PURPLE),
            ('s', cx - 5,  float(r_same[2]), TEAL),
            ('f', cx + 8,  float(r_flip[2]), RED),
        ]
        for tag, bx, val, col in vals:
            yv = ax.Y(val)
            sc.rect(f'b{tag}-{i}', bx, yv, 11, ax.Y(0) - yv,
                    fill=col, fill_opacity=0.84, stroke=col, sw=1.1, rx=2, o=0)

    # Right summary card
    sc.rect('card', 232, 54, 160, 154, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 74, bi('Same p_T=(1/10, 9/10)', '同一 p_T=(1/10,9/10)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 100, bi(f'Wgt: {rows_same[0][1]}, {rows_same[1][1]}, {rows_same[2][1]}', f'加权: {rows_same[0][1]},{rows_same[1][1]},{rows_same[2][1]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 312, 124, bi('World 1: same η', '世界1: 条件机制不变'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 312, 148, bi('World 2: flipped η', '世界2: 条件机制翻转'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 312, 172, bi(f'[1,1]: {rows_flip[1][1]} → {rows_flip[1][2]}', f'[1,1]: {rows_flip[1][1]}→{rows_flip[1][2]}'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 312, 194, bi(f'[0,1]: {rows_flip[2][1]} → {rows_flip[2][2]}', f'[0,1]: {rows_flip[2][1]}→{rows_flip[2][2]}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi("Marginal alignment alone can't certify accuracy",
               '仅对齐输入边缘分布无法认证真实目标准确性'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Weighted-source estimates (identical in both worlds)
    s1 = ax.show(1)
    s1.update({
        'leg-w': {'o': 1}, 'leg-wt': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'bw-0': {'o': 1, 'stroke': YELLOW}, 'bw-1': {'o': 1, 'stroke': YELLOW}, 'bw-2': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Both worlds share the same source labels and unlabeled target inputs p_T = (1/10, 9/10), so weighted-source risks are always ({rows_same[0][1]}, {rows_same[1][1]}, {rows_same[2][1]}).',
                 f'两个世界共享相同的源标签与无标签目标输入 p_T = (1/10, 9/10)，因此加权源风险始终为 ({rows_same[0][1]}, {rows_same[1][1]}, {rows_same[2][1]})。'), s1)

    # Step 2: World 1 (unchanged conditionals) -> actual target risks match weighted estimates
    sc.change(bi(f'In World 1 (unchanged η = (1/10, 9/10)), actual target risks ({rows_same[0][2]}, {rows_same[1][2]}, {rows_same[2][2]}) exactly match the weighted-source estimates.',
                 f'世界 1 中条件概率不变 η = (1/10, 9/10)，真实目标风险 ({rows_same[0][2]}, {rows_same[1][2]}, {rows_same[2][2]}) 与加权源估计完全吻合。'), {
        'bw-0': {'stroke': PURPLE}, 'bw-1': {'stroke': PURPLE}, 'bw-2': {'stroke': PURPLE}, 'r1': {'fill': PURPLE},
        'leg-1': {'o': 1}, 'leg-1t': {'o': 1},
        'bs-0': {'o': 1, 'stroke': YELLOW}, 'bs-1': {'o': 1, 'stroke': YELLOW}, 'bs-2': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: World 2 (flipped conditionals) -> [1,1] jumps to 41/50 and [0,1] jumps to 9/10
    sc.change(bi(f'In World 2 (flipped η = (9/10, 1/10)), weighted estimates stay unchanged, yet actual target errors jump to {rows_flip[1][2]} for [1, 1] and {rows_flip[2][2]} for [0, 1].',
                 f'世界 2 条件翻转 η=(9/10,1/10)，加权估计不变，但 [1,1] 与 [0,1] 真实错误升至 {rows_flip[1][2]} 与 {rows_flip[2][2]}。'), {
        'bs-0': {'stroke': TEAL}, 'bs-1': {'stroke': TEAL}, 'bs-2': {'stroke': TEAL}, 'r2': {'fill': TEAL},
        'leg-2': {'o': 1}, 'leg-2t': {'o': 1},
        'bf-0': {'o': 1, 'stroke': YELLOW}, 'bf-1': {'o': 1, 'stroke': YELLOW}, 'bf-2': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4 (step 3): exact wording "additional assumptions or target information" / "额外假设或目标域信息"
    sc.change(bi('Without additional assumptions or target information, an unsupervised fitter cannot tell which target world it is in.',
                 '缺少额外假设或目标域信息时，无监督拟合器无法分辨自己身处哪个目标世界。'), {
        'bf-0': {'stroke': RED}, 'bf-1': {'stroke': RED}, 'bf-2': {'stroke': RED},
        'r3': {'fill': RED}, 'r4': {'fill': RED}, 'r5': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('reweighting-flips-constant-winner', scene_reweighting_flips_constant_winner),
                 ('two-target-worlds-ambiguity', scene_two_target_worlds_ambiguity)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
