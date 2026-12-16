import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('layer-normalization')
layernorm = ns['layernorm']

X = [[[1, 2, 3], [11, 12, 13]], [[2, 4, 6], [4, 8, 12]]]
EPS = 1.0 / 3.0

z_feat_arr, m_feat_arr, v_feat_arr = layernorm(X, (3,), [1, 1, 1], [0, 0, 0], eps=EPS)
z_wide_arr, m_wide_arr, v_wide_arr = layernorm(X, (2, 3), [[1, 1, 1], [1, 1, 1]], [[0, 0, 0], [0, 0, 0]], eps=EPS)

z_feat_ex0 = z_feat_arr.tolist()[0][0] + z_feat_arr.tolist()[0][1]
z_wide_ex0 = z_wide_arr.tolist()[0][0] + z_wide_arr.tolist()[0][1]

m_feat_0 = [m_feat_arr.tolist()[0][0][0], m_feat_arr.tolist()[0][1][0]]
m_wide_0 = m_wide_arr.tolist()[0][0][0]
v_wide_0 = v_wide_arr.tolist()[0][0][0]

# Exact normalized empirical variance v / (v + eps) for x=(1,2,3) at eps=1/3
v_base_f = F(2, 3)
eps_f = F(1, 3)
emp_var_f = v_base_f / (v_base_f + eps_f)  # 2/3

# Figure 2: offset, scaling, and singleton collapse
z_base = layernorm([[1, 2, 3]], (3,), [1, 1, 1], [0, 0, 0], eps=EPS)[0].tolist()[0]
z_shift = layernorm([[11, 12, 13]], (3,), [1, 1, 1], [0, 0, 0], eps=EPS)[0].tolist()[0]
z_scale = layernorm([[2, 4, 6]], (3,), [1, 1, 1], [0, 0, 0], eps=EPS)[0].tolist()[0]
z_single = layernorm([[7]], (1,), [1], [0], eps=EPS)[0].tolist()[0]
y_single = layernorm([[7]], (1,), [3], [2], eps=EPS)[0].tolist()[0]

assert all(abs(a - b) < 1e-12 for a, b in zip(z_base, z_shift))
assert abs(z_single[0]) < 1e-12 and abs(y_single[0] - 2.0) < 1e-12

ORANGE = '#ffa657'
CYAN = '#39c5cf'
OUT = R / 'public' / 'anim' / 'layer-normalization'
dims = {}


