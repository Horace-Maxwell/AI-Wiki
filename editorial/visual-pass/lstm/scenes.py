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

OUT = R / 'public' / 'anim' / 'lstm'
dims = {}


# Shared colour convention across both scenes (one colour per meaning):
# BLUE = stored memory c / direct memory retention,
# TEAL = visible output h / effect reaching visible output


def scene_cell_vs_hidden_state_growth():
    sc = Scene(bi('Stored memory vs revealed output',
                  '内部记忆与对外输出的对比'), h=322)

    # Legend
    sc.rect('leg-c', 20, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ct', 34, 29, bi('stored memory c', '内部记忆 c'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-h', 166, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-ht', 180, 29, bi('visible output h', '可见输出 h'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(0.4, 3.6), ylim=(0.0, 1.05),
              xticks=[], yticks=[0, 0.5, 1],
              xlabel=bi('time step', '时间步'), ylabel=bi('value', '数值'), shown=False)

    y0 = ax.Y(0.0)
    bw = 16
    for idx in range(n_steps):
        cx = ax.X(idx + 1)
        sc.line(f'xtk-{idx}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{idx}', cx, y0 + 16, f'{idx + 1}', size=13, color=GREY, weight=700, o=0)
        yc = ax.Y(cs[idx])
        yh = ax.Y(hs[idx])
        sc.rect(f'bc-{idx}', cx - bw - 1, yc, bw, y0 - yc, fill=BLUE, fill_opacity=0.86, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.rect(f'bh-{idx}', cx + 1, yh, bw, y0 - yh, fill=TEAL, fill_opacity=0.86, stroke=TEAL, sw=1.2, rx=2, o=0)

    # Right summary card
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi(f'keep {f_frac}, add +{i_val * g_val:g}', f'保留 {f_frac}，每步 +{i_val * g_val:g}'),
            size=13, color=GREY, weight=700, o=0)
    for idx in range(n_steps):
        ry = 94 + idx * 26
        sc.text(f'r{idx + 1}c', 230, ry, f'{idx + 1}: c = {cs[idx]:.3g}', size=13, color=WHITE, weight=700, anchor='start', o=0)
        sc.text(f'r{idx + 1}h', 316, ry, f'h ≈ {hs[idx]:.3f}', size=13, color=WHITE, weight=700, anchor='start', o=0)
    sc.text('r4', 307, 178, bi('half of squashed c', '压缩 c 后再取一半'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Memory c adds up step by step,',
               '内部记忆 c 按步累加，而对外输出 h'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('while squashing and gating keep h smaller',
               '先压缩再过门控，始终更小'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Step 1 with fixed gates
    s1 = ax.show(1)
    s1.update({
        'leg-c': {'o': 1}, 'leg-ct': {'o': 1}, 'leg-h': {'o': 1}, 'leg-ht': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'bc-0': {'o': 1, 'stroke': YELLOW}, 'bh-0': {'o': 1, 'stroke': YELLOW},
        'r1c': {'o': 1, 'fill': YELLOW}, 'r1h': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up run with fixed dials, step 1 stores memory c = {cs[0]:.3g} and reveals a smaller output h ≈ {hs[0]:.3f}.',
                 f'在这个固定门控的虚构例子里，第 1 步存入内部记忆 c = {cs[0]:.3g}，对外露出较小的输出 h ≈ {hs[0]:.3f}。'), s1)

    # Step 2: Stored memory c builds up across steps 2 and 3
    sc.change(bi(f'Each step keeps {f_frac} of memory c and adds {i_val * g_val:.3g} new content, raising c to {cs[1]:.3g} then {cs[2]:.3g}.',
                 f'每步保留记忆 c 的 {f_frac} 再加 {i_val * g_val:.3g} 新内容，使 c 依次升到 {cs[1]:.3g} 和 {cs[2]:.3g}。'), {
        'bc-0': {'stroke': BLUE}, 'bh-0': {'stroke': TEAL},
        'r1c': {'fill': WHITE}, 'r1h': {'fill': WHITE},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'bc-1': {'o': 1, 'stroke': YELLOW}, 'bc-2': {'o': 1, 'stroke': YELLOW},
        'r2c': {'o': 1, 'fill': YELLOW}, 'r3c': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Visible output h stays smaller
    sc.change(bi(f'To form output h, c is squashed below 1 and an output gate reveals half, giving ≈ {hs[1]:.3f} then ≈ {hs[2]:.3f}.',
                 f'生成输出 h 时，先把 c 压到 1 以内再由输出门只放出一半，因此仅约 {hs[1]:.3f} 和 {hs[2]:.3f}。'), {
        'bc-1': {'stroke': BLUE}, 'bc-2': {'stroke': BLUE},
        'r2c': {'fill': WHITE}, 'r3c': {'fill': WHITE},
        'bh-1': {'o': 1, 'stroke': YELLOW}, 'bh-2': {'o': 1, 'stroke': YELLOW},
        'r2h': {'o': 1, 'fill': YELLOW}, 'r3h': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, internal memory c adds up directly while squashing and output gating keep visible output h smaller.',
                 '在这个小例子里，内部记忆 c 按加法累积，而压缩与输出门控让可见输出 h 始终更小。'), {
        'bh-1': {'stroke': TEAL}, 'bh-2': {'stroke': TEAL},
        'r2h': {'fill': WHITE}, 'r3h': {'fill': WHITE}, 'r4': {'fill': TEAL},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_forget_gate_retention_decay():
    sc = Scene(bi(f'Keeping {f_frac} each step still fades',
                  f'每步保留 {f_frac} 仍会逐渐衰减'), h=322)

    # Legend
    sc.line('leg-c', 16, 25, 34, 25, color=BLUE, sw=2.4, o=0)
    sc.text('leg-ct', 40, 29, bi(f'memory left ({f_frac})ᵗ', f'记忆保留率 ({f_frac})ᵗ'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.circle('leg-h', 216, 25, 4.2, fill=TEAL, stroke=WHITE, sw=0.8, o=0)
    sc.text('leg-ht', 226, 29, bi(f'effect on step {n_steps} output', f'对第 {n_steps} 步输出的影响'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=54, w=150, h=124,
              xlim=(0.0, float(horizon)), ylim=(0.0, 1.08),
              xticks=list(range(0, horizon + 1, 5)), yticks=[0, 0.5, 1],
              xlabel=bi('steps', '步数'), ylabel=bi('fraction left', '剩余比例'), shown=False)

    ts = list(range(horizon + 1))
    ys = [f_val ** t for t in ts]
    sc.polyline('curve-early', ax.pts(ts[:n_steps + 1], ys[:n_steps + 1]), color=BLUE, sw=2.4, o=0)
    sc.polyline('curve-full', ax.pts(ts[n_steps:], ys[n_steps:]), color=BLUE, sw=2.3, o=0)
    sc.circle('pt-c3', ax.X(n_steps), ax.Y(dc3_dc0), 4.5, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('pt-h3', ax.X(n_steps), ax.Y(dh3_dc0), 4.5, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('pt-c20', ax.X(horizon), ax.Y(ret20), 4.5, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 224, 48, 168, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 66, bi(f'keep {f_frac} per step', f'每步固定保留 {f_frac}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 96, bi(f'step {n_steps} c: {dc3_dc0:.6f}', f'第 {n_steps} 步记忆: {dc3_dc0:.6f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 308, 124, bi(f'step {n_steps} h: ≈ {dh3_dc0:.3f}', f'第 {n_steps} 步输出: ≈ {dh3_dc0:.3f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 308, 156, bi(f'after {horizon} steps:', f'{horizon} 步后记忆保留:'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 308, 178, f'≈ {ret20:.9f}', size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('An additive memory lane still fades away',
               '即使有加法记忆通道，只要每步保留量'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('when each step keeps less than 1',
               '小于 1，反复相乘后仍会衰减'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 3-step direct memory retention = 0.421875
    s1 = ax.show(1)
    s1.update({
        'leg-c': {'o': 1}, 'leg-ct': {'o': 1},
        'curve-early': {'o': 1, 'stroke': YELLOW}, 'pt-c3': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up fixed-gate run, gates ignore prior state, so keeping {f_frac} per step leaves {dc3_dc0:.6f} of memory at step {n_steps}.',
                 f'在这个门控不随前态变化的虚构例子里，每步保留 {f_frac}，第 {n_steps} 步初始记忆还剩 {dc3_dc0:.6f}。'), s1)

    # Step 2: Effect reaching visible output h at step 3 is smaller
    sc.change(bi(f'The share of a tiny initial-memory nudge that reaches visible output at step {n_steps} is smaller (≈ {dh3_dc0:.3f}) after squashing and gating.',
                 f'初始记忆的微小变化传到第 {n_steps} 步可见输出时，因还要经过压缩和输出门控，只剩约 {dh3_dc0:.3f}。'), {
        'curve-early': {'stroke': BLUE}, 'pt-c3': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'leg-h': {'o': 1}, 'leg-ht': {'o': 1},
        'pt-h3': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 20-step decay ≈ 0.003171212
    sc.change(bi(f'Repeating that {f_frac} keep fraction across {horizon} steps shrinks the directly retained memory to ≈ {ret20:.9f}.',
                 f'把保留 {f_frac} 连续重复 {horizon} 步后，直接留存下来的初始记忆只剩约 {ret20:.9f}。'), {
        'pt-h3': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'curve-full': {'o': 1, 'stroke': YELLOW}, 'pt-c20': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Even with an additive memory path, keeping less than 1 at each step still causes steady decay, as in this small example.',
                 '从这个小例子可见，即使有加法记忆通道，只要每步保留比例小于 1，反复相乘仍会不断衰减。'), {
        'curve-full': {'stroke': BLUE}, 'pt-c20': {'fill': BLUE},
        'r3': {'fill': BLUE}, 'r4': {'fill': BLUE},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('cell-vs-hidden-state-growth', scene_cell_vs_hidden_state_growth),
                 ('forget-gate-retention-decay', scene_forget_gate_retention_decay)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
