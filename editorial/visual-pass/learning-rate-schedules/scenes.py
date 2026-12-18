import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('learning-rate-schedules')
good = ns['train'](updates=6, microbatches=3, clock='update', kind='step')
wrong = ns['train'](updates=6, microbatches=3, clock='microbatch', kind='step')

# Trajectories starting from theta=0 at u=0 through u=6
g_thetas = [0.0] + [float(r[2]) for r in good]
w_thetas = [0.0] + [float(r[2]) for r in wrong]
g_rates = [str(r[1]) for r in good]
w_rates = [str(r[1]) for r in wrong]
xs = list(range(7))

OUT = R / 'public' / 'anim' / 'learning-rate-schedules'
dims = {}


def scene_clock_mismatch_stalls():
    sc = Scene(bi('Wrong clock, stalled learning',
                  '时钟选错，训练提前停滞'), h=308)

    ax = Axes(sc, 'ax', x=42, y=42, w=206, h=156,
              xlim=(0, 6.2), ylim=(0, 3.3),
              xticks=[0, 2, 4, 6], yticks=[0, 1, 2, 3],
              xlabel=bi('optimizer updates', '优化器更新次数'),
              ylabel=bi('parameter θ', '参数 θ'), shown=False)

    # Target line at theta = 3
    sc.line('tgt', ax.X(0), ax.Y(3), ax.X(6.1), ax.Y(3), color=TEAL, sw=1.4, dash='4 3', o=0)
    sc.text('tgt-lbl', ax.X(5.9), ax.Y(3) - 6, bi('target 3', '目标 3'), size=13, color=TEAL, anchor='end', o=0)

    # Line segments for each step u -> u+1
    for u in range(6):
        sc.line(f'gs-{u}', ax.X(u), ax.Y(g_thetas[u]), ax.X(u + 1), ax.Y(g_thetas[u + 1]),
                color=BLUE, sw=2.4, o=0)
        sc.line(f'ws-{u}', ax.X(u), ax.Y(w_thetas[u]), ax.X(u + 1), ax.Y(w_thetas[u + 1]),
                color=RED, sw=2.4, o=0)

    # Moving current-position dots
    sc.circle('gp', ax.X(1), ax.Y(g_thetas[1]), 5.0, fill=BLUE, o=0)
    sc.circle('wp', ax.X(1), ax.Y(w_thetas[1]), 5.0, fill=RED, o=0)

    # Right summary card
    sc.rect('card', 258, 42, 130, 156, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c-hdr', 323, 64, bi('Update 1', '第 1 次更新'), size=13, color=GREY, weight=700, o=0)
    sc.text('c-gl', 323, 94, bi('Update clock', '更新时钟'), size=13, color=BLUE, weight=700, o=0)
    sc.text('c-gv', 323, 114, f'η = {g_rates[0]}', size=13, color=BLUE, weight=700, o=0)
    sc.text('c-wl', 323, 148, bi('Microbatch', '微批次时钟'), size=13, color=RED, weight=700, o=0)
    sc.text('c-wv', 323, 168, f'η = {w_rates[0]}', size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Same formula, wrong clock: rate decays too fast',
               '公式不变，时钟选错就会让学习率衰减过快'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First update (both use 1/2 -> 1.5)
    s1 = ax.show(1)
    s1.update({
        'tgt': {'o': 1}, 'tgt-lbl': {'o': 1},
        'gs-0': {'o': 1, 'stroke': YELLOW}, 'ws-0': {'o': 1, 'stroke': YELLOW},
        'gp': {'o': 1, 'fill': YELLOW}, 'wp': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'c-hdr': {'o': 1},
        'c-gl': {'o': 1}, 'c-gv': {'o': 1, 'fill': YELLOW},
        'c-wl': {'o': 1}, 'c-wv': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this toy loop (target 3), both clocks start at rate {g_rates[0]} and move θ to {g_thetas[1]:.1f}.',
                 f'在这个目标为 3 的玩具循环里，两种时钟首次都用学习率 {g_rates[0]}，把 θ 推到 {g_thetas[1]:.1f}。'), s1)

    # Step 2: Second update (update clock stays 1/2 -> 2.25; microbatch jumps to 1/4 -> 1.88)
    s2 = {
        'gs-0': {'stroke': BLUE}, 'ws-0': {'stroke': RED},
        'gs-1': {'o': 1, 'stroke': BLUE}, 'ws-1': {'o': 1, 'stroke': YELLOW},
        'gp': {'cx': ax.X(2), 'cy': ax.Y(g_thetas[2]), 'fill': BLUE},
        'wp': {'cx': ax.X(2), 'cy': ax.Y(w_thetas[2]), 'fill': YELLOW},
        'c-hdr': {'text': bi('Update 2', '第 2 次更新')},
        'c-gv': {'text': f'η = {g_rates[1]}', 'fill': BLUE},
        'c-wv': {'text': f'η = {w_rates[1]}', 'fill': YELLOW},
    }
    sc.change(bi(f'After 3 microbatches, the wrong clock already halves to {w_rates[1]}, while the update clock stays at {g_rates[1]}.',
                 f'经过 3 个微批次后，错误时钟已提前减半到 {w_rates[1]}，更新时钟仍保持 {g_rates[1]}。'), s2)

    # Step 3: Third update (update clock halves to 1/4; microbatch collapses to 1/16)
    s3 = {
        'ws-1': {'stroke': RED},
        'gs-2': {'o': 1, 'stroke': BLUE}, 'ws-2': {'o': 1, 'stroke': YELLOW},
        'gp': {'cx': ax.X(3), 'cy': ax.Y(g_thetas[3]), 'fill': BLUE},
        'wp': {'cx': ax.X(3), 'cy': ax.Y(w_thetas[3]), 'fill': YELLOW},
        'c-hdr': {'text': bi('Update 3', '第 3 次更新')},
        'c-gv': {'text': f'η = {g_rates[2]}', 'fill': BLUE},
        'c-wv': {'text': f'η = {w_rates[2]}', 'fill': YELLOW},
    }
    sc.change(bi(f'At update 3, the update clock halves on schedule to {g_rates[2]}, but the microbatch clock collapses to {w_rates[2]}.',
                 f'第 3 次更新时，更新时钟按计划降为 {g_rates[2]}，微批次时钟却已跌到 {w_rates[2]}。'), s3)

    # Step 4: Updates 4..6 -> 2.68 vs 1.99
    s4 = {
        'ws-2': {'stroke': RED},
        'gs-3': {'o': 1, 'stroke': BLUE}, 'gs-4': {'o': 1, 'stroke': BLUE}, 'gs-5': {'o': 1, 'stroke': BLUE},
        'ws-3': {'o': 1, 'stroke': YELLOW}, 'ws-4': {'o': 1, 'stroke': YELLOW}, 'ws-5': {'o': 1, 'stroke': YELLOW},
        'gp': {'cx': ax.X(6), 'cy': ax.Y(g_thetas[6]), 'fill': BLUE},
        'wp': {'cx': ax.X(6), 'cy': ax.Y(w_thetas[6]), 'fill': YELLOW},
        'c-hdr': {'text': bi('Update 6', '第 6 次更新')},
        'c-gv': {'text': f'η = {g_rates[5]}', 'fill': BLUE},
        'c-wv': {'text': f'η = {w_rates[5]}', 'fill': YELLOW},
    }
    sc.change(bi(f'By update 6, the update clock reaches {g_thetas[6]:.2f}, while the microbatch clock drops to {w_rates[5]} and stalls at {w_thetas[6]:.2f}.',
                 f'到第 6 次更新，更新时钟走到 {g_thetas[6]:.2f}，微批次时钟跌到 {w_rates[5]}，停在 {w_thetas[6]:.2f}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'ws-3': {'stroke': RED}, 'ws-4': {'stroke': RED}, 'ws-5': {'stroke': RED},
        'wp': {'fill': RED}, 'c-wv': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    sc.change(bi('In this toy loop, both runs use the same schedule formula—advancing its clock on microbatches instead of updates starves learning.',
                 '在这个玩具循环里，两次运行用的是同一个调度公式，只因改按微批次推进时钟，学习就过早停滞。'), s5)

    return sc


for name, fn in [('clock-mismatch-stalls', scene_clock_mismatch_stalls)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
