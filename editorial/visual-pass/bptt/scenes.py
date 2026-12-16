import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bptt')
x = ns['x']
y = ns['y']
w = ns['w']
full = ns['full']
cut = ns['cut']
updated = ns['updated']
bptt = ns['bptt']
new_loss = float(bptt(x, y, *updated)['loss'])

n = len(x)
states = full['states']
deltas = full['deltas']
direct = [(states[t] - y[t]) / n for t in range(n)]
future = [deltas[t] - direct[t] for t in range(n)]

ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'bptt'
dims = {}


def sf(v):
    return str(v).replace('-', '−')


# Shared colour convention across both scenes (one colour per meaning):
# TEAL = direct local term (h_t - y_t)/T, BLUE = carried future term,
# PURPLE = full BPTT, ORANGE = cut after t=1 (cuts=(1,))


def scene_reverse_adjoint_accumulation():
    sc = Scene(bi('Reverse accumulation: δₜ = local + wδₜ₊₁',
                  '反向累积：δₜ = 当前直接项 + wδₜ₊₁'), h=322)

    # Legend
    sc.rect('leg-d', 16, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-dt', 30, 29, bi('direct (hₜ−yₜ)/3', '直接项 (hₜ−yₜ)/3'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-f', 168, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ft', 182, 29, bi('future wδₜ₊₁', '后续传递 wδₜ₊₁'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(0.4, 3.6), ylim=(0.0, 0.72),
              xticks=[], yticks=[0, 0.2, 0.4, 0.6],
              xlabel=bi('time step t', '时间步 t'), ylabel='δₜ', shown=False)

    y0 = ax.Y(0.0)
    bw = 26
    for i in range(n):
        cx = ax.X(i + 1)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 16, f't={i + 1}', size=13, color=GREY, weight=700, o=0)
        vd = float(direct[i])
        vf = float(future[i])
        yd = ax.Y(vd)
        yt = ax.Y(vd + vf)
        sc.rect(f'bd-{i}', cx - bw / 2, yd, bw, y0 - yd, fill=TEAL, fill_opacity=0.86, stroke=TEAL, sw=1.2, rx=2, o=0)
        if vf > 0:
            sc.rect(f'bf-{i}', cx - bw / 2, yt, bw, yd - yt, fill=BLUE, fill_opacity=0.86, stroke=BLUE, sw=1.2, rx=2, o=0)

    # Right summary card
    sc.rect('card', 222, 54, 170, 128, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 74, bi(f'weight w = {sf(w)}', f'循环权重 w = {sf(w)}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 102, f'δ₃ = {sf(direct[2])} + 0 = {sf(deltas[2])}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 307, 130, f'δ₂ = {sf(direct[1])}+{sf(future[1])} = {sf(deltas[1])}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 307, 158, f'δ₁ = {sf(direct[0])}+{sf(future[0])} = {sf(deltas[0])}', size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption)
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Each adjoint δₜ adds direct error (hₜ−yₜ)/T',
               '每个伴随量 δₜ 等于当前直接误差项 (hₜ−yₜ)/T'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('and the later-state contribution wδₜ₊₁',
               '加上通过下一状态传回的后续项 wδₜ₊₁'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Start at t=3 -> δ3 = 1/12 (direct only)
    s1 = ax.show(1)
    s1.update({
        'leg-d': {'o': 1}, 'leg-dt': {'o': 1},
        'card': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'bd-2': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Start at t = 3 with no future step (δ₄ = 0): the direct term (h₃ − y₃)/3 gives δ₃ = {sf(deltas[2])}.',
                 f'从末尾 t = 3 开始，没有后续步（δ₄ = 0）：直接项 (h₃ − y₃)/3 给出 δ₃ = {sf(deltas[2])}。'), s1)

    # Step 2: Step back to t=2 -> direct 1/2 + wδ3 = 1/24 -> 13/24
    sc.change(bi(f'With w = {sf(w)}, at t = 2 direct error {sf(direct[1])} plus carried future term wδ₃ = {sf(future[1])} gives δ₂ = {sf(deltas[1])}.',
                 f'取 w = {sf(w)}，回到 t = 2，当前直接项 {sf(direct[1])} 加上后续传递项 wδ₃ = {sf(future[1])}，得到 δ₂ = {sf(deltas[1])}。'), {
        'bd-2': {'stroke': TEAL}, 'r1': {'fill': WHITE},
        'leg-f': {'o': 1}, 'leg-ft': {'o': 1},
        'ch': {'o': 1, 'fill': YELLOW},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'bd-1': {'o': 1, 'stroke': YELLOW}, 'bf-1': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Step back to t=1 -> direct 1/3 + wδ2 = 13/48 -> 29/48
    sc.change(bi(f'At t = 1, direct error {sf(direct[0])} plus carried future term wδ₂ = {sf(future[0])} gives δ₁ = {sf(deltas[0])}.',
                 f'回到 t = 1，当前直接项 {sf(direct[0])} 加上后续传递项 wδ₂ = {sf(future[0])}，得到 δ₁ = {sf(deltas[0])}。'), {
        'ch': {'fill': GREY},
        'bd-1': {'stroke': TEAL}, 'bf-1': {'stroke': BLUE}, 'r2': {'fill': WHITE},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'bd-0': {'o': 1, 'stroke': YELLOW}, 'bf-0': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (matches bar)
    sc.change(bi('Each adjoint δₜ adds the current loss’s direct derivative (hₜ − yₜ)/T and the later-state contribution wδₜ₊₁.',
                 '每个伴随量 δₜ 都把当前损失的直接导数 (hₜ − yₜ)/T 与通过下一状态传回的后续项 wδₜ₊₁ 相加。'), {
        'bd-0': {'stroke': TEAL}, 'bf-0': {'stroke': BLUE}, 'r3': {'fill': WHITE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_full_vs_cut_gradients():
    sc = Scene(bi('Full BPTT vs cut after t = 1 gradients',
                  '完整 BPTT 与第一时刻后切断的梯度对比'), h=322)

    # Legend
    sc.rect('leg-f', 16, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-ft', 30, 29, bi('full BPTT', '完整 BPTT'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('leg-c', 142, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-ct', 156, 29, bi('cut after t=1', 't=1 后切断'), size=13, color=ORANGE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(0.4, 4.6), ylim=(0.0, 1.85),
              xticks=[], yticks=[0, 0.5, 1, 1.5],
              xlabel=bi('gradient', '梯度分量'), ylabel=bi('value', '梯度值'), shown=False)

    y0 = ax.Y(0.0)
    keys = ['w', 'u', 'b', 'h0']
    klabels = ['dw', 'du', 'db', 'dh₀']
    bw = 13
    for i, (k, lbl) in enumerate(zip(keys, klabels)):
        cx = ax.X(i + 1)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 16, lbl, size=13, color=GREY, weight=700, o=0)
        vf = float(full[k])
        vc = float(cut[k])
        yf = ax.Y(vf)
        yc = ax.Y(vc)
        sc.rect(f'bf-{i}', cx - bw - 1, yf, bw, y0 - yf, fill=PURPLE, fill_opacity=0.86, stroke=PURPLE, sw=1.2, rx=2, o=0)
        sc.rect(f'bc-{i}', cx + 1, yc, bw, y0 - yc, fill=ORANGE, fill_opacity=0.86, stroke=ORANGE, sw=1.2, rx=2, o=0)

    # Right summary card
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('states & loss unchanged', '前向状态与损失均不变'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 92, f'dw: {sf(full["w"])} → {sf(cut["w"])}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 307, 116, f'du: {sf(full["u"])} → {sf(cut["u"])}', size=13, color=ORANGE, weight=700, o=0)
    sc.text('r3', 307, 140, f'db: {sf(full["b"])} → {sf(cut["b"])}', size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 307, 164, f'dh₀: {sf(full["h0"])} → {sf(cut["h0"])}', size=13, color=ORANGE, weight=700, o=0)
    sc.text('r5', 307, 192, bi('dw same: here h₀=0', 'dw 相同：因 h₀ = 0'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption)
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Cutting detaches derivatives without resetting state,',
               '切断只断开导数路径、不重置前向状态，'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('and generally changes the resulting gradient',
               '但一般会改变最终梯度'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full BPTT gradients
    s1 = ax.show(1)
    s1.update({
        'leg-f': {'o': 1}, 'leg-ft': {'o': 1},
    })
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bf-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Full BPTT gives dw = {sf(full["w"])}, du = {sf(full["u"])}, db = {sf(full["b"])}, dh₀ = {sf(full["h0"])}.',
                 f'完整 BPTT 得到 dw = {sf(full["w"])}、du = {sf(full["u"])}、db = {sf(full["b"])}、dh₀ = {sf(full["h0"])}。'), s1)

    # Step 2: Cut after t=1 changes du, db, dh0
    s2 = {'leg-c': {'o': 1}, 'leg-ct': {'o': 1},
          'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW},
          'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'bf-{i}'] = {'stroke': PURPLE}
    for i in (1, 2, 3):
        s2[f'bc-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Cutting after t = 1 keeps states and loss unchanged, yet changes du to {sf(cut["u"])}, db to {sf(cut["b"])}, and dh₀ to {sf(cut["h0"])}.',
                 f'在 t = 1 后切断，前向状态与损失都不变，但 du 变为 {sf(cut["u"])}、db 变为 {sf(cut["b"])}、dh₀ 变为 {sf(cut["h0"])}。'), s2)

    # Step 3: dw remains 3/4 because h0 = 0
    sc.change(bi(f'Here dw happens to stay {sf(cut["w"])} because h₀ = 0; an unchanged value for one parameter does not imply the whole gradient is unchanged.',
                 f'本例中 dw 恰好仍为 {sf(cut["w"])} 是因为 h₀ = 0；单个参数梯度未变，不代表整个梯度未变。'), {
        'ch': {'fill': GREY},
        'bc-1': {'stroke': ORANGE}, 'bc-2': {'stroke': ORANGE}, 'bc-3': {'stroke': ORANGE},
        'r2': {'fill': ORANGE}, 'r3': {'fill': ORANGE}, 'r4': {'fill': ORANGE},
        'bc-0': {'o': 1, 'stroke': YELLOW}, 'bf-0': {'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (matches bar)
    sc.change(bi('Cutting a boundary detaches the derivative path without resetting forward states, and generally changes the resulting gradient.',
                 '切断边界只断开导数路径、不重置前向状态，但一般会改变最终梯度。'), {
        'bc-0': {'stroke': ORANGE}, 'bf-0': {'stroke': PURPLE},
        'r1': {'fill': WHITE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('reverse-adjoint-accumulation', scene_reverse_adjoint_accumulation),
                 ('full-vs-cut-gradients', scene_full_vs_cut_gradients)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
