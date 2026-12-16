import json, sys
from pathlib import Path
import numpy as np  # noqa: F401

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('group-normalization')
groupnorm = ns['groupnorm']

X = [[[0, 2], [4, 6], [10, 12], [14, 16]]]
EPS = 4.0

y1_arr, m1_arr, v1_arr = groupnorm(X, 1, [1, 1, 1, 1], [0, 0, 0, 0], eps=EPS)
y2_arr, m2_arr, v2_arr = groupnorm(X, 2, [1, 1, 1, 1], [0, 0, 0, 0], eps=EPS)
y4_arr, m4_arr, v4_arr = groupnorm(X, 4, [1, 1, 1, 1], [0, 0, 0, 0], eps=EPS)
y2_aff_arr, _, _ = groupnorm(X, 2, [1, 2, 1, 2], [0, 1, 0, 1], eps=EPS)

Y1 = y1_arr.tolist()[0]
Y2 = y2_arr.tolist()[0]
Y4 = y4_arr.tolist()[0]
Y2_AFF = y2_aff_arr.tolist()[0]
M1, V1 = m1_arr.tolist()[0], v1_arr.tolist()[0]
M2, V2 = m2_arr.tolist()[0], v2_arr.tolist()[0]
M4, V4 = m4_arr.tolist()[0], v4_arr.tolist()[0]

ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'group-normalization'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def scene_one_two_four_groups_comparison():
    sc = Scene(bi('Grouping channels into 1, 2, or 4 sets',
                  '把通道分成 1、2、4 组的输出对比'), h=318)

    # Legend at top
    sc.rect('leg-1', 16, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-1t', 30, 29, bi('1 group (8)', '1 组（8 个值）'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-2', 142, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-2t', 156, 29, bi('2 groups (4)', '2 组（4 个值）'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-4', 268, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-4t', 282, 29, bi('4 groups (2)', '4 组（2 个值）'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=162, h=124,
              xlim=(-0.6, 3.6), ylim=(-1.65, 1.45),
              xticks=[], yticks=[-1, 0, 1],
              xlabel='', ylabel=bi('first output', '首位置输出'), shown=False)
    sc.line('zline', ax.X(-0.6), ax.Y(0), ax.X(3.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.text('xl-t', 129, ax.Y(-1.65) + 34, bi('channel 0–3 (var + 4)', '通道 0–3（方差 + 4）'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    for c in range(4):
        cx = ax.X(c)
        sc.line(f'xtk-{c}', cx, ax.Y(-1.65), cx, ax.Y(-1.65) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{c}', cx, ax.Y(-1.65) + 16, str(c), size=13, color=GREY, o=0)
        for tag, off, val, col in [('g1', -12, Y1[c][0], BLUE), ('g2', -4, Y2[c][0], TEAL), ('g4', 4, Y4[c][0], PURPLE)]:
            yv = ax.Y(val)
            sc.rect(f'{tag}-{c}', cx + off, min(yv, y0), 7, abs(y0 - yv),
                    fill=col, fill_opacity=0.84, stroke=col, sw=1.1, rx=1, o=0)

    # Right summary card
    sc.rect('card', 220, 48, 172, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 66, bi('4 channels × 2 spots', '4 个通道 × 2 个位置'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 92, bi(f'1 group: mean {M1[0]:.0f}, var {V1[0]:.0f}', f'1 组：均值 {M1[0]:.0f}，方差 {V1[0]:.0f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 306, 118, bi(f'2 groups: means {M2[0]:.0f},{M2[1]:.0f}', f'2 组：均值 {M2[0]:.0f},{M2[1]:.0f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 306, 144, bi('4 groups: means 1,5,11,15', '4 组：均值 1,5,11,15'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 306, 168, bi(f'4 groups: each var {V4[0]:.0f}', f'4 组：各通道方差 {V4[0]:.0f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 306, 192, bi('Inside 1 sample only', '仅在单条样本内部统计'), size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Group count changes which channel gaps remain',
               '改变分组数会改变保留下来的通道间差异'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 1 group
    s1 = ax.show(1)
    s1.update({
        'leg-1': {'o': 1}, 'leg-1t': {'o': 1},
        'zline': {'o': 1}, 'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    for c in range(4):
        s1[f'xtk-{c}'] = {'o': 1}
        s1[f'xtl-{c}'] = {'o': 1}
        s1[f'g1-{c}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Made-up example: pooling all eight numbers in one group gives shared mean {M1[0]:.0f} and variance {V1[0]:.0f}, keeping the ranking from {sminus(f"{Y1[0][0]:.2f}")} to {Y1[3][0]:.2f}.',
                 f'虚构例子：合为一组时八个数共用均值 {M1[0]:.0f} 与方差 {V1[0]:.0f}，四通道首位置输出从 {sminus(f"{Y1[0][0]:.2f}")} 排到 {Y1[3][0]:.2f}。'), s1)

    # Step 2: 2 groups
    s2 = {'r1': {'fill': BLUE}, 'leg-2': {'o': 1}, 'leg-2t': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for c in range(4):
        s2[f'g1-{c}'] = {'stroke': BLUE}
        s2[f'g2-{c}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Splitting into two channel pairs centers them separately around means {M2[0]:.0f} and {M2[1]:.0f} (variance {V2[0]:.0f}), so both pairs repeat the same pattern.',
                 f'分成两组通道对后，各组分别按均值 {M2[0]:.0f} 与 {M2[1]:.0f}（方差均为 {V2[0]:.0f}）做归一化，两组输出完全重复。'), s2)

    # Step 3: 4 groups
    s3 = {'r2': {'fill': TEAL}, 'leg-4': {'o': 1}, 'leg-4t': {'o': 1},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for c in range(4):
        s3[f'g2-{c}'] = {'stroke': TEAL}
        s3[f'g4-{c}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Using four groups centers every channel on its own mean with variance {V4[0]:.0f}, turning every channel into ({sminus(f"{Y4[0][0]:.2f}")}, {Y4[0][1]:.2f}).',
                 f'分成四组时每个通道只按自身均值与方差 {V4[0]:.0f} 归一化，四个通道全部变成 ({sminus(f"{Y4[0][0]:.2f}")}, {Y4[0][1]:.2f})。'), s3)

    # Step 4: Takeaway
    s4 = {'r3': {'fill': PURPLE}, 'r4': {'fill': PURPLE}, 'r5': {'o': 1}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for c in range(4):
        s4[f'g4-{c}'] = {'stroke': PURPLE}
    sc.change(bi('In this single-sample example, every average stays inside one sample, and changing the group count alters which channel gaps survive.',
                 '在这个单样本例子里，统计量只取自当前样本内部；改变分组数会改变保留哪些通道差异，不只是速度选项。'), s4)

    return sc


def scene_per_channel_affine_and_ln_match():
    sc = Scene(bi('Shared group stats, per-channel tweaks',
                  '同组共享统计量，逐通道独立缩放平移'), h=318)

    # Legend
    sc.rect('leg-u', 16, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-ut', 30, 29, bi('no rescale', '默认不缩放'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-a', 136, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-at', 150, 29, bi('channel tweak', '逐通道调整'), size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.rect('leg-1', 272, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-1t', 286, 29, bi('1-group rule', '单组等价条件'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=162, h=124,
              xlim=(-0.6, 3.6), ylim=(-1.0, 3.6),
              xticks=[], yticks=[0, 1.5, 3],
              xlabel='', ylabel=bi('second output', '第二位置输出'), shown=False)
    sc.line('zline', ax.X(-0.6), ax.Y(0), ax.X(3.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.text('xl-t', 129, ax.Y(-1.0) + 34, bi('channel 0–3 (var + 4)', '通道 0–3（方差 + 4）'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    for c in range(4):
        cx = ax.X(c)
        sc.line(f'xtk-{c}', cx, ax.Y(-1.0), cx, ax.Y(-1.0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{c}', cx, ax.Y(-1.0) + 16, str(c), size=13, color=GREY, o=0)
        vu = Y2[c][1]
        va = Y2_AFF[c][1]
        yu = ax.Y(vu)
        ya = ax.Y(va)
        sc.rect(f'bu-{c}', cx - 12, min(yu, y0), 10, abs(y0 - yu),
                fill=TEAL, fill_opacity=0.82, stroke=TEAL, sw=1.2, rx=1, o=0)
        sc.rect(f'ba-{c}', cx + 2, min(ya, y0), 10, abs(y0 - ya),
                fill=ORANGE, fill_opacity=0.82, stroke=ORANGE, sw=1.2, rx=1, o=0)

    # Right summary card
    sc.rect('card', 220, 48, 172, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 66, bi('2 groups, scales 1,2,1,2', '分 2 组，缩放 1,2,1,2'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 90, bi('0 & 2: (−1, −1/3)', '通道 0 与 2：(−1, −1/3)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 306, 114, bi('base 1 & 3: (1/3, 1)', '默认 1 与 3：(1/3, 1)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 306, 138, bi('tweaked 1 & 3: (5/3, 3)', '调整后 1 与 3：(5/3, 3)'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 306, 164, bi('channel vs spot params', '逐通道参数 对 逐位置参数'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 306, 188, bi('Match needs spot sharing', '等价需位置间共享参数'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Each channel keeps scale & shift; check rules',
               '同组通道各自保留缩放平移；比对接口须核对细节'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Default unit scale & shift
    s1 = ax.show(1)
    s1.update({
        'leg-u': {'o': 1}, 'leg-ut': {'o': 1},
        'zline': {'o': 1}, 'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    for c in range(4):
        s1[f'xtk-{c}'] = {'o': 1}
        s1[f'xtl-{c}'] = {'o': 1}
        s1[f'bu-{c}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('With two groups and default scale 1 and shift 0, channels zero and two end at −1/3 while channels one and three end at 1.',
                 '分成两组且使用默认缩放 1、平移 0 时，零号与二号通道第二位置为 −1/3，一号与三号为 1。'), s1)

    # Step 2: Per-channel scale and shift
    s2 = {'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
          'leg-a': {'o': 1}, 'leg-at': {'o': 1}, 'r3': {'o': 1, 'fill': YELLOW}}
    for c in range(4):
        s2[f'bu-{c}'] = {'stroke': TEAL}
        s2[f'ba-{c}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Giving channels one and three scale 2 and shift 1 lifts their second outputs to {Y2_AFF[1][1]:.0f}, while channels zero and two stay at −1/3.',
                 f'给一号与三号通道设缩放 2、平移 1 后，其第二位置升至 {Y2_AFF[1][1]:.0f}，零号与二号仍保持 −1/3。'), s2)

    # Step 3: 1-group vs LayerNorm condition
    s3 = {'r3': {'fill': ORANGE}, 'leg-1': {'o': 1}, 'leg-1t': {'o': 1},
          'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    for c in range(4):
        s3[f'ba-{c}'] = {'stroke': ORANGE}
    sc.change(bi('One group matches layer normalization only if scale and shift repeat across positions and the small constant and variance rule agree.',
                 '单组归一化只有在层归一化的缩放与平移在各位置间重复、且小常数与方差约定相同时，才与层归一化等价。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Shared group averages still keep per-channel scale and shift; when comparing libraries, check pooled axes, divisor, and evaluation.',
                 '共享组统计量并不强迫共享逐通道缩放平移；比对不同库时，须一并核对统计范围、方差分母与评估模式。'), {
        'r4': {'fill': WHITE}, 'r5': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('one-two-four-groups-comparison', scene_one_two_four_groups_comparison),
                 ('per-channel-affine-and-ln-match', scene_per_channel_affine_and_ln_match)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
