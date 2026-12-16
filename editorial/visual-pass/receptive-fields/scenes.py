import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('receptive-fields')
trace_network = ns['trace_network']

r_stride = trace_network(list(range(8)), [([1, 1, 1], 2, 1, 1), ([1, 1], 1, 1, 0)])
r_dilate = trace_network(list(range(7)), [([1, 1], 1, 2, 0)] * 2)
r_binom = trace_network(list(range(1, 8)), [([1, 2, 1], 1, 1, 0)] * 3)
r_cancel = trace_network([1, 2, 3], [([1, 1], 1, 1, 0), ([1, -1], 1, 1, 0)])

D_STRIDE = [int(c) for c in r_stride['coefficients'][0][:5]]
D_DILATE = [int(c) for c in r_dilate['coefficients'][0][:5]]
D_BINOM = [int(c) for c in r_binom['coefficients'][0]]
D_CANCEL = [int(c) for c in r_cancel['coefficients'][0]]

ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'receptive-fields'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def fmt_list(vals, sep=', '):
    return sep.join(sminus(v) for v in vals)


def scene_strided_boundary_and_dilation_holes():
    sc = Scene(bi('Span 5: boundary padding vs dilation holes',
                  '跨度均为 5：边界填充与膨胀空洞'), h=318)

    # Legend (revealed per step): BLUE = strided boundary, TEAL = dilation holes
    sc.rect('leg-s', 24, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-st', 38, 29, bi('strided boundary', '步幅边界'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-d', 178, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-dt', 192, 29, bi('dilation holes', '膨胀空洞'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=44, y=54, w=170, h=124,
              xlim=(-1.6, 4.6), ylim=(0, 2.5),
              xticks=[], yticks=[0, 1, 2],
              xlabel='', ylabel=bi('∂y₀ / ∂xᵢ', '输入导数'), shown=False)
    sc.text('xl-t', 129, ax.Y(0) + 34, bi('input position i', '输入位置 i'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    xm1 = ax.X(-1)
    sc.line('xtk-m1', xm1, y0, xm1, y0 + 4, color=GREY, sw=1.1, o=0)
    sc.text('xtl-m1', xm1, y0 + 16, '−1', size=13, color=GREY, o=0)
    sc.rect('pad-box', xm1 - 9, ax.Y(1.0), 18, y0 - ax.Y(1.0),
            fill='none', stroke=GREY, sw=1.2, dash='3 2', rx=2, o=0)
    sc.text('pad-lbl', xm1, ax.Y(1.0) - 6, bi('pad', '填充'), size=13, color=GREY, o=0)

    for i in range(5):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 16, f'x{i}', size=13, color=GREY, o=0)
        vs = D_STRIDE[i]
        vd = D_DILATE[i]
        if vs > 0:
            ys = ax.Y(vs)
            sc.rect(f'bs-{i}', cx - 9, ys, 8, y0 - ys,
                    fill=BLUE, fill_opacity=0.84, stroke=BLUE, sw=1.2, rx=1, o=0)
        if vd > 0:
            yd = ax.Y(vd)
            sc.rect(f'bd-{i}', cx + 1, yd, 8, y0 - yd,
                    fill=TEAL, fill_opacity=0.84, stroke=TEAL, sw=1.2, rx=1, o=0)
        else:
            sc.circle(f'hd-{i}', cx + 5, y0 - 6, 3.5, fill='none', stroke=TEAL, sw=1.3, o=0)

    # Right summary card
    sc.rect('card', 224, 48, 166, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('first output y₀', '首输出 y₀ 对比'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 90, bi(f'span {r_stride["span"]}, left {sminus(r_stride["left"])}',
                              f'跨度 {r_stride["span"]}, 左端 {sminus(r_stride["left"])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 114, bi(f'obs 0..3, y₀ = {r_stride["values"][0]}',
                              f'观测 0..3, y₀ = {r_stride["values"][0]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 307, 140, bi(f'span {r_dilate["span"]}, left {r_dilate["left"]}',
                              f'跨度 {r_dilate["span"]}, 左端 {r_dilate["left"]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 307, 164, bi(f'uses 0,2,4, y₀ = {r_dilate["values"][0]}',
                              f'用 0,2,4, y₀ = {r_dilate["values"][0]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 307, 190, bi('holes at x1, x3', '空洞在 x1, x3'), size=13, color=TEAL, weight=700, o=0)

    # Takeaway bar (en and zh say the same thing; no 采样位置)
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Same span 5, different observed support',
               '同为跨度 5，观测支持不同'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Strided boundary (both en and zh list derivatives 1, 2, 1, 1)
    d_str_en = fmt_list(D_STRIDE[:4], ', ')
    d_str_zh = fmt_list(D_STRIDE[:4], '、')
    s1 = ax.show(1)
    s1.update({
        'leg-s': {'o': 1}, 'leg-st': {'o': 1},
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-m1': {'o': 1}, 'xtl-m1': {'o': 1}, 'pad-box': {'o': 1, 'stroke': YELLOW}, 'pad-lbl': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bs-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Strided boundary gives span {r_stride["span"]}, jump {r_stride["jump"]}, left {sminus(r_stride["left"])}: −1 is padding, so observed support is 0..3 with derivatives {d_str_en} (y₀ = {r_stride["values"][0]}).',
                 f'步幅边界链跨度 {r_stride["span"]}、间距 {r_stride["jump"]}、左端 {sminus(r_stride["left"])}：−1 为填充，观测支持为 0..3，导数为 {d_str_zh}（y₀ = {r_stride["values"][0]}）。'), s1)

    # Step 2: Dilation holes (active taps 0, 2, 4)
    d_dil_act = [D_DILATE[0], D_DILATE[2], D_DILATE[4]]
    s2 = {'pad-box': {'stroke': GREY}, 'pad-lbl': {'fill': GREY},
          'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
          'leg-d': {'o': 1}, 'leg-dt': {'o': 1},
          'xtk-4': {'o': 1}, 'xtl-4': {'o': 1},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'bs-{i}'] = {'stroke': BLUE}
    for i in (0, 2, 4):
        s2[f'bd-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Two dilation-2 two-tap layers also have span {r_dilate["span"]} (left {r_dilate["left"]}), but tap positions 0, 2, 4 with derivatives {fmt_list(d_dil_act, ", ")} (first output {r_dilate["values"][0]}).',
                 f'两层膨胀率 2 的两点核跨度同为 {r_dilate["span"]}（左端 {r_dilate["left"]}），只采样 0、2、4，导数为 {fmt_list(d_dil_act, "、")}（首输出 {r_dilate["values"][0]}）。'), s2)

    # Step 3: Highlight holes at x1, x3
    s3 = {'r3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in (0, 2, 4):
        s3[f'bd-{i}'] = {'stroke': TEAL}
    for i in (1, 3):
        s3[f'hd-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Positions 1 and 3 sit inside [0, 4] yet have derivative 0 and are absent from potential inputs [0, 2, 4].',
                 '位置 1 与 3 虽落在区间 [0, 4] 内，导数为 0，也不在潜在输入 [0, 2, 4] 中。'), s3)

    # Step 4: Takeaway (matches bar text)
    s4 = {'r5': {'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in (1, 3):
        s4[f'hd-{i}'] = {'stroke': TEAL}
    sc.change(bi('Same span 5, different observed support: padding leaves −1 unobserved and dilation 2 skips positions 1 and 3.',
                 '同为跨度 5，观测支持不同：填充使 −1 不属于观测输入，膨胀率 2 跳过位置 1 和 3。'), s4)

    return sc


def scene_binomial_influence_and_cancellation():
    sc = Scene(bi('Uneven center weight vs path cancellation',
                  '中心权重集中与路径抵消'), h=326)

    # Legend: PURPLE = binomial (1,2,1)^3, ORANGE = cancellation (1,1)->(1,-1)
    sc.rect('leg-b', 20, 18, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-bt', 34, 27, bi('3×(1,2,1)', '三层 (1,2,1)'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('leg-c', 152, 18, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-ct', 166, 27, bi('(1,1) then (1,−1)', '(1,1) 接 (1,−1)'), size=13, color=ORANGE, weight=700, anchor='start', o=0)

    # Top panel: Binomial derivatives (0..22)
    ax1 = Axes(sc, 'ax1', x=48, y=50, w=164, h=58,
               xlim=(-0.6, 6.6), ylim=(0, 23.0),
               xticks=[], yticks=[0, 10, 20],
               xlabel='', ylabel='', shown=False)
    sc.text('yl-1', 48, 42, '∂y₀/∂xᵢ', size=13, color=GREY, anchor='start', o=0)
    y0_1 = ax1.Y(0)
    for i in range(7):
        cx = ax1.X(i)
        sc.line(f'xtk1-{i}', cx, y0_1, cx, y0_1 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl1-{i}', cx, y0_1 + 15, f'{i}', size=13, color=GREY, o=0)
        vb = D_BINOM[i]
        yb = ax1.Y(vb)
        sc.rect(f'bb-{i}', cx - 6, yb, 12, y0_1 - yb,
                fill=PURPLE, fill_opacity=0.84, stroke=PURPLE, sw=1.2, rx=1, o=0)
    sc.text('xl-1', 130, y0_1 + 31, bi('input position i', '输入位置 i'), size=13, color=GREY, o=0)
    sc.text('lbl-20', ax1.X(3) + 18, ax1.Y(20) + 5, str(D_BINOM[3]), size=13, color=YELLOW, weight=700, o=0)

    # Bottom panel: Cancellation derivatives (-1.4..1.4) so ±1 bars are clearly readable!
    ax2 = Axes(sc, 'ax2', x=48, y=160, w=164, h=52,
               xlim=(-0.6, 2.6), ylim=(-1.4, 1.4),
               xticks=[], yticks=[-1, 0, 1],
               xlabel='', ylabel='', shown=False)
    sc.line('zline2', ax2.X(-0.6), ax2.Y(0), ax2.X(2.6), ax2.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.text('xl-t', 130, ax2.Y(-1.4) + 32, bi('input position i', '输入位置 i'), size=13, color=GREY, o=0)
    y0_2 = ax2.Y(0)
    for i, vc in enumerate(D_CANCEL):
        cx = ax2.X(i)
        sc.line(f'xtk2-{i}', cx, ax2.Y(-1.4), cx, ax2.Y(-1.4) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl2-{i}', cx, ax2.Y(-1.4) + 15, f'{i}', size=13, color=GREY, o=0)
        if vc > 0:
            yc = ax2.Y(vc)
            sc.rect(f'bc-{i}', cx - 10, yc, 20, y0_2 - yc, fill=ORANGE, fill_opacity=0.85, stroke=ORANGE, sw=1.2, rx=2, o=0)
        elif vc < 0:
            yc = ax2.Y(vc)
            sc.rect(f'bc-{i}', cx - 10, y0_2, 20, yc - y0_2, fill=ORANGE, fill_opacity=0.85, stroke=ORANGE, sw=1.2, rx=2, o=0)
        else:
            sc.circle(f'bc-{i}', cx, y0_2, 4.0, fill=ORANGE, stroke=YELLOW, sw=1.3, o=0)

    # Right summary card
    sc.rect('card', 224, 46, 166, 166, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 64, bi('actual ∂y₀ / ∂xᵢ', '实际输入导数'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 88, fmt_list(D_BINOM, ','), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 307, 112, bi(f'center {D_BINOM[3]} vs end {D_BINOM[0]}', f'中心 {D_BINOM[3]} 对端点 {D_BINOM[0]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 307, 140, bi(f'cancel (y₀={sminus(r_cancel["values"][0])}): {fmt_list(D_CANCEL)}',
                               f'抵消 (y₀={sminus(r_cancel["values"][0])}): {fmt_list(D_CANCEL)}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 307, 164, bi('potential support 0..2', '潜在支持 0..2'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r5', 307, 190, bi('x1 paths: +1−1 = 0', 'x1 路径: +1−1 = 0'), size=13, color=ORANGE, weight=700, o=0)

    # Takeaway bar (2 lines matching step 4 & batch-59 wording)
    sc.rect('bar', 16, 256, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 275,
            bi('In these chains, connected inputs do not',
               '在这些链中，连通输入并非等权贡献；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 293,
            bi('contribute equally: center weight & cancellation',
               '导数反映中心权重集中与路径抵消'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Binomial panel
    s1 = ax1.show(1)
    s1.update({
        'leg-b': {'o': 1}, 'leg-bt': {'o': 1}, 'yl-1': {'o': 1}, 'xl-1': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    for i in range(7):
        s1[f'xtk1-{i}'] = {'o': 1}
        s1[f'xtl1-{i}'] = {'o': 1}
        s1[f'bb-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Three (1, 2, 1) kernels span 7 inputs (0..6) with derivatives {fmt_list(D_BINOM)} and first output {r_binom["values"][0]}.',
                 f'三个 (1, 2, 1) 核跨度 7（位置 0..6），输入导数为 {fmt_list(D_BINOM)}，首输出 {r_binom["values"][0]}。'), s1)

    # Step 2: Contrast center (20) vs endpoints (1)
    s2 = {'r1': {'fill': PURPLE}, 'r2': {'o': 1, 'fill': YELLOW}, 'lbl-20': {'o': 1}}
    for i in range(7):
        s2[f'bb-{i}'] = {'stroke': YELLOW if i in (0, 3, 6) else PURPLE}
    sc.change(bi(f'Position 3 has derivative {D_BINOM[3]} while endpoints 0 and 6 have derivative {D_BINOM[0]}, making the center twenty times as sensitive.',
                 f'中心位置 3 的导数为 {D_BINOM[3]}，两端位置 0 与 6 的导数为 {D_BINOM[0]}，中心敏感度是端点的 20 倍。'), s2)

    # Step 3: Cancellation panel (1, 0, -1)
    s3 = ax2.show(1)
    s3.update({
        'r2': {'fill': PURPLE}, 'lbl-20': {'fill': PURPLE},
        'leg-c': {'o': 1}, 'leg-ct': {'o': 1},
        'zline2': {'o': 1}, 'xl-t': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })
    for i in range(7):
        s3[f'bb-{i}'] = {'stroke': PURPLE}
    for i in range(3):
        s3[f'xtk2-{i}'] = {'o': 1}
        s3[f'xtl2-{i}'] = {'o': 1}
        s3[f'bc-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'With (1, 1) then (1, −1) on [1, 2, 3], potential support is [0, 1, 2] (y₀ = {sminus(r_cancel["values"][0])}), yet opposite paths cancel position 1 to 0 ({fmt_list(D_CANCEL)}).',
                 f'(1,1) 接 (1,−1) 作用于 [1,2,3]，潜在支持 [0,1,2]（y₀={sminus(r_cancel["values"][0])}），相反路径使位置 1 抵消为 0（{fmt_list(D_CANCEL)}）。'), s3)

    # Step 4: Takeaway (matches bar & batch-59 wording)
    s4 = {'r3': {'fill': ORANGE}, 'r4': {'fill': ORANGE}, 'r5': {'fill': ORANGE},
          'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1}}
    for i in range(3):
        s4[f'bc-{i}'] = {'stroke': ORANGE}
    sc.change(bi('In these chains, connected inputs do not contribute equally: input derivatives show uneven center sensitivity and cancellation.',
                 '在这些链中，连通输入并非等权贡献：输入导数反映不均匀的中心权重与路径抵消。'), s4)

    return sc


for name, fn in [('strided-boundary-and-dilation-holes', scene_strided_boundary_and_dilation_holes),
                 ('binomial-influence-and-cancellation', scene_binomial_influence_and_cancellation)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
