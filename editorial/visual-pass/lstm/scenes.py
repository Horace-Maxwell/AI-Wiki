from fractions import Fraction
import json, math, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('lstm')
biases = ns['biases']
history = ns['history']
jac = ns['jac']
n_steps = len(history)
f_val = history[0]['f']
i_val = history[0]['i']
g_val = history[0]['g']
o_val = history[0]['o']
cs = [st['c'] for st in history]
hs = [st['h'] for st in history]
dc3_dc0 = jac[1][1]
dh3_dc0 = jac[0][1]

mdx_src = (R / 'src' / 'content' / 'articles' / 'en' / 'lstm.mdx').read_text()
horizon = int(re.search(r'\.75\*\*(\d+)', mdx_src).group(1))
ret20 = f_val ** horizon

f_frac = Fraction(f_val).limit_denominator()
ret_n_frac = f_frac ** n_steps

SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')
SUB_D = str.maketrans('0123456789', '₀₁₂₃₄₅⁶⁷⁸⁹'.replace('⁶', '₆').replace('⁷', '₇').replace('⁸', '₈').replace('⁹', '₉'))


def sup(k):
    return str(k).translate(SUP)


def sub(k):
    return str(k).translate(SUB_D)


def fmt_bias(b):
    if b == 0:
        return '0'
    n = round(math.exp(b))
    assert abs(b - math.log(n)) < 1e-12
    return f'log {n}'


bias_str = ', '.join(fmt_bias(b) for b in biases)
bias_zh_str = ', '.join(fmt_bias(b) for b in biases)

OUT = R / 'public' / 'anim' / 'lstm'
dims = {}


# Shared colour convention across both scenes (one colour per meaning):
# BLUE = cell state c_t / direct cell sensitivity dc_t/dc_0,
# TEAL = visible hidden state h_t / hidden sensitivity dh_t/dc_0


