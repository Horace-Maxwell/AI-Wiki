import json, sys
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('random-forests')
F = ns['F']
fit_forest = ns['fit_forest']
vote_matrix = ns['vote_matrix']
error = ns['error']
permutation_change = ns['permutation_change']

X = tuple((i % 2, i % 2, (7 * i) % 17) for i in range(16))
y = tuple(i % 2 for i in range(16))
test = tuple((label, label, noise) for label in (0, 1) for noise in (1, 4, 8, 12, 16))
truth = tuple(row[0] for row in test)

f3 = fit_forest(X, y, max_features=3)
f1 = fit_forest(X, y, max_features=1)

n_trees = len(f3['roots'])
pairs = len(test) * n_trees * (n_trees - 1) // 2


def stats_for(forest):
    cnt = Counter(t.feature for t in forest['roots'])
    roots = [cnt.get(j, 0) for j in range(3)]
    votes = vote_matrix(forest, test)
    dis = sum(a != b for row in votes for i, a in enumerate(row) for b in row[i + 1:])
    return {
        'roots': roots,
        'err': error(forest, test, truth),
        'dis': F(dis, pairs),
        'mdi': [float(v) for v in forest['mdi_raw']],
        'perm': permutation_change(forest, test, truth),
    }


s3 = stats_for(f3)
s1 = stats_for(f1)

OUT = R / 'public' / 'anim' / 'random-forests'
dims = {}


