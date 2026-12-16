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
    sc = Scene(bi('Same 5-slot reach, different inputs touched',
                  '同样跨 5 格，真正碰到的输入位置却不同'), h=318)

    # Legend (revealed per step): BLUE = padded step-2, TEAL = spaced taps
    sc.rect('leg-s', 20, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-st', 34, 29, bi('padded step-2', '带补位跳步链'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-d', 176, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-dt', 190, 29, bi('spaced taps (skip 1)', '隔格取值链'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=44, y=54, w=168, h=124,
              xlim=(-1.6, 4.6), ylim=(0, 2.5),
              xticks=[], yticks=[0, 1, 2],
              xlabel='', ylabel=bi('pull on y₀', '对 y₀ 影响'), shown=False)
    sc.text('xl-t', 128, ax.Y(0) + 34, bi('input slot i', '输入位置 i'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    xm1 = ax.X(-1)
    sc.line('xtk-m1', xm1, y0, xm1, y0 + 4, color=GREY, sw=1.1, o=0)
    sc.text('xtl-m1', xm1, y0 + 16, '−1', size=13, color=GREY, o=0)
    sc.rect('pad-box', xm1 - 9, ax.Y(1.0), 18, y0 - ax.Y(1.0),
            fill='none', stroke=GREY, sw=1.2, dash='3 2', rx=2, o=0)
    sc.text('pad-lbl', xm1, ax.Y(1.0) - 6, bi('pad', '补位'), size=13, color=GREY, o=0)

    for i in range(5):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 16, f'x_{i}', size=13, color=GREY, o=0)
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
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('first output y₀', '首个输出 y₀ 对比'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 90, bi(f'span {r_stride["span"]}, starts {sminus(r_stride["left"])}',
                              f'跨度 {r_stride["span"]}，起点 {sminus(r_stride["left"])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 114, bi(f'real 0..3, y₀ = {r_stride["values"][0]}',
                              f'实测 0..3，y₀ = {r_stride["values"][0]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 307, 140, bi(f'span {r_dilate["span"]}, starts {r_dilate["left"]}',
                              f'跨度 {r_dilate["span"]}，起点 {r_dilate["left"]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 307, 164, bi(f'uses 0,2,4, y₀ = {r_dilate["values"][0]}',
                              f'只用 0,2,4，y₀ = {r_dilate["values"][0]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 307, 190, bi('skips x₁ and x₃', '跳过 x₁ 与 x₃'), size=13, color=TEAL, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Same 5-slot span, different real inputs used',
               '外框同样跨 5 格，真正用到的输入却不同'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Strided boundary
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
    sc.change(bi(f'In this padded chain, y₀ spans {r_stride["span"]} slots starting at {sminus(r_stride["left"])}. Slot −1 is just zero padding, so only real slots x₀ to x₃ feed into y₀ = {r_stride["values"][0]}.',
                 f'在这条带补位的链里，y₀ 跨 {r_stride["span"]} 格（从 {sminus(r_stride["left"])} 开始）；但 −1 是补零格，真正参与的只有 x₀ 到 x₃（y₀ = {r_stride["values"][0]}）。'), s1)

    # Step 2: Dilation holes (active taps 0, 2, 4)
    s2 = {'pad-box': {'stroke': GREY}, 'pad-lbl': {'fill': GREY},
          'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
          'leg-d': {'o': 1}, 'leg-dt': {'o': 1},
          'xtk-4': {'o': 1}, 'xtl-4': {'o': 1},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'bs-{i}'] = {'stroke': BLUE}
    for i in (0, 2, 4):
        s2[f'bd-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Stacking two spaced filters (skipping every other slot) also spans {r_dilate["span"]} slots from {r_dilate["left"]}, reaching x₀, x₂, and x₄ to give y₀ = {r_dilate["values"][0]}.',
                 f'叠两层隔一格取值的窗口，外框同样从 {r_dilate["left"]} 起跨 {r_dilate["span"]} 格，只用到 x₀、x₂、x₄（y₀ = {r_dilate["values"][0]}）。'), s2)

    # Step 3: Highlight holes at x1, x3
    s3 = {'r3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in (0, 2, 4):
        s3[f'bd-{i}'] = {'stroke': TEAL}
    for i in (1, 3):
        s3[f'hd-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Slots x₁ and x₃ sit right inside that 0-to-4 window, yet neither filter ever touches them—they are blind spots with 0 pull.',
                 'x₁ 与 x₃ 虽然夹在 0 到 4 的外框中间，却根本没被连上，影响力为 0（形成空洞）。'), s3)

    # Step 4: Takeaway
    s4 = {'r5': {'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in (1, 3):
        s4[f'hd-{i}'] = {'stroke': TEAL}
    sc.change(bi('Window width alone does not tell you which inputs matter: both span 5 slots, yet one hangs over padding and the other leaves holes.',
                 '光看窗口跨度为 5 并不够：一条链有一格落在补位上，另一条链则在中间留出了空洞。'), s4)

    return sc


def scene_binomial_influence_and_cancellation():
    sc = Scene(bi('Center-heavy pull and canceling middle paths',
                  '中心影响远大于两端，中间路径还会相抵'), h=326)

    # Legend: PURPLE = binomial (1,2,1)^3, ORANGE = cancellation (1,1)->(1,-1)
    sc.rect('leg-b', 18, 18, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-bt', 32, 27, bi('three (1,2,1) layers', '三层 (1,2,1)'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('leg-c', 182, 18, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-ct', 196, 27, bi('(1,1) then (1,−1)', '(1,1) 后接 (1,−1)'), size=13, color=ORANGE, weight=700, anchor='start', o=0)

    # Top panel: Binomial derivatives (0..22)
    ax1 = Axes(sc, 'ax1', x=48, y=50, w=164, h=58,
               xlim=(-0.6, 6.6), ylim=(0, 23.0),
               xticks=[], yticks=[0, 10, 20],
               xlabel='', ylabel='', shown=False)
    sc.text('yl-1', 48, 42, bi('pull on y₀', '对 y₀ 影响'), size=13, color=GREY, anchor='start', o=0)
    y0_1 = ax1.Y(0)
    for i in range(7):
        cx = ax1.X(i)
        sc.line(f'xtk1-{i}', cx, y0_1, cx, y0_1 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl1-{i}', cx, y0_1 + 15, f'{i}', size=13, color=GREY, o=0)
        vb = D_BINOM[i]
        yb = ax1.Y(vb)
        sc.rect(f'bb-{i}', cx - 6, yb, 12, y0_1 - yb,
                fill=PURPLE, fill_opacity=0.84, stroke=PURPLE, sw=1.2, rx=1, o=0)
    sc.text('xl-1', 130, y0_1 + 31, bi('input slot i', '输入位置 i'), size=13, color=GREY, o=0)
    sc.text('lbl-20', ax1.X(3) + 18, ax1.Y(20) + 5, str(D_BINOM[3]), size=13, color=YELLOW, weight=700, o=0)

    # Bottom panel: Cancellation derivatives (-1.4..1.4)
    ax2 = Axes(sc, 'ax2', x=48, y=160, w=164, h=52,
               xlim=(-0.6, 2.6), ylim=(-1.4, 1.4),
               xticks=[], yticks=[-1, 0, 1],
               xlabel='', ylabel='', shown=False)
    sc.line('zline2', ax2.X(-0.6), ax2.Y(0), ax2.X(2.6), ax2.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.text('xl-t', 130, ax2.Y(-1.4) + 32, bi('input slot i', '输入位置 i'), size=13, color=GREY, o=0)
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
    sc.rect('card', 222, 46, 170, 166, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 64, bi('pull on y₀', '各位置实际影响'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 88, fmt_list(D_BINOM, ','), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 307, 112, bi(f'center {D_BINOM[3]} vs end {D_BINOM[0]}', f'中心 {D_BINOM[3]} 对两端 {D_BINOM[0]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 307, 140, bi(f'cancel (y₀={sminus(r_cancel["values"][0])}): {fmt_list(D_CANCEL)}',
                               f'相抵 (y₀={sminus(r_cancel["values"][0])}): {fmt_list(D_CANCEL)}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 307, 164, bi('wired to slots 0..2', '结构连上 0..2'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r5', 307, 190, bi('slot 1: +1 − 1 = 0', '位置 1: +1 − 1 = 0'), size=13, color=ORANGE, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 256, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 275,
            bi('Connected inputs do not pull equally on the output:',
               '连进窗口的各个输入对输出并非平分秋色：'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 293,
            bi('paths pile up in the center, or even cancel to zero',
               '多条路径会向中心集中，甚至正负相抵归零'),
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
    sc.change(bi(f'Stacking three (1, 2, 1) filters reaches seven input slots, with paths piling up toward the middle (purple bars; y₀ = {r_binom["values"][0]}).',
                 f'连叠三层 (1, 2, 1) 窗口会覆盖七个输入位置，路径越往中间叠加越多（紫柱；y₀ = {r_binom["values"][0]}）。'), s1)

    # Step 2: Contrast center (20) vs endpoints (1)
    s2 = {'r1': {'fill': PURPLE}, 'r2': {'o': 1, 'fill': YELLOW}, 'lbl-20': {'o': 1, 'fill': YELLOW}}
    for i in range(7):
        s2[f'bb-{i}'] = {'stroke': YELLOW if i in (0, 3, 6) else PURPLE}
    sc.change(bi(f'Middle slot x₃ has pull {D_BINOM[3]} while end slots x₀ and x₆ have pull {D_BINOM[0]}—the center is {D_BINOM[3]} times as influential as either edge.',
                 f'中间 x₃ 的影响力高达 {D_BINOM[3]}，两端 x₀ 与 x₆ 只有 {D_BINOM[0]}：中心敏感度是边缘的 {D_BINOM[3]} 倍。'), s2)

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
    sc.change(bi('Now follow a sum filter with a difference filter: all three slots wire into y₀, yet the +1 and −1 paths from middle x₁ cancel to 0.',
                 '再把求和窗口接上求差窗口：三个位置都连向 y₀，但中间 x₁ 的 +1 与 −1 两条路径正好抵消为 0。'), s3)

    # Step 4: Takeaway
    s4 = {'r3': {'fill': ORANGE}, 'r4': {'fill': ORANGE}, 'r5': {'fill': ORANGE},
          'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1}}
    for i in range(3):
        s4[f'bc-{i}'] = {'stroke': ORANGE}
    sc.change(bi('In these small chains, inputs inside a window do not share equal weight: paths concentrate in the middle and can even cancel out.',
                 '在这些小链路里，落进窗口的输入并非等权出力：路径会在中心集中，甚至可能互相抵消。'), s4)

    return sc


for name, fn in [('strided-boundary-and-dilation-holes', scene_strided_boundary_and_dilation_holes),
                 ('binomial-influence-and-cancellation', scene_binomial_influence_and_cancellation)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
