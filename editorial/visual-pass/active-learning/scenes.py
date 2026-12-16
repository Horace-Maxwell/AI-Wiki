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
    sc = Scene(bi('Halving choices by asking near the middle',
                  '每次往中间问，把可能答案减半'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=178, h=124,
              xlim=(-0.6, 3.6), ylim=(0, 9.2),
              xticks=[], yticks=[0, 2, 4, 6, 8],
              xlabel='', ylabel=bi('choices left', '剩余可能数'), shown=False)
    sc.text('xl-t', 135, ax.Y(0) + 36, bi('question asked', '提问步骤'), size=13, color=GREY, o=0)

    counts = [n + 1, trace[0][2], trace[1][2], trace[2][2]]
    xlabels = [bi('start', '开始'), f'x={trace[0][0]}', f'x={trace[1][0]}', f'x={trace[2][0]}']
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
    sc.text('ch', 313, 64, bi(f'Cutoffs 1 to {n + 1}', f'候选分界点 1 至 {n + 1}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 86, bi(f'Ask {trace[0][0]} → {trace[0][1]}: keep {v_b1[0]}–{v_b1[-1]}', f'问 {trace[0][0]} 得 {trace[0][1]}：留 {v_b1[0]}–{v_b1[-1]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 313, 108, bi('Stop at 1: not sure', '只问 1 次：尚未确定'), size=13, color=GREY, weight=700, o=0)
    sc.text('r3', 313, 130, bi(f'Ask {trace[1][0]} → {trace[1][1]}: keep 5, 6', f'问 {trace[1][0]} 得 {trace[1][1]}：留 5, 6'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 313, 152, bi(f'Ask {trace[2][0]} → {trace[2][1]}: cutoff {v_final[0]}', f'问 {trace[2][0]} 得 {trace[2][1]}：分界 {v_final[0]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 313, 174, bi(f'{len(trace)} questions (2³ = {n + 1})', f'{len(trace)} 次提问 (2³ = {n + 1})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r6', 313, 198, bi(f'2 answers: ≤ 4 cases', f'问 2 次至多 4 种结果'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Splitting near the middle halves choices: 8 → 4 → 2 → 1',
               '每次往中间问，候选逐次减半：8 → 4 → 2 → 1'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Init 8, first query x=4 -> 0 leaves {5,6,7,8}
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
    sc.change(bi(f'In this small example, one hidden cutoff decides every answer. Asking at {trace[0][0]} gets {trace[0][1]}, so only {trace[0][2]} of the {n + 1} cutoffs remain.',
                 f'在这个小例子里，一个隐藏的分界点决定每个回答。问 {trace[0][0]} 得 {trace[0][1]}，{n + 1} 个候选只剩 {trace[0][2]} 个。'), s1)

    # Step 2: Second query x=6 -> 1 leaves {5, 6}
    sc.change(bi(f'Asking near the new middle at {trace[1][0]} returns {trace[1][1]}, cutting the remaining choices in half again to just 5 and 6.',
                 f'再问剩余范围中间的 {trace[1][0]} 得 {trace[1][1]}，把候选再次减半，只剩 5 和 6。'), {
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': GREY},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Third query x=5 -> 1 identifies θ = 5
    sc.change(bi(f'One last question at {trace[2][0]} returns {trace[2][1]}, pinpointing the hidden cutoff {v_final[0]} in {len(trace)} questions.',
                 f'最后问 {trace[2][0]} 得 {trace[2][1]}，共花 {len(trace)} 次提问就锁定隐藏分界点 {v_final[0]}。'), {
        'b-2': {'stroke': PURPLE}, 'l-2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'Two yes-or-no answers give at most 4 outcomes—too few for {n + 1} cutoffs—so {len(trace)} balanced questions are the best noiseless guarantee here.',
                 f'两次二选一回答最多只有 4 种结果，不够区分 {n + 1} 个分界点；在此无噪设定下，{len(trace)} 次对半提问已达最优。'), {
        'b-3': {'stroke': TEAL}, 'l-3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'r6': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_active_vs_random_and_noise_trap():
    sc = Scene(bi('Fewer questions, unless a label is wrong',
                  '提问更省，但一个错标签就会误导'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=182, h=124,
              xlim=(-0.6, 2.7), ylim=(0, 6.2),
              xticks=[], yticks=[0, 2, 4, 6],
              xlabel='', ylabel=bi('questions', '提问次数'), shown=False)
    sc.text('xl-t', 137, ax.Y(0) + 36, bi('way of asking', '提问方式与标注情况'), size=13, color=GREY, o=0)

    bars = [
        (0, bi('halving', '对半问'), float(active_mean), f'{active_mean}', TEAL, 'middle', 0),
        (1, bi('random', '随机问'), float(rand_mean), f'{rand_mean}', BLUE, 'middle', 0),
        (2, bi('1 wrong', '首答出错'), float(len(trace_noisy)),
         bi(f'{len(trace_noisy)} (gets {v_noisy[0]})', f'{len(trace_noisy)}（误得 {v_noisy[0]}）'), RED, 'middle', 0),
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
    sc.text('ch', 316, 68, bi(f'Pool of {n} items', f'{n} 个待问样本池'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 94, bi(f'Halving avg: {active_mean}', f'对半问平均：{active_mean} 次'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 316, 118, bi(f'Random avg: {rand_mean}', f'随机问平均：{rand_mean} 次'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 316, 144, bi(f'Ask {trace_noisy[0][0]}, told {trace_noisy[0][1]} (wrong)', f'问 {trace_noisy[0][0]}，误得 {trace_noisy[0][1]}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 316, 168, bi(f'Picks {v_noisy[0]} (not {truth})', f'误选 {v_noisy[0]}（真值 {truth}）'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 316, 190, bi('Reports: sure (wrong)', '结果：看似确定实则错'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('One choice left does not prove the labels were right',
               '只剩一个候选，不代表此前的标签没有出错'),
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
    sc.change(bi(f'Across all {n + 1} equally likely cutoffs in this small {n}-item pool, halving always finishes in {active_mean} questions.',
                 f'在这个 {n} 个点的小样本池里，若 {n + 1} 个分界点等可能，对半提问每次都只需 {active_mean} 问。'), s1)

    # Step 2: Random without replacement has exact mean 5
    sc.change(bi(f'Picking unasked items at random without repeats takes {rand_mean} questions on average before only one cutoff fits.',
                 f'若改为不重复地随机挑点提问，平均要花 {rand_mean} 问才能只剩一个符合的分界点。'), {
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Flipping the first answer on truth = 5
    sc.change(bi(f'If the first answer on true cutoff {truth} is flipped by mistake, elimination drops {truth} and settles on wrong cutoff {v_noisy[0]} in {len(trace_noisy)} questions.',
                 f'若真值为 {truth} 时第一次回答弄反了，排除法会把 {truth} 删掉，在 {len(trace_noisy)} 问后错误锁定 {v_noisy[0]}。'), {
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small noiseless model, strict elimination trusts every label—so test on separate data and compare methods at equal cost.',
                 '在这个无噪小模型里，严格排除法轻信每个标签；实际应用须留独立测试集并按同等成本比较。'), {
        'b-2': {'stroke': RED}, 'l-2': {'fill': RED},
        'r3': {'fill': RED}, 'r4': {'fill': RED}, 'r5': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('version-space-halving-trace', scene_version_space_halving_trace),
                 ('active-vs-random-and-noise-trap', scene_active_vs_random_and_noise_trap)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