def scene_feature_subsampling_root_diversity():
    sc = Scene(bi(f'Root splits across {n_trees} trees: m = 3 vs m = 1',
                  f'{n_trees} 棵树的根分裂分布：m = 3 对 m = 1'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.6, 2.6), ylim=(0, 15.2),
              xticks=[], yticks=[0, 5, 10, 15],
              xlabel=bi('feature', '特征'),
              ylabel=bi('root count', '根节点数'), shown=False)

    fnames = [bi('feat 0 (dup)', '特征 0 (重复)'),
              bi('feat 1 (dup)', '特征 1 (重复)'),
              bi('feat 2 (noise)', '特征 2 (干扰)')]

    for i, lbl in enumerate(fnames):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)

        v3 = s3['roots'][i]
        y3 = ax.Y(v3)
        h3 = max(2.0, ax.Y(0) - y3)
        sc.rect(f'b3-{i}', cx - 25, ax.Y(0) - h3, 22, h3,
                fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'l3-{i}', cx - 14, ax.Y(0) - h3 - 6, f'{v3}', size=13, color=BLUE, weight=700, o=0)

        v1 = s1['roots'][i]
        y1 = ax.Y(v1)
        h1 = max(2.0, ax.Y(0) - y1)
        sc.rect(f'b1-{i}', cx + 3, ax.Y(0) - h1, 22, h1,
                fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'l1-{i}', cx + 14, ax.Y(0) - h1 - 6, f'{v1}', size=13, color=TEAL, weight=700, o=0)

    sc.rect('lg1', 124, 41, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 139, 50, bi('m = 3 (all)', 'm = 3（全部）'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 240, 41, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 255, 50, bi('m = 1 (subset)', 'm = 1（单特征）'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'Pair disagreement: {s3["dis"]} → {s1["dis"]}; grid error stays {s1["err"]}',
               f'树对分歧：{s3["dis"]} → {s1["dis"]}；网格错误仍为 {s1["err"]}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('More diverse trees visible; better accuracy not proved',
               '看到了树更加多样，但并未证明准确率更高'),
            size=13, color=GREY, o=0)

    # Step 1: m = 3 -> all 13 roots pick feature 0
    step1 = ax.show(1)
    step1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for i in range(3):
        step1[f'xtk-{i}'] = {'o': 1}
        step1[f'xtl-{i}'] = {'o': 1}
        step1[f'b3-{i}'] = {'o': 1}
        step1[f'l3-{i}'] = {'o': 1}
    step1['b3-0'] = {'o': 1, 'stroke': YELLOW}
    step1['l3-0'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'With m = 3, all {n_trees} roots pick feature 0 (tie rule favors lower index), giving {s3["dis"]} pair disagreement.',
                 f'm = 3 时全部 {n_trees} 个根都选特征 0（并列规则偏好较小索引），树对分歧为 {s3["dis"]}。'), step1)

    # Step 2: m = 1 -> spreads roots 5, 6, 2
    step2 = {'b3-0': {'stroke': BLUE}, 'l3-0': {'fill': BLUE},
             'lg2': {'o': 1}, 'lg2t': {'o': 1}}
    for i in range(3):
        step2[f'b1-{i}'] = {'o': 1, 'stroke': YELLOW}
        step2[f'l1-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'With m = 1 at each node, roots spread to ({s1["roots"][0]}, {s1["roots"][1]}, {s1["roots"][2]}): both duplicate sensors and the nuisance column split roots.',
                 f'每节点仅抽 m = 1 个特征后，根分裂分散为 ({s1["roots"][0]}, {s1["roots"][1]}, {s1["roots"][2]})：两个重复传感器与干扰列均参与分裂。'), step2)

    # Step 3: Pair disagreement rises to 3/65 while grid error stays 0
    step3 = {'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        step3[f'b1-{i}'] = {'stroke': TEAL}
        step3[f'l1-{i}'] = {'fill': TEAL}
    sc.change(bi(f'On the 10-case grid, pair disagreement rises from {s3["dis"]} to {s1["dis"]}, while majority-vote forest error stays {s1["err"]}.',
                 f'在 10 样本评估网格上，树对分歧由 {s3["dis"]} 升至 {s1["dis"]}，而多数投票森林错误仍为 {s1["err"]}。'), step3)

    # Step 4: Scope caveat
    sc.change(bi('More diverse trees are visible, but better accuracy is not established; disagreement here is a descriptive count, not Pearson correlation.',
                 '我们看到了树更加多样，没有证明准确率更高；这里的分歧只是描述性计数，不是 Pearson 相关。'), {
        'bt1': {'fill': GREY}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_mdi_vs_permutation_on_duplicates():
    sc = Scene(bi('Raw MDI vs permutation error change (m = 1)',
                  '未归一化 MDI 与单列置换错误变化（m = 1）'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.72),
              xticks=[], yticks=[0.0, 0.2, 0.4, 0.6],
              xlabel=bi('feature', '特征'),
              ylabel=bi('score', '评分'), shown=False)

    fnames = [bi('feat 0 (dup)', '特征 0 (重复)'),
              bi('feat 1 (dup)', '特征 1 (重复)'),
              bi('feat 2 (noise)', '特征 2 (干扰)')]

    for i, lbl in enumerate(fnames):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)

        vm = s1['mdi'][i]
        ym = ax.Y(vm)
        hm = max(2.0, ax.Y(0) - ym)
        sc.rect(f'bm-{i}', cx - 29, ax.Y(0) - hm, 20, hm,
                fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'lm-{i}', cx - 19, ax.Y(0) - hm - 6, f'{vm:.3f}', size=13, color=BLUE, weight=700, o=0)

        vp = s1['perm'][i]
        yp = ax.Y(float(vp))
        hp = max(2.0, ax.Y(0) - yp)
        sc.rect(f'bp-{i}', cx + 6, ax.Y(0) - hp, 20, hp,
                fill=RED, fill_opacity=0.75, stroke=RED, sw=1.2, rx=2, o=0)
        sc.text(f'lp-{i}', cx + 16, ax.Y(0) - hp - 6, f'{vp}', size=13, color=RED, weight=700, o=0)

    sc.rect('lg1', 120, 41, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 135, 50, bi('raw MDI (m=1)', '原始 MDI (m=1)'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 248, 41, 10, 10, fill=RED, fill_opacity=0.75, stroke=RED, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 263, 50, bi('perm Δerr (m=1)', '置换 Δerr (m=1)'), size=13, color=RED, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'm=3 perm: ({s3["perm"][0]}, {s3["perm"][1]}, {s3["perm"][2]}) vs m=1: ({s1["perm"][0]}, {s1["perm"][1]}, {s1["perm"][2]})',
               f'm=3 置换 ({s3["perm"][0]},{s3["perm"][1]},{s3["perm"][2]}) 对 m=1 ({s1["perm"][0]},{s1["perm"][1]},{s1["perm"][2]})'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Measures ensemble response, not intrinsic or causal info',
               '衡量拟合集合对输入的反应，不是固有信息或因果效应'),
            size=13, color=GREY, o=0)

    # Step 1: Raw MDI on m=1 credits features 0, 1, and nuisance 2
    step1 = ax.show(1)
    step1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for i in range(3):
        step1[f'xtk-{i}'] = {'o': 1}
        step1[f'xtl-{i}'] = {'o': 1}
        step1[f'bm-{i}'] = {'o': 1, 'stroke': YELLOW}
        step1[f'lm-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Unnormalized MDI for m = 1 gives ({s1["mdi"][0]:.3f}, {s1["mdi"][1]:.3f}, {s1["mdi"][2]:.3f}): even the nuisance column gets positive training impurity credit.',
                 f'm = 1 的未归一化 MDI 为 ({s1["mdi"][0]:.3f}, {s1["mdi"][1]:.3f}, {s1["mdi"][2]:.3f})：连干扰列也获得正的训练不纯度功劳。'), step1)

    # Step 2: Permutation error change on m=1 -> (0, 3/5, 0)
    step2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1}}
    for i in range(3):
        step2[f'bm-{i}'] = {'stroke': BLUE}
        step2[f'lm-{i}'] = {'fill': BLUE}
        step2[f'bp-{i}'] = {'o': 1}
        step2[f'lp-{i}'] = {'o': 1}
    step2['bp-1'] = {'o': 1, 'stroke': YELLOW}
    step2['lp-1'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Shuffling one column at a time in this particular seeded m = 1 forest raises error by ({s1["perm"][0]}, {s1["perm"][1]}, {s1["perm"][2]}): nuisance shuffling changes error by 0.',
                 f'对这一特定（固定种子）m = 1 森林逐列置换使错误变化 ({s1["perm"][0]}, {s1["perm"][1]}, {s1["perm"][2]})：打乱干扰列没有改变森林错误率。'), step2)

    # Step 3: Compare with m=3 permutation (3/5, 0, 0)
    sc.change(bi(f'Compare m = 3: shuffling feature 0 raised error by {s3["perm"][0]} and feature 1 by {s3["perm"][1]}, even though both columns carry identical information.',
                 f'对照 m = 3：打乱特征 0 使错误增加 {s3["perm"][0]}、特征 1 为 {s3["perm"][1]}，尽管两列在未打乱网格上信息完全相同。'), {
        'bp-1': {'stroke': RED}, 'lp-1': {'fill': RED},
        'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Single-column permutation on correlated duplicates creates off-distribution inputs and reflects fitted-ensemble use, not intrinsic or causal importance.',
                 '对重复特征做单列置换会造出分布外组合，反映的是拟合集合的依赖方式，不是固有或因果重要性。'), {
        'bt1': {'fill': GREY}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('feature-subsampling-root-diversity', scene_feature_subsampling_root_diversity),
                 ('mdi-vs-permutation-on-duplicates', scene_mdi_vs_permutation_on_duplicates)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
