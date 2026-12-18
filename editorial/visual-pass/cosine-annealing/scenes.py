import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('cosine-annealing')
train_fn = ns['train']
rate_at = ns['rate_at']

r_clamp = train_fn(steps=8, mode='clamp')
r_raw = train_fn(steps=8, mode='raw')
r_rest = train_fn(steps=8, mode='restart')

# Parameter theta trajectories from t=0..8 (starting at initial=1.0)
th_clamp = [1.0] + [row[1] for row in r_clamp]
th_raw = [1.0] + [row[1] for row in r_raw]
th_rest = [1.0] + [row[1] for row in r_rest]

sum_first4 = sum(rate_at(t) for t in range(4))   # 1.4
rate_t3 = rate_at(3)                             # ~0.1586
rate_min = rate_at(4, mode='clamp')              # 0.1
rate_max = rate_at(0)                            # 0.5
th_t4 = th_clamp[4]                              # 0.1645
end_clamp = th_clamp[8]                          # ~0.1079
end_raw = th_raw[8]                              # ~0.0487
end_rest = th_rest[8]                            # ~0.0271

OUT = R / 'public' / 'anim' / 'cosine-annealing'
dims = {}


def scene_weight_after_cycle_end():
    sc = Scene(bi('What happens to the weight after cycle end T',
                  '越过周期终点 T 后参数权重如何变化'), h=306)

    ax = Axes(sc, 'ax', x=46, y=38, w=194, h=158,
              xlim=(0, 8), ylim=(0.0, 1.05),
              xticks=[0, 2, 4, 6, 8], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('update step t', '整数更新步 t'),
              ylabel=bi('weight θ', '参数 θ'), shown=False)

    # Vertical dashed cycle boundary at T = 4
    sc.line('v-t4', ax.X(4), ax.Y(0.0), ax.X(4), ax.Y(1.02), color=GREY, sw=1.4, dash='3 3', o=0)

    # Shared first cycle t = 0..4
    xs1 = list(range(5))
    sc.polyline('c-init', ax.pts(xs1, th_clamp[:5]), color=BLUE, sw=2.5, o=0)
    sc.circle('p-t4', ax.X(4), ax.Y(th_t4), 4.5, fill=BLUE, o=0)

    # Three continuation trajectories t = 4..8
    xs2 = list(range(4, 9))
    sc.polyline('c-clamp', ax.pts(xs2, th_clamp[4:]), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-raw', ax.pts(xs2, th_raw[4:]), color=PURPLE, sw=2.3, o=0)
    sc.polyline('c-rest', ax.pts(xs2, th_rest[4:]), color=TEAL, sw=2.3, o=0)

    sc.circle('p-clamp', ax.X(8), ax.Y(end_clamp), 4.2, fill=BLUE, o=0)
    sc.circle('p-raw', ax.X(8), ax.Y(end_raw), 4.2, fill=PURPLE, o=0)
    sc.circle('p-rest', ax.X(8), ax.Y(end_rest), 4.2, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 250, 38, 136, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 60, bi('At step 8 (T = 4)', '第 8 步参数 (T = 4)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 88, bi(f't=4: θ = {th_t4:.4f}', f't=4: θ = {th_t4:.4f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 318, 116, bi(f'clamp: {end_clamp:.3f}', f'夹住终值: {end_clamp:.3f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 318, 144, bi(f'raw: {end_raw:.3f}', f'原式延拓: {end_raw:.3f}'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 318, 172, bi(f'restart: {end_rest:.3f}', f'热重启: {end_rest:.3f}'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 18 + 5,
            bi('Boundary rules change updates; restarts keep θ',
               '终点策略决定后续步长，热重启重置相位但保留 θ'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First 4 updates (t=0..3) drive theta from 1.0 to 0.164 without using rate 0.10
    s1 = ax.show(1)
    s1.update({
        'v-t4': {'o': 1}, 'c-init': {'o': 1, 'stroke': YELLOW}, 'p-t4': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this toy quadratic run (T = 4), the first four updates, whose rates add up to {sum_first4:.1f}, shrink θ to {th_t4:.4f} before T.',
                 f'在这个二次函数小实验（T = 4）里，前四步学习率之和为 {sum_first4:.1f}，在到达 T 前把 θ 降到 {th_t4:.4f}。'), s1)

    # Step 2: Clamp holds minimum rate 0.10 -> theta = 0.108
    sc.change(bi(f'Clamping holds the minimum rate {rate_min:.1f} from step 4 onward, nudging θ gently down to {end_clamp:.3f} at step 8.',
                 f'夹住终值策略从第 4 步起保持最小学习率 {rate_min:.1f}，第 8 步时把 θ 平缓推到 {end_clamp:.3f}。'), {
        'c-init': {'stroke': BLUE}, 'p-t4': {'fill': BLUE}, 'r1': {'fill': GREY},
        'c-clamp': {'o': 1, 'stroke': YELLOW}, 'p-clamp': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Raw cosine rises back up after T=4 -> theta = 0.049
    sc.change(bi(f'Letting the raw cosine continue past T = 4 makes the rate rise again, pushing θ further down to {end_raw:.3f}.',
                 f'让原始余弦越过 T = 4 继续算会让学习率重新回升，使第 8 步的 θ 进一步降到 {end_raw:.3f}。'), {
        'c-clamp': {'stroke': BLUE}, 'p-clamp': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'c-raw': {'o': 1, 'stroke': YELLOW}, 'p-raw': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Restart jumps rate to 0.50 at t=4 while preserving learned theta_4 = 0.164 -> 0.027
    sc.change(bi(f'Restarting jumps the rate to {rate_max:.1f} at T while keeping θ = {th_t4:.4f}, reaching {end_rest:.3f} by step 8.',
                 f'热重启在 T 处把学习率跳回 {rate_max:.1f}，同时保留已学到的 θ = {th_t4:.4f}，第 8 步到达 {end_rest:.3f}。'), {
        'c-raw': {'stroke': PURPLE}, 'p-raw': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'c-rest': {'o': 1, 'stroke': YELLOW}, 'p-rest': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, a cosine formula needs an explicit end-of-cycle rule, and a warm restart resets phase—not weights.',
                 '在这个小例子里，余弦公式必须配明确的终点规则；热重启只重置相位，不会把参数打回起点。'), {
        'c-rest': {'stroke': TEAL}, 'p-rest': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['weight-after-cycle-end'] = scene_weight_after_cycle_end().write(OUT, 'weight-after-cycle-end')
print(json.dumps(dims))
