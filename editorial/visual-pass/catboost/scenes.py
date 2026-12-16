import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('catboost')
ordered_stats = ns['ordered_stats']
encode = ns['encode']
ordered_constants = ns['ordered_constants']

# Scene 1 data: 6 inspection records + flip row 2 (0 -> 1)
cats = ('red', 'blue', 'red', 'green', 'blue', 'red')
labs = (1, 0, 0, 1, 1, 1)
order = tuple(range(6))
res = ordered_stats(cats, labs, order)
full_scores = encode(res['model'], cats)

labs_flip = (1, 0, 1, 1, 1, 1)
res_flip = ordered_stats(cats, labs_flip, order)
full_flip = encode(res_flip['model'], cats)

# Red rows are indices 0, 2, 5
red_idx = (0, 2, 5)
red_sum = sum(labs[i] for i in red_idx)
ord_red = [res['scores'][i] for i in red_idx]           # 1/2, 3/4, 1/2
ord_red_f = [res_flip['scores'][i] for i in red_idx]    # 1/2, 3/4, 5/6
full_red = full_scores[2]                               # 5/8
full_red_f = full_flip[2]                               # 7/8
delta_ord = ord_red_f[1] - ord_red[1]                   # 0
delta_full = full_red_f - full_red                      # 1/4

# Scene 2 data: ordered_constants((1,0,1,0), (0,1,2,3), rounds=2)
toy_labs = (1, 0, 1, 0)
toy = ordered_constants(toy_labs, (0, 1, 2, 3), rounds=2)
r1_res, r1_mod = toy['trace'][0]
r2_res, r2_mod = toy['trace'][1]
ord_final = toy['prediction']                           # 11/24
plain_const = F(sum(toy_labs), len(toy_labs))           # 1/2
r1_res_s = '(' + ', '.join(str(v) for v in r1_res) + ')'
r1_mod_en = ', '.join(str(v) for v in r1_mod[1:])
r1_mod_zh = '、'.join(str(v) for v in r1_mod[1:])
r2_res_s = '(' + ', '.join(str(v).replace('-', '−') for v in r2_res) + ')'
r2_mod_en = ', '.join(str(v) for v in r2_mod[1:4])
r2_mod_zh = '、'.join(str(v) for v in r2_mod[1:4])

OUT = R / 'public' / 'anim' / 'catboost'
dims = {}


