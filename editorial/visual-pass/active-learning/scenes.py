import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('active-learning')
identify_threshold = ns['identify_threshold']
random_query_expectation = ns['random_query_expectation']

n = 7
truth = 5
v_final, trace, done_final = identify_threshold(n, lambda x: int(x >= truth))
v_b1, trace_b1, done_b1 = identify_threshold(n, lambda x: int(x >= truth), budget=1)

# All 8 costs and exact random baseline
costs = [len(identify_threshold(n, lambda x, t=t: int(x >= t))[1]) for t in range(1, n + 2)]
active_mean = F(sum(costs), len(costs))
rand_mean = random_query_expectation(n)

# Noisy-oracle counterexample from Research section: flip first answer on truth = 5
call_idx = [0]
def noisy_oracle(x):
    call_idx[0] += 1
    ans = int(x >= truth)
    return 1 - ans if call_idx[0] == 1 else ans

v_noisy, trace_noisy, done_noisy = identify_threshold(n, noisy_oracle)

OUT = R / 'public' / 'anim' / 'active-learning'
dims = {}


def scene_version_space_halving_trace():
    sc = Scene(bi('Version-space halving on n = 7 (truth θ = 5)',
                  'n = 7、真值 θ = 5 的版本空间逐次减半'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=178, h=124,
              xlim=(-0.6, 3.6), ylim=(0, 9.2),
              xticks=[], yticks=[0, 2, 4, 6, 8],
              xlabel='', ylabel=bi('|Vₜ|', '剩余候选数 |Vₜ|'), shown=False)
    sc.text('xl-t', 135, ax.Y(0) + 36, bi('query step', '查询步'), size=13, color=GREY, o=0)

    counts = [n + 1, trace[0][2], trace[1][2], trace[2][2]]
    xlabels = [bi('init', '初始'), f'x={trace[0][0]}', f'x={trace[1][0]}', f'x={trace[2][0]}']
    cols = [GREY, BLUE, PURPLE, TEAL]
    for i, (lbl, cnt, col) in enumerate(zip(xlabels, counts, cols)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(cnt)
        sc.rect(f'b-{i}', cx - 14, yv, 28, ax.Y(0) - yv,
                fill=col, fill_opacity=0.80, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 6, str(cnt), size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 232, 46, 162, 166, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 64, bi('Surviving Vₜ', '剩余候选集 Vₜ'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 86, bi(f'x={trace[0][0]}→{trace[0][1]}: {v_b1}', f'x={trace[0][0]}→{trace[0][1]}: {v_b1}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 313, 108, bi(f'budget=1: done={done_b1}', f'预算1: 完成={done_b1}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r3', 313, 130, f'x={trace[1][0]}→{trace[1][1]}: (5, 6)', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 313, 152, f'x={trace[2][0]}→{trace[2][1]}: θ = {v_final[0]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 313, 174, bi(f'3 queries (2³ = {n + 1})', f'3 次查询 (2³ = {n + 1})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r6', 313, 198, bi(f'2 bits ≤ 4 paths < {n + 1}', f'2 次 ≤ 4 序列 < {n + 1}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Balanced queries halve |Vₜ| each step: 8 → 4 → 2 → 1',
               '均衡查询每步将候选数减半：8 → 4 → 2 → 1'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Init 8, first query x=4 -> 0 leaves {5,6,7,8} (budget=1 stops with False)
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'b-0': {'o': 1}, 'l-0': {'o': 1},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'Starting with {n + 1} candidate thresholds, querying x = {trace[0][0]} returns {trace[0][1]} and leaves {v_b1}; a 1-query budget stops with identified = {done_b1}.',
                 f'从 {n + 1} 个候选阈值出发，首问 x = {trace[0][0]} 得 {trace[0][1]}，剩下 {v_b1}；若预算只有 1 次，则以 identified = {done_b1} 停止。'), s1)

    # Step 2: Second query x=6 -> 1 leaves {5, 6}
    sc.change(bi(f'Next, balanced selection asks x = {trace[1][0]} and receives {trace[1][1]}, halving the surviving version space to {trace[1][2]} thresholds (5, 6).',
                 f'接着均衡选择询问 x = {trace[1][0]} 并得回答 {trace[1][1]}，把版本空间再减半至 {trace[1][2]} 个候选 (5, 6)。'), {
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': GREY},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Third query x=5 -> 1 identifies θ = 5
    sc.change(bi(f'The third query x = {trace[2][0]} returns {trace[2][1]}, leaving unique threshold θ = {v_final[0]} (done = {done_final}) in {len(trace)} labels.',
                 f'第三次查询 x = {trace[2][0]} 得 {trace[2][1]}，在 {len(trace)} 次标注内唯一识别出 θ = {v_final[0]}（完成 = {done_final}）。'), {
        'b-2': {'stroke': PURPLE}, 'l-2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (show at most 4 transcripts count on stage)
    sc.change(bi(f'Two binary answers yield at most 4 transcripts, fewer than {n + 1}; three balanced queries hit the exact noiseless worst-case bound.',
                 f'两次二元回答至多产生 4 种序列，少于 {n + 1} 种可能；三次均衡查询恰好达到无噪最坏情况界。'), {
        'b-3': {'stroke': TEAL}, 'l-3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'r6': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_active_vs_random_and_noise_trap():
    sc = Scene(bi('Active vs random cost & noisy-label failure',
                  '主动与随机成本对比及噪声标签失效'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=182, h=124,
              xlim=(-0.6, 2.7), ylim=(0, 6.2),
              xticks=[], yticks=[0, 2, 4, 6],
              xlabel='', ylabel=bi('queries', '查询次数'), shown=False)
    sc.text('xl-t', 137, ax.Y(0) + 36, bi('policy / oracle', '策略 / 标注'), size=13, color=GREY, o=0)

    bars = [
        (0, bi('active', '主动'), float(active_mean), f'{active_mean}', TEAL, 'middle', 0),
        (1, bi('random', '随机'), float(rand_mean), f'{rand_mean}', BLUE, 'middle', 0),
        (2, bi('1-flip', '首答翻转'), float(len(trace_noisy)),
         bi(f'{len(trace_noisy)} (θ={v_noisy[0]})', f'{len(trace_noisy)} 次（θ={v_noisy[0]}）'), RED, 'middle', 0),
    ]
    for i, lbl, val, txt, col, anc, dx in bars:
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        sc.rect(f'b-{i}', cx - 12, yv, 24, ax.Y(0) - yv,
                fill=col, fill_opacity=0.80, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx + dx, yv - 6, txt, size=13, color=col, weight=700, anchor=anc, o=0)

    # Right summary card
    sc.rect('card', 240, 48, 152, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 68, bi('Exact pool n = 7', 'n = 7 精确结果'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 94, bi(f'Active mean = {active_mean}', f'主动均值 = {active_mean}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 316, 118, bi(f'Random mean = {rand_mean}', f'随机均值 = {rand_mean}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 316, 144, bi(f'Flip x={trace_noisy[0][0]}→{trace_noisy[0][1]}', f'翻转 x={trace_noisy[0][0]}→{trace_noisy[0][1]}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 316, 168, bi(f'Returns θ={v_noisy[0]} (≠{truth})', f'返回 θ={v_noisy[0]} (≠{truth})'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 316, 190, bi(f'identified = {done_noisy}', f'完成标记 = {done_noisy}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Singleton version space ≠ proof labels were right',
               '版本空间只剩一个假设，不证明标签没有出错'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Active querying uses 3 labels for every threshold
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Under a uniform prior over the 8 thresholds, balanced active querying uses {active_mean} labels for every single threshold (mean {active_mean}).',
                 f'在 8 个阈值均匀先验下，均衡主动查询对每个真值都只需 {active_mean} 次标注（精确均值 {active_mean}）。'), s1)

    # Step 2: Random without replacement has exact mean 5
    sc.change(bi(f'Querying unqueried points uniformly at random without replacement costs exact mean {rand_mean} labels before one threshold remains.',
                 f'若改为从未查询池均匀随机不放回抽问，精确平均需要 {rand_mean} 次标注才能只剩一个候选。'), {
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Flipping the first answer on truth = 5 takes 3 queries and returns identified = True for wrong threshold 4
    sc.change(bi(f'Flipping the first answer on truth {truth} (x = {trace_noisy[0][0]} → {trace_noisy[0][1]}) finishes in {len(trace_noisy)} queries and returns wrong θ = {v_noisy[0]} (identified = {done_noisy}).',
                 f'若真值 {truth} 首问翻转（x = {trace_noisy[0][0]} → {trace_noisy[0][1]}），经 {len(trace_noisy)} 次查询仍会对错误 θ = {v_noisy[0]} 返回 {done_noisy}。'), {
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Exact elimination assumes a noiseless realizable oracle; keep an independent test set and compare strategies at equal labeling cost.',
                 '精确排除依赖无噪可实现假设；实际应用中应保留独立测试集，并在相同标注预算下比较策略。'), {
        'b-2': {'stroke': RED}, 'l-2': {'fill': RED},
        'r3': {'fill': RED}, 'r4': {'fill': RED}, 'r5': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('version-space-halving-trace', scene_version_space_halving_trace),
                 ('active-vs-random-and-noise-trap', scene_active_vs_random_and_noise_trap)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