def scene_cell_vs_hidden_state_growth():
    sc = Scene(bi('Constant-gate LSTM: cell cₜ vs hidden hₜ',
                  '恒定门 LSTM：单元状态 cₜ 与隐藏状态 hₜ'), h=322)

    # Legend
    sc.rect('leg-c', 20, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ct', 34, 29, bi('cell state cₜ', '单元状态 cₜ'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-h', 160, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-ht', 174, 29, bi('hidden state hₜ', '隐藏状态 hₜ'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(0.4, 3.6), ylim=(0.0, 1.05),
              xticks=[], yticks=[0, 0.5, 1],
              xlabel=bi('time step t', '时间步 t'), ylabel=bi('state value', '状态值'), shown=False)

    y0 = ax.Y(0.0)
    bw = 16
    for idx in range(n_steps):
        cx = ax.X(idx + 1)
        sc.line(f'xtk-{idx}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{idx}', cx, y0 + 16, f't={idx + 1}', size=13, color=GREY, weight=700, o=0)
        yc = ax.Y(cs[idx])
        yh = ax.Y(hs[idx])
        sc.rect(f'bc-{idx}', cx - bw - 1, yc, bw, y0 - yc, fill=BLUE, fill_opacity=0.86, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.rect(f'bh-{idx}', cx + 1, yh, bw, y0 - yh, fill=TEAL, fill_opacity=0.86, stroke=TEAL, sw=1.2, rx=2, o=0)

    # Right summary card
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, f'i=o={i_val:g}, f={f_val:g}, g={g_val:g}', size=13, color=GREY, weight=700, o=0)
    for idx in range(n_steps):
        ry = 94 + idx * 26
        sc.text(f'r{idx + 1}c', 231, ry, f't{idx + 1}: c={cs[idx]:.3g}', size=13, color=WHITE, weight=700, anchor='start', o=0)
        sc.text(f'r{idx + 1}h', 322, ry, f'h≈{hs[idx]:.3f}', size=13, color=WHITE, weight=700, anchor='start', o=0)
    sc.text('r4', 307, 178, bi('hₜ = oₜ · tanh(cₜ)', 'hₜ = oₜ · tanh(cₜ)'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption)
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Cell state c accumulates additively,',
               '单元状态 c 按加法累积，而可见隐藏状态 h'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('while tanh and output gate o keep h smaller',
               '经 tanh 压缩与输出门 o 门控而保持较小'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Step 1 with constant gates
    s1 = ax.show(1)
    s1.update({
        'leg-c': {'o': 1}, 'leg-ct': {'o': 1}, 'leg-h': {'o': 1}, 'leg-ht': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'bc-0': {'o': 1, 'stroke': YELLOW}, 'bh-0': {'o': 1, 'stroke': YELLOW},
        'r1c': {'o': 1, 'fill': YELLOW}, 'r1h': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With constant gates i = o = {i_val:g}, f = {f_val:g}, g = {g_val:g} from biases ({bias_str}), step 1 writes c₁ = {cs[0]:.3g} and h₁ ≈ {hs[0]:.3f}.',
                 f'偏置 ({bias_zh_str}) 给出恒定门 i=o={i_val:g}、f={f_val:g}、g={g_val:g}；第 1 步写入 c₁={cs[0]:.3g}、h₁≈ {hs[0]:.3f}。'), s1)

    # Step 2: Cell state accumulates across steps 2 and 3
    sc.change(bi(f'Each step retains {f_frac} of c and adds i·g = {i_val * g_val:.3g}, raising cell state c to {cs[1]:.3g} at t = 2 and {cs[2]:.3g} at t = {n_steps}.',
                 f'每步保留 c 的 {f_frac} 再加 i·g = {i_val * g_val:.3g}，单元状态 c 在第 2、{n_steps} 步依次升至 {cs[1]:.3g} 与 {cs[2]:.3g}。'), {
        'bc-0': {'stroke': BLUE}, 'bh-0': {'stroke': TEAL},
        'r1c': {'fill': WHITE}, 'r1h': {'fill': WHITE},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'bc-1': {'o': 1, 'stroke': YELLOW}, 'bc-2': {'o': 1, 'stroke': YELLOW},
        'r2c': {'o': 1, 'fill': YELLOW}, 'r3c': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Visible hidden state h stays smaller via o * tanh(c)
    sc.change(bi(f'Visible hidden state h = o·tanh(c) is squashed and gated, reaching ≈ {hs[1]:.3f} at t = 2 and ≈ {hs[2]:.3f} at t = {n_steps}.',
                 f'可见隐藏状态 h = o·tanh(c) 经过压缩与门控，第 2、{n_steps} 步分别约为 {hs[1]:.3f} 与 {hs[2]:.3f}。'), {
        'bc-1': {'stroke': BLUE}, 'bc-2': {'stroke': BLUE},
        'r2c': {'fill': WHITE}, 'r3c': {'fill': WHITE},
        'bh-1': {'o': 1, 'stroke': YELLOW}, 'bh-2': {'o': 1, 'stroke': YELLOW},
        'r2h': {'o': 1, 'fill': YELLOW}, 'r3h': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (matches bar)
    sc.change(bi('Cell state c accumulates additively, while tanh and output gate o keep the visible hidden state h smaller.',
                 '单元状态 c 按加法累积，而 tanh 压缩与输出门 o 让可见隐藏状态 h 保持较小。'), {
        'bh-1': {'stroke': TEAL}, 'bh-2': {'stroke': TEAL},
        'r2h': {'fill': WHITE}, 'r3h': {'fill': WHITE}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_forget_gate_retention_decay():
    sc = Scene(bi(f'Direct retention ({f_frac})ᵗ over {horizon} steps',
                  f'直接保留量 ({f_frac})ᵗ 在 {horizon} 步内的衰减'), h=322)

    # Legend
    sc.line('leg-c', 16, 25, 34, 25, color=BLUE, sw=2.4, o=0)
    sc.text('leg-ct', 40, 29, bi(f'direct dcₜ/dc₀ = ({f_frac})ᵗ', f'直接导数 dcₜ/dc₀ = ({f_frac})ᵗ'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.circle('leg-h', 240, 25, 4.2, fill=TEAL, stroke=WHITE, sw=0.8, o=0)
    sc.text('leg-ht', 250, 29, bi(f'dh{sub(n_steps)}/dc₀', f'隐藏导数 dh{sub(n_steps)}/dc₀'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=54, w=150, h=124,
              xlim=(0.0, float(horizon)), ylim=(0.0, 1.08),
              xticks=list(range(0, horizon + 1, 5)), yticks=[0, 0.5, 1],
              xlabel=bi('steps t', '步数 t'), ylabel=bi('sensitivity', '敏感度'), shown=False)

    ts = list(range(horizon + 1))
    ys = [f_val ** t for t in ts]
    sc.polyline('curve-early', ax.pts(ts[:n_steps + 1], ys[:n_steps + 1]), color=BLUE, sw=2.4, o=0)
    sc.polyline('curve-full', ax.pts(ts[n_steps:], ys[n_steps:]), color=BLUE, sw=2.3, o=0)
    sc.circle('pt-c3', ax.X(n_steps), ax.Y(dc3_dc0), 4.5, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('pt-h3', ax.X(n_steps), ax.Y(dh3_dc0), 4.5, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('pt-c20', ax.X(horizon), ax.Y(ret20), 4.5, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 224, 48, 168, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 66, bi(f'f = {f_frac} constant', f'恒定遗忘门 f = {f_frac}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 96, f'dc{sub(n_steps)}/dc₀ = {dc3_dc0:.6f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 308, 124, f'dh{sub(n_steps)}/dc₀ ≈ {dh3_dc0:.3f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 308, 156, bi(f'{horizon} steps: ({f_frac}){sup(horizon)}', f'{horizon} 步: ({f_frac}){sup(horizon)}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 308, 178, f'≈ {ret20:.9f}', size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption)
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('An additive cell state does not remove',
               '加法单元状态并不会消除'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('the decay from repeated forgetting below 1',
               '小于 1 的遗忘门反复相乘带来的衰减'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 3-step direct cell derivative dc3/dc0 = 27/64 = 0.421875
    s1 = ax.show(1)
    s1.update({
        'leg-c': {'o': 1}, 'leg-ct': {'o': 1},
        'curve-early': {'o': 1, 'stroke': YELLOW}, 'pt-c3': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Because the gates do not depend on the previous state here, dc{sub(n_steps)}/dc₀ equals ({f_frac}){sup(n_steps)} = {ret_n_frac} = {dc3_dc0:.6f}.',
                 f'本例门控不依赖前态，因此第 {n_steps} 步直接单元导数 dc{sub(n_steps)}/dc₀ = ({f_frac}){sup(n_steps)} = {ret_n_frac} = {dc3_dc0:.6f}。'), s1)

    # Step 2: Hidden derivative dh3/dc0 is smaller
    sc.change(bi(f'The derivative reaching visible h{sub(n_steps)} is smaller (dh{sub(n_steps)}/dc₀ ≈ {dh3_dc0:.3f}) because the output gate and tanh slope also multiply it.',
                 f'到达可见隐藏状态 h{sub(n_steps)} 的导数更小（dh{sub(n_steps)}/dc₀ ≈ {dh3_dc0:.3f}），因为输出门和 tanh 斜率也参与相乘。'), {
        'curve-early': {'stroke': BLUE}, 'pt-c3': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'leg-h': {'o': 1}, 'leg-ht': {'o': 1},
        'pt-h3': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 20-step decay (3/4)^20 ≈ 0.003171212
    sc.change(bi(f'Over {horizon} steps, repeated forgetting shrinks the direct retention ({f_frac}){sup(horizon)} down to ≈ {ret20:.9f}.',
                 f'延长到 {horizon} 步，反复遗忘使直接保留量 ({f_frac}){sup(horizon)} 降至约 {ret20:.9f}。'), {
        'pt-h3': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'curve-full': {'o': 1, 'stroke': YELLOW}, 'pt-c20': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (matches bar)
    sc.change(bi('The presence of an additive cell state does not remove the decay from repeated forgetting below 1.',
                 '加法单元状态并不会消除小于 1 的遗忘门反复相乘带来的衰减。'), {
        'curve-full': {'stroke': BLUE}, 'pt-c20': {'fill': BLUE},
        'r3': {'fill': BLUE}, 'r4': {'fill': BLUE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('cell-vs-hidden-state-growth', scene_cell_vs_hidden_state_growth),
                 ('forget-gate-retention-decay', scene_forget_gate_retention_decay)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