def scene_feature_only_vs_time_feature_slice():
    sc = Scene(bi('Rescale each step alone, or together?',
                  '按单步缩放，还是整段一起缩放？'), h=318)

    sc.rect('leg-f', 24, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ft', 38, 29, bi('one step at a time', '按单步重标'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-tf', 196, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-tft', 210, 29, bi('both steps together', '两步合并重标'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(-0.6, 5.6), ylim=(-1.55, 1.55),
              xticks=[], yticks=[-1, 0, 1],
              xlabel='', ylabel=bi('rescaled', '重标值'), shown=False)
    sc.line('zline', ax.X(-0.6), ax.Y(0), ax.X(5.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.line('sep', ax.X(2.5), ax.Y(-1.55), ax.X(2.5), ax.Y(1.55), color=DIM, sw=1.0, dash='2 3', o=0)
    sc.text('xl-t0', ax.X(1.0), ax.Y(-1.55) + 18, bi('step 0', '位置 0'), size=13, color=GREY, o=0)
    sc.text('xl-t1', ax.X(4.0), ax.Y(-1.55) + 18, bi('step 1', '位置 1'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    for i in range(6):
        cx = ax.X(i)
        vf = z_feat_ex0[i]
        vw = z_wide_ex0[i]
        yf = ax.Y(vf)
        yw = ax.Y(vw)
        if abs(y0 - yf) > 0.5:
            sc.rect(f'bf-{i}', cx - 9, min(yf, y0), 8, abs(y0 - yf),
                    fill=BLUE, fill_opacity=0.82, stroke=BLUE, sw=1.1, rx=1, o=0)
        else:
            sc.line(f'bf-{i}', cx - 9, y0, cx - 1, y0, color=BLUE, sw=2.6, o=0)
        sc.rect(f'bw-{i}', cx + 1, min(yw, y0), 8, abs(y0 - yw),
                fill=TEAL, fill_opacity=0.82, stroke=TEAL, sw=1.1, rx=1, o=0)

    # Right summary card
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('(1,2,3) & (11,12,13)', '(1,2,3) 与 (11,12,13)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 90, bi(f'per step: avg {m_feat_0[0]:.0f}, {m_feat_0[1]:.0f}', f'按单步: 均值 {m_feat_0[0]:.0f}, {m_feat_0[1]:.0f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 114, bi('6 learned knobs', '6 个可学参数'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 307, 140, bi(f'together: avg {m_wide_0:.0f}', f'两步合并: 均值 {m_wide_0:.0f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 307, 164, bi('12 learned knobs', '12 个可学参数'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 307, 190, bi('uses only this item', '只用当前这条样本'), size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('The chosen slice sets averages and knob count',
               '所选范围决定均值计算与参数个数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Per-step feature rescaling
    s1 = ax.show(1)
    s1.update({
        'leg-f': {'o': 1}, 'leg-ft': {'o': 1},
        'zline': {'o': 1}, 'sep': {'o': 1}, 'xl-t0': {'o': 1}, 'xl-t1': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    for i in range(6):
        s1[f'bf-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Made-up example: rescaling each step alone subtracts its own average ({m_feat_0[0]:.0f}, then {m_feat_0[1]:.0f}), so both look the same (6 learned scale-and-shift knobs).',
                 f'在这个虚构例子里，按单步分别重标会各自减去均值（{m_feat_0[0]:.0f} 和 {m_feat_0[1]:.0f}），两步变成一模一样的高低；共 6 个可学参数（缩放与平移）。'), s1)

    # Step 2: Joint rescaling across both steps
    s2 = {'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
          'leg-tf': {'o': 1}, 'leg-tft': {'o': 1},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(6):
        s2[f'bf-{i}'] = {'stroke': BLUE}
        s2[f'bw-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Rescaling both steps together shares one average ({m_wide_0:.0f}), keeping step 0 below zero and step 1 above, with 12 learned knobs.',
                 f'把两步合并重标则共用均值 {m_wide_0:.0f}，保留了位置 0 为负、位置 1 为正的高低差，可学参数变成 12 个。'), s2)

    # Step 3: Local to each example
    s3 = {'r3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(6):
        s3[f'bw-{i}'] = {'stroke': TEAL}
    sc.change(bi('Either way, each item uses only its own numbers (when the batch axis is kept separate), so other items do not change it.',
                 '无论哪种方式，只要不跨样本归约，每条样本都只用自己的数值，同批其他样本不会影响它。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Which axes you group decides what offsets survive, how many knobs you learn, and whether past and future steps mix together.',
                 '把哪些维度划进同一组，决定了高低差能否保留、要学多少参数，以及过去与未来的步骤会不会混在一起。'), {
        'r5': {'fill': WHITE}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_offset_scale_and_singleton_collapse():
    sc = Scene(bi('What layer normalization erases from an input',
                  '层归一化会抹掉输入的哪些信息'), h=318)

    sc.rect('leg-sh', 18, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-sht', 32, 29, bi('shift +10', '整体 +10'), size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.rect('leg-sc', 128, 20, 10, 10, fill=CYAN, rx=2, o=0)
    sc.text('leg-sct', 142, 29, bi('double 2x', '放大两倍 2x'), size=13, color=CYAN, weight=700, anchor='start', o=0)
    sc.rect('leg-sg', 250, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-sgt', 264, 29, bi('one value [7]', '单个数 [7]'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 1.48),
              xticks=[], yticks=[0, 0.5, 1.0],
              xlabel='', ylabel=bi('last value', '末尾重标值'), shown=False)
    sc.text('xl-t', 130, ax.Y(0) + 36, bi('input case (ε = 1/3)', '输入情形（ε = 1/3）'), size=13, color=GREY, o=0)

    bars = [
        (0, bi('x', 'x '), z_base[2], f'{z_base[2]:.1f}', ORANGE),
        (1, bi('x+10', 'x+10 '), z_shift[2], f'{z_shift[2]:.1f}', ORANGE),
        (2, bi('2x', '2x '), z_scale[2], f'≈{z_scale[2]:.3f}', CYAN),
        (3, bi('[7]', '[7] '), z_single[0], f'{z_single[0]:.0f}', PURPLE),
    ]
    for i, lbl, val, txt, col in bars:
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        if ax.Y(0) - yv > 0.5:
            sc.rect(f'b-{i}', cx - 13, yv, 26, ax.Y(0) - yv,
                    fill=col, fill_opacity=0.82, stroke=col, sw=1.2, rx=2, o=0)
        else:
            sc.line(f'b-{i}', cx - 13, ax.Y(0), cx + 13, ax.Y(0), color=col, sw=3.0, o=0)
        sc.text(f'l-{i}', cx, yv - 8, txt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 222, 48, 170, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 68, bi('x = (1, 2, 3), ε = 1/3', 'x = (1, 2, 3)，ε = 1/3'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 94, bi('x & x+10 → (−1, 0, 1)', 'x 与 x+10 → (−1, 0, 1)'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r2', 307, 120, bi(f'2x last → {z_scale[2]:.3f}', f'2x 末尾 → {z_scale[2]:.3f}'), size=13, color=CYAN, weight=700, o=0)
    sc.text('r3', 307, 146, bi(f'variance = {emp_var_f}', f'归一化方差 = {emp_var_f}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 307, 174, bi(f'[7] → 0, out = {y_single[0]:.0f}', f'[7] → 0，输出 = {y_single[0]:.0f}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Erases shifts and flat slices: not reversible',
               '抹掉整体偏移，常数切片塌缩：不可逆'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Offset invariance
    s1 = ax.show(1)
    s1.update({
        'leg-sh': {'o': 1}, 'leg-sht': {'o': 1},
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In this made-up example (ε = 1/3), adding 10 to every entry shifts the average by 10 too, so centering gives the same result.',
                 '在这个虚构例子里（ε = 1/3），每个数都加 10 会让均值也加 10，减去均值后结果丝毫不变。'), s1)

    # Step 2: Positive ε breaks exact scale invariance
    sc.change(bi(f'Doubling x nudges the last entry from {z_base[2]:.1f} to about {z_scale[2]:.3f}, because the safety term ε = 1/3 stays fixed (variance {emp_var_f}).',
                 f'把 x 翻倍会让末尾值从 {z_base[2]:.1f} 变到约 {z_scale[2]:.3f}，因为防除零项 ε = 1/3 不随输入放大（方差为 {emp_var_f}）。'), {
        'b-0': {'stroke': ORANGE}, 'l-0': {'fill': ORANGE},
        'b-1': {'stroke': ORANGE}, 'l-1': {'fill': ORANGE}, 'r1': {'fill': ORANGE},
        'leg-sc': {'o': 1}, 'leg-sct': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1}, 'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: One-feature slice collapses to 0 -> output 2
    sc.change(bi(f'With a single number [7], subtracting its own average leaves 0, so the final output is just the learned shift {y_single[0]:.0f}.',
                 f'如果切片里只有一个数 [7]，减去它自己就变成 0，最终输出只剩学到的偏移量 {y_single[0]:.0f}，原值完全丢失。'), {
        'b-2': {'stroke': CYAN}, 'l-2': {'fill': CYAN}, 'r2': {'fill': CYAN}, 'r3': {'fill': WHITE},
        'leg-sg': {'o': 1}, 'leg-sgt': {'o': 1},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1}, 'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Centering throws away overall shifts and flattens constant slices, so you cannot recover every original input afterward.',
                 '减去均值会丢掉整体高低，常数切片也会塌成一个固定值，因此事后没法反推出所有原始输入。'), {
        'b-3': {'stroke': PURPLE}, 'l-3': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('feature-only-vs-time-feature-slice', scene_feature_only_vs_time_feature_slice),
                 ('offset-scale-and-singleton-collapse', scene_offset_scale_and_singleton_collapse)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