def scene_ordered_vs_full_target_stats():
    sc = Scene(bi('Ordered vs full encoding on red records',
                  'red 记录的有序编码与全表编码'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 1.05),
              xticks=[], yticks=[0.0, 0.25, 0.5, 0.75, 1.0],
              xlabel='', ylabel=bi('feature value', '编码特征值'), shown=False)
    sc.text('xl-t', 214, ax.Y(0) + 36, bi('red record position', 'red 记录位置'), size=13, color=GREY, o=0)

    # Full-data reference lines (original 5/8 and flipped 7/8)
    y_f0 = ax.Y(float(full_red))
    sc.line('full0', ax.X(-0.5), y_f0, ax.X(2.5), y_f0, color=RED, sw=1.5, dash='4 3', o=0)
    sc.text('full0-l', ax.X(0.0) - 24, y_f0 - 6, bi(f'full table {full_red}', f'全表均值 {full_red}'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    y_f1 = ax.Y(float(full_red_f))
    sc.line('full1', ax.X(-0.5), y_f1, ax.X(2.5), y_f1, color=PURPLE, sw=1.5, dash='4 3', o=0)
    sc.text('full1-l', ax.X(0.0) - 24, y_f1 - 6, bi(f'flipped full {full_red_f}', f'改后全表 {full_red_f}'),
            size=13, color=PURPLE, weight=700, anchor='start', o=0)

    for k, idx in enumerate(red_idx):
        cx = ax.X(k)
        sc.line(f'xtk-{k}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{k}', cx, ax.Y(0) + 16, bi(f'row {idx}', f'第 {idx} 行'), size=13, color=GREY, o=0)

        # Original ordered bar
        yo = ax.Y(float(ord_red[k]))
        sc.rect(f'bo-{k}', cx - 32, yo, 28, ax.Y(0) - yo,
                fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'lo-{k}', cx - 18, ax.Y(0.22), str(ord_red[k]), size=13, color=WHITE, weight=700, o=0)

        # Flipped (row 2: 0 -> 1) ordered bar
        yf = ax.Y(float(ord_red_f[k]))
        sc.rect(f'bf-{k}', cx + 4, yf, 30, ax.Y(0) - yf,
                fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'lf-{k}', cx + 19, ax.Y(0.22), str(ord_red_f[k]), size=13, color=WHITE, weight=700, o=0)

    sc.rect('lg1', 140, 39, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 154, 48, bi('ordered: row 2 = 0', '有序：第 2 行为 0'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 268, 39, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 282, 48, bi('ordered: row 2 = 1', '有序：第 2 行为 1'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 12, 236, 376, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'Row 2 ordered shift: {delta_ord} (stays {ord_red[1]}); full table: +{delta_full}',
               f'第 2 行有序编码变化 {delta_ord}（仍为 {ord_red[1]}）；全表编码 +{delta_full}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Needs a fixed guess p; a table-wide mean leaks row 2',
               '前提是固定的估计 p；全表均值会泄露第 2 行'),
            size=13, color=GREY, o=0)

    # Step 1: Original ordered scores on red rows
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for k in range(3):
        s1[f'xtk-{k}'] = {'o': 1}
        s1[f'xtl-{k}'] = {'o': 1}
        s1[f'bo-{k}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lo-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In made-up inspection records, with a starting guess of {F(1,2)}, each red row sees only earlier red rows: {ord_red[0]}, {ord_red[1]}, {ord_red[2]}.',
                 f'在虚构的质检记录里，起始估计取 {F(1,2)}，每条 red 记录只参考排在它前面的 red 记录，依次得 {ord_red[0]}、{ord_red[1]}、{ord_red[2]}。'), s1)

    # Step 2: Full-data encoding vs ordered
    s2 = {'full0': {'o': 1, 'stroke': YELLOW}, 'full0-l': {'o': 1, 'fill': YELLOW}}
    for k in range(3):
        s2[f'bo-{k}'] = {'stroke': BLUE}
        s2[f'lo-{k}'] = {'fill': WHITE}
    sc.change(bi(f'Full-table encoding instead pools all three red labels (they add up to {red_sum}) with the prior, giving {full_red} to every red row.',
                 f'全表编码则把全部三条 red 的标签（加起来是 {red_sum}）连同起始估计一起汇总，给每条 red 记录都赋 {full_red}。'), s2)

    # Step 3: Flip row 2 label 0 -> 1
    s3 = {'full0': {'stroke': RED}, 'full0-l': {'fill': RED},
          'lg2': {'o': 1}, 'lg2t': {'o': 1},
          'full1': {'o': 1, 'stroke': YELLOW}, 'full1-l': {'o': 1, 'fill': YELLOW}}
    for k in range(3):
        s3[f'bf-{k}'] = {'o': 1}
        s3[f'lf-{k}'] = {'o': 1}
    s3['bf-1'] = {'o': 1, 'stroke': YELLOW}
    s3['lf-1'] = {'o': 1, 'fill': YELLOW}
    s3['bf-2'] = {'o': 1, 'stroke': YELLOW}
    s3['lf-2'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Flipping row 2 from zero to one leaves its own ordered score at {ord_red_f[1]}, moves the later red row to {ord_red_f[2]}, and shifts full-table red to {full_red_f}.',
                 f'把第 2 行结果从零改为一，它自己的有序编码仍为 {ord_red_f[1]}，后面的 red 行升至 {ord_red_f[2]}，全表编码则跳到 {full_red_f}。'), s3)

    # Step 4: Takeaway
    sc.change(bi('A row’s own label stays out only if the starting guess p is fixed outside the data. That stops peeking, not bad predictions.',
                 '只有起始估计 p 是从数据外固定的，行自己的标签才不会混进去。这能防偷看，不保证预测更准。'), {
        'full1': {'stroke': PURPLE}, 'full1-l': {'fill': PURPLE},
        'bf-1': {'stroke': TEAL}, 'lf-1': {'fill': WHITE},
        'bf-2': {'stroke': TEAL}, 'lf-2': {'fill': WHITE},
        'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_ordered_prefix_constants():
    sc = Scene(bi('Prefix constant models over two rounds',
                  '两轮有序前缀常数模型的更新'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 2.35),
              xticks=[], yticks=[0.0, 0.5, 1.0, 1.5, 2.0],
              xlabel='', ylabel=bi('constant Mᵢ', '常数 Mᵢ'), shown=False)
    sc.text('xl-t', 214, ax.Y(0) + 36, bi('prefix length i', '前缀长度 i'), size=13, color=GREY, o=0)

    # Ordinary constant boosting line at 1/2
    y_pl = ax.Y(float(plain_const))
    sc.line('plain', ax.X(-0.5), y_pl, ax.X(3.5), y_pl, color=RED, sw=1.5, dash='4 3', o=0)
    sc.line('plain-ld', ax.X(2.52), y_pl - 2, ax.X(2.52), ax.Y(1.22), color=RED, sw=1.1, dash='2 2', o=0)
    sc.text('plain-l', ax.X(2.52), ax.Y(1.30), bi(f'ordinary {plain_const}', f'普通提升 {plain_const}'),
            size=13, color=RED, weight=700, o=0)

    for k in range(4):
        cx = ax.X(k)
        sc.line(f'xtk-{k}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{k}', cx, ax.Y(0) + 16, f'M{k + 1}', size=13, color=GREY, o=0)

        v1 = r1_mod[k + 1]
        y1 = ax.Y(float(v1))
        sc.rect(f'b1-{k}', cx - 26, y1, 18, ax.Y(0) - y1,
                fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'l1-{k}', cx - 17, y1 - 6, str(v1), size=13, color=BLUE, weight=700, o=0)

        v2 = r2_mod[k + 1]
        y2 = ax.Y(float(v2))
        sc.rect(f'b2-{k}', cx + 8, y2, 18, ax.Y(0) - y2,
                fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'l2-{k}', cx + 17, y2 - 6, str(v2), size=13, color=TEAL, weight=700, o=0)

    sc.rect('lg1', 156, 39, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 170, 48, bi('Round 1', '第 1 轮'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 260, 39, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 274, 48, bi('Round 2', '第 2 轮'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 12, 236, 376, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'Final M₄ = {ord_final} vs ordinary boosting {plain_const}',
               f'两轮后完整前缀 M₄ = {ord_final}，普通提升仍为 {plain_const}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Mechanism check only: not proof of better test accuracy',
               '仅验证前缀递推机制，不说明在新记录上哪个更准'),
            size=13, color=GREY, o=0)

    # Step 1: Round 1 prefix constants
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for k in range(4):
        s1[f'xtk-{k}'] = {'o': 1}
        s1[f'xtl-{k}'] = {'o': 1}
        s1[f'b1-{k}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'l1-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In a made-up list of four labels, round one fits a constant to the first row, the first two rows, and so on: {r1_mod_en}.',
                 f'在虚构的四个标签上，首轮从开头起每次多用一行来拟合常数：{r1_mod_zh}。'), s1)

    # Step 2: Round 2 frozen residuals update prefixes
    s2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1}}
    for k in range(4):
        s2[f'b1-{k}'] = {'stroke': BLUE}
        s2[f'l1-{k}'] = {'fill': BLUE}
        s2[f'b2-{k}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'l2-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Freezing round one so each row’s residual error comes from earlier rows only updates the four prefix models to {r2_mod_en}, {ord_final}.',
                 f'次轮先冻结首轮结果，每行只用排在它前面的前缀模型计算残差，四个前缀常数更新为 {r2_mod_zh}、{ord_final}。'), s2)

    # Step 3: Compare M4 = 11/24 vs ordinary boosting 1/2
    s3 = {'plain': {'o': 1, 'stroke': YELLOW}, 'plain-ld': {'o': 1, 'stroke': YELLOW}, 'plain-l': {'o': 1, 'fill': YELLOW}}
    for k in range(3):
        s3[f'b2-{k}'] = {'stroke': TEAL}
        s3[f'l2-{k}'] = {'fill': TEAL}
    sc.change(bi(f'The four-row constant M₄ lands at {ord_final}, whereas ordinary boosting uses all rows at once, hits {plain_const} in round one, and stays there.',
                 f'四行完整前缀模型 M₄ 变为 {ord_final}；而普通提升直接用全表均值算残差，首轮到达 {plain_const} 后便不再改变。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Ordered encoding and ordered boosting are separate rules; this small gap shows how prefix residuals work, not which model predicts better.',
                 '有序编码与有序提升是两项独立机制；这个小实验只展示前缀残差的递推方式，不证明谁对新数据更准。'), {
        'plain': {'stroke': RED}, 'plain-ld': {'stroke': RED}, 'plain-l': {'fill': RED},
        'b2-3': {'stroke': TEAL}, 'l2-3': {'fill': TEAL},
        'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('ordered-vs-full-target-stats', scene_ordered_vs_full_target_stats),
                 ('ordered-prefix-constants', scene_ordered_prefix_constants)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
