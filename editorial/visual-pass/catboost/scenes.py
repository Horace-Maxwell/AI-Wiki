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
    sc = Scene(bi('Ordered vs full-data encoding on red rows',
                  'red 行的有序前缀编码与全数据编码'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 1.05),
              xticks=[], yticks=[0.0, 0.25, 0.5, 0.75, 1.0],
              xlabel='', ylabel=bi('feature value', '编码特征值'), shown=False)
    sc.text('xl-t', 214, ax.Y(0) + 36, bi('red record index', 'red 记录编号'), size=13, color=GREY, o=0)

    # Full-data reference lines (original 5/8 and flipped 7/8)
    y_f0 = ax.Y(float(full_red))
    sc.line('full0', ax.X(-0.5), y_f0, ax.X(2.5), y_f0, color=RED, sw=1.5, dash='4 3', o=0)
    sc.text('full0-l', ax.X(0.0) - 24, y_f0 - 6, bi(f'full {full_red}', f'全量 {full_red}'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    y_f1 = ax.Y(float(full_red_f))
    sc.line('full1', ax.X(-0.5), y_f1, ax.X(2.5), y_f1, color=PURPLE, sw=1.5, dash='4 3', o=0)
    sc.text('full1-l', ax.X(0.0) - 24, y_f1 - 6, bi(f'flip full {full_red_f}', f'翻转全量 {full_red_f}'),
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

    sc.rect('lg1', 142, 39, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 156, 48, bi('ordered (y₂=0)', '有序 (y₂=0)'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 260, 39, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 274, 48, bi('ordered (y₂=1)', '有序 (y₂=1)'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'Row 2 ordered: Δ = {delta_ord} ({ord_red[1]}); full-data: Δ = {delta_full}',
               f'第 2 行有序编码 Δ = {delta_ord}（保持 {ord_red[1]}）；全量编码 Δ = {delta_full}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Requires fixed prior p; global mean leaks y₂ back',
               '前提是固定先验 p；全局均值会让 y₂ 通过先验回流'),
            size=13, color=GREY, o=0)

    # Step 1: Original ordered scores on red rows
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for k in range(3):
        s1[f'xtk-{k}'] = {'o': 1}
        s1[f'xtl-{k}'] = {'o': 1}
        s1[f'bo-{k}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lo-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'With fixed prior 1/2 and strength 1, read-emit-update gives red rows 0, 2, 5 ordered scores {ord_red[0]}, {ord_red[1]}, {ord_red[2]}.',
                 f'固定先验 1/2、强度 1 时，“读取、输出、更新”给 red 的第 0、2、5 行依次赋予有序特征 {ord_red[0]}、{ord_red[1]}、{ord_red[2]}。'), s1)

    # Step 2: Full-data encoding vs ordered
    s2 = {'full0': {'o': 1, 'stroke': YELLOW}, 'full0-l': {'o': 1, 'fill': YELLOW}}
    for k in range(3):
        s2[f'bo-{k}'] = {'stroke': BLUE}
        s2[f'lo-{k}'] = {'fill': WHITE}
    sc.change(bi(f'By contrast, full-data encoding uses all three red labels (sum {red_sum}), assigning {full_red} to every red row.',
                 f'相比之下，全数据编码汇总全部三条 red 标签（总和 {red_sum}），给每条 red 记录都赋 {full_red}。'), s2)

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
    sc.change(bi(f'Flipping row 2 from 0 to 1 leaves its own ordered score at {ord_red_f[1]}, moves row 5 to {ord_red_f[2]}, and shifts full-data red to {full_red_f}.',
                 f'把第 2 行标签从 0 翻为 1，它自己的有序特征仍是 {ord_red_f[1]}，第 5 行变为 {ord_red_f[2]}，全数据编码则移到 {full_red_f}。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Zero self-sensitivity (fixed prior p) is exact; it does not prove identical train/test feature distributions, low estimation variance or good predictions.',
                 '零敏感度是精确的依赖陈述，前提是固定先验 p；它不证明训练与测试特征分布相同、估计方差低或预测良好。'), {
        'full1': {'stroke': PURPLE}, 'full1-l': {'fill': PURPLE},
        'bf-1': {'stroke': TEAL}, 'lf-1': {'fill': WHITE},
        'bf-2': {'stroke': TEAL}, 'lf-2': {'fill': WHITE},
        'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_ordered_prefix_constants():
    sc = Scene(bi('Ordered prefix constants across two rounds',
                  '两轮有序前缀常数模型递推'), h=308)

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

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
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
    sc.change(bi(f'On ordered labels (1, 0, 1, 0), starting from zero with unit step η = 1, round 1 residuals {r1_res_s} yield prefix constants {r1_mod_en}.',
                 f'标签按序为 (1, 0, 1, 0)，从零出发、步长 η = 1 时，第 1 轮残差 {r1_res_s} 给出前缀常数 {r1_mod_zh}。'), s1)

    # Step 2: Round 2 frozen residuals update prefixes
    s2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1}}
    for k in range(4):
        s2[f'b1-{k}'] = {'stroke': BLUE}
        s2[f'l1-{k}'] = {'fill': BLUE}
        s2[f'b2-{k}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'l2-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Round 2 freezes round 1 so row j uses the prior prefix model: residuals {r2_res_s} shift constants to {r2_mod_en}, {ord_final}.',
                 f'第 2 轮冻结第 1 轮并以前一前缀模型算残差，得到 {r2_res_s}，前缀常数更新为 {r2_mod_zh}、{ord_final}。'), s2)

    # Step 3: Compare M4 = 11/24 vs ordinary boosting 1/2
    s3 = {'plain': {'o': 1, 'stroke': YELLOW}, 'plain-ld': {'o': 1, 'stroke': YELLOW}, 'plain-l': {'o': 1, 'fill': YELLOW}}
    for k in range(3):
        s3[f'b2-{k}'] = {'stroke': TEAL}
        s3[f'l2-{k}'] = {'fill': TEAL}
    sc.change(bi(f'Full-prefix constant M₄ moves to {ord_final}, whereas ordinary constant boosting reaches {plain_const} in round 1 and stays there.',
                 f'完整前缀常数 M₄ 移至 {ord_final}，而普通常数提升在第 1 轮到达均值 {plain_const} 后便保持不变。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Ordered encoding and ordered boosting are separate operations; this difference verifies the recurrence, not which predictor is better on new records.',
                 '有序编码与有序提升是两个独立操作；这一差异仅验证递推机制，不能据此判断谁在新记录上更好。'), {
        'plain': {'stroke': RED}, 'plain-ld': {'stroke': RED}, 'plain-l': {'fill': RED},
        'b2-3': {'stroke': TEAL}, 'l2-3': {'fill': TEAL},
        'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('ordered-vs-full-target-stats', scene_ordered_vs_full_target_stats),
                 ('ordered-prefix-constants', scene_ordered_prefix_constants)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
