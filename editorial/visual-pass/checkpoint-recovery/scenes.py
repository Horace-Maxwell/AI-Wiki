import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('checkpoint-recovery')
sim_fn = ns['simulate']
M_min = float(ns['M'])
C_min = float(ns['C'])
WORK = float(ns['WORK'])
RUNS = int(ns['RUNS'])
results = ns['results']

taus = [5, 10, 15, 20, 27, 35, 50, 80, 120]
waste_slow = [100.0 * float(results[t]) for t in taus]

c_fast = 0.2
taus_fast = [5, 8.5, 15, 27, 50, 80, 120]
waste_fast = []
for tf in taus_fast:
    walls = [sim_fn(tf, c_fast, seed)[0] for seed in range(RUNS)]
    mean_wall = sum(walls) / len(walls)
    waste_fast.append(100.0 * (1.0 - WORK / mean_wall))

w5 = waste_slow[0]
w27 = waste_slow[4]
w120 = waste_slow[-1]
w_fast_opt = waste_fast[1]
t_fast_opt = taus_fast[1]
steps_tot = int(ns['STEPS'])
crash_st = int(ns['CRASH'])

OUT = R / 'public' / 'anim' / 'checkpoint-recovery'
dims = {}


def scene_checkpoint_interval_tradeoff():
    sc = Scene(bi('How often should training save?',
                  '检查点间隔：太勤与太稀的代价'), h=296)

    ax = Axes(sc, 'ax', x=48, y=26, w=186, h=168,
              xlim=(0, 125), ylim=(0, 40),
              xticks=[0, 40, 80, 120], yticks=[0, 10, 20, 30, 40],
              xlabel=bi('minutes between saves', '两次存档的间隔（分钟）'),
              ylabel=bi('wasted time (%)', '浪费时间占比 %'))

    sc.polyline('cv-slow', ax.pts(taus, waste_slow), stroke=BLUE, width=2.4, o=0)
    sc.polyline('cv-fast', ax.pts(taus_fast, waste_fast), stroke=TEAL, width=2.4, o=0)

    sc.circle('pt-5', ax.X(5), ax.Y(w5), 4.5, fill=RED, stroke=BG, sw=1.2, o=0)
    sc.circle('pt-120', ax.X(120), ax.Y(w120), 4.5, fill=RED, stroke=BG, sw=1.2, o=0)
    sc.circle('pt-27', ax.X(27), ax.Y(w27), 4.8, fill=BLUE, stroke=BG, sw=1.2, o=0)
    sc.circle('pt-fast', ax.X(t_fast_opt), ax.Y(w_fast_opt), 4.8, fill=TEAL, stroke=BG, sw=1.2, o=0)

    rx = 320
    sc.text('rh', rx, 36, bi(f'crash / {M_min:.0f}m:', f'平均 {M_min:.0f} 分一崩:'),
            size=13, fill=GREY, weight=700, o=0)
    sc.text('r5', rx, 64, bi(f'5m: {w5:.1f}% ✗', f'5 分: {w5:.1f}% ✗'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('r120', rx, 92, bi(f'120m: {w120:.1f}% ✗', f'120 分: {w120:.1f}% ✗'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('r27', rx, 122, bi(f'27m: {w27:.1f}% ✓', f'27 分: {w27:.1f}% ✓'),
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('rf', rx, 152, bi(f'async: {w_fast_opt:.1f}% ✓', f'异步 8.5m: {w_fast_opt:.1f}% ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('rst', rx, 182, bi('save all state!', '须存齐全部状态!'),
            size=13, fill=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 22,
            bi('Pick the sweet-spot interval; save all state',
               '选对存档间隔减少总损耗，并存齐全部状态'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Too frequent (5m -> 33.7%) vs too rare (120m -> 34.8%)
    s1 = ax.show()
    s1.update({
        'rh': {'o': 1},
        'pt-5': {'o': 1, 'fill': YELLOW},
        'pt-120': {'o': 1, 'fill': YELLOW},
        'r5': {'o': 1, 'fill': YELLOW},
        'r120': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Saving every 5 minutes wastes {w5:.1f}% of wall time pausing to write; waiting 120 minutes wastes {w120:.1f}% re-running crashed work.',
                 f'每 5 分钟存一次有 {w5:.1f}% 时间停着写盘；隔 120 分钟才存又有 {w120:.1f}% 时间在崩溃重算。'), s1)

    # Step 2: U-curve & 27-min optimum (18.7% waste)
    sc.change(bi(f'Across failures every {M_min:.0f} minutes with {C_min:.0f}-minute saves, the U-curve bottoms out near 27 minutes at {w27:.1f}% wasted time.',
                 f'平均 {M_min:.0f} 分钟一次故障、每次存档停 {C_min:.0f} 分钟时，损耗曲线在 27 分钟处最低（仅 {w27:.1f}%）。'),
              {'pt-5': {'fill': RED}, 'pt-120': {'fill': RED},
               'r5': {'fill': RED}, 'r120': {'fill': RED},
               'cv-slow': {'o': 1, 'stroke': YELLOW},
               'pt-27': {'o': 1, 'fill': YELLOW},
               'r27': {'o': 1, 'fill': YELLOW}})

    # Step 3: Fast async copy (0.2 min) drops waste to 9.7% at 8.5 min
    sc.change(bi(f'Copying to host memory in {c_fast:.1f} minutes while training continues shifts the best interval to {t_fast_opt:.1f} minutes and cuts waste to {w_fast_opt:.1f}%.',
                 f'先用 {c_fast:.1f} 分钟拷入主机内存再后台写盘，最佳间隔缩至 {t_fast_opt:.1f} 分钟，总浪费降至 {w_fast_opt:.1f}%。'),
              {'cv-slow': {'stroke': BLUE}, 'pt-27': {'fill': BLUE}, 'r27': {'fill': BLUE},
               'cv-fast': {'o': 1, 'stroke': YELLOW},
               'pt-fast': {'o': 1, 'fill': YELLOW},
               'rf': {'o': 1, 'fill': YELLOW}})

    # Step 4: Exact resumption after crash at step 230 of 400
    sc.change(bi(f'Resuming a {steps_tot}-step run after step {crash_st} matches uninterrupted weights only if momentum, random state, data offset and step count are saved.',
                 f'在 {steps_tot} 步训练的第 {crash_st} 步崩溃后，只有连同动量、随机状态、数据位置和步数一并恢复，结果才不走样。'),
              {'cv-fast': {'stroke': TEAL}, 'pt-fast': {'fill': TEAL}, 'rf': {'fill': TEAL},
               'rst': {'o': 1, 'fill': YELLOW}})

    # Step 5: Takeaway
    sc.change(bi('Fast background snapshots shrink both pause and lost work, and complete trainer state makes a resumed run identical to an unbroken one.',
                 '快速异步快照能同时压缩停顿与重算损失，完整保存训练状态则让断点续训与不中断运行完全一致。'),
              {'rst': {'fill': PURPLE}, 'bar': {'o': 1}, 'bt': {'o': 1}})

    return sc


dims['checkpoint-interval-tradeoff'] = scene_checkpoint_interval_tradeoff().write(OUT, 'checkpoint-interval-tradeoff')
print(json.dumps(dims))
