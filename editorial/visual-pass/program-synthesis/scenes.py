import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('program-synthesis')
synthesise = ns['synthesise']
run = ns['run']

domain = (-2, -1, 0, 1, 2)
init_examples = [(0, 1), (1, 2)]
target_fn = lambda x: x * x + 1
expr, trace = synthesise(target_fn, domain, init_examples)

assert trace == [('(x + 1)', -2), ('(1 + (x * x))', None)]
cx_x = trace[0][1]
bad_y = cx_x + 1
true_y = target_fn(cx_x)
assert cx_x == -2 and bad_y == -1 and true_y == 5

xs = list(domain)
ys_line = [x + 1 for x in xs]
ys_quad = [run(expr, x) for x in xs]
assert ys_quad == [5, 2, 1, 2, 5]
n_dom = len(domain)
n_init = len(init_examples)

OUT = R / 'public' / 'anim' / 'program-synthesis'
dims = {}


def scene_counterexample_loop():
    sc = Scene(bi('Using counterexamples to fix a program',
                  '用反例逐步修正合成出的程序'), h=248)

    ax = Axes(sc, 'ax', x=44, y=26, w=206, h=164,
              xlim=(-2.3, 2.3), ylim=(-1.4, 5.6),
              xticks=[-2, -1, 0, 1, 2], yticks=[0, 2, 4],
              xlabel='x', ylabel='y', shown=False)

    # Candidate curve: starts as line x + 1, morphs into 1 + x*x
    sc.polyline('cand-curve', ax.pts(xs, ys_line), color=YELLOW, sw=2.6, o=0)

    # Counterexample vertical discrepancy at x = -2 (from -1 to 5)
    sc.line('cx-gap', ax.X(cx_x), ax.Y(bad_y), ax.X(cx_x), ax.Y(true_y),
            stroke=RED, width=2.0, dash='4 3', o=0)
    sc.circle('p-bad', ax.X(cx_x), ax.Y(bad_y), 5.0, fill=RED, o=0)

    # Domain target points
    for i, (xv, yv) in enumerate(zip(xs, ys_quad)):
        sc.circle(f'pt-{i}', ax.X(xv), ax.Y(yv), 5.2, fill=BLUE, o=0)

    # Right status panel (clear of axes)
    sc.rect('card', 264, 38, 120, 128, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('c-head', 324, 66, bi(f'{n_init} examples', f'{n_init} 个初始样本'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('c-prog', 324, 104, bi('x + 1', 'x + 1'),
            size=14, color=WHITE, weight=700, o=0)
    sc.text('c-stat', 324, 140, bi('fits samples', '符合当前样本'),
            size=13, color=GREY, weight=600, o=0)

    # Step 1: 2 initial examples (0, 1) and (1, 2)
    s1 = ax.show(1)
    s1.update({
        'pt-2': {'o': 1, 'fill': YELLOW},
        'pt-3': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1},
        'c-head': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In this teaching example, start with two input-output examples: 0 becomes 1, and 1 becomes 2.',
                 '在这个教学例子里，最初只给两个输入输出例子：0 变成 1，1 变成 2。'), s1)

    # Step 2: Smallest fitting program is x + 1
    sc.change(bi('Search picks the smallest matching program, adding 1, which passes right through both points.',
                 '搜索先选出符合样本的最短程序“加 1”，直线穿过这两个点。'), {
        'pt-2': {'fill': BLUE}, 'pt-3': {'fill': BLUE}, 'c-head': {'fill': BLUE},
        'cand-curve': {'o': 1, 'stroke': YELLOW},
        'c-prog': {'o': 1, 'fill': YELLOW},
        'c-stat': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Verifier finds counterexample at x = -2 (-1 vs 5)
    sc.change(bi(f'The verifier checks all {n_dom} inputs and catches a mismatch at {cx_x}: the line gives {bad_y}, not {true_y}.',
                 f'验证器检查全部 {n_dom} 个输入，在 {cx_x} 处抓到反例：直线算得 {bad_y}，而正确值是 {true_y}。'), {
        'cand-curve': {'stroke': RED},
        'p-bad': {'o': 1, 'fill': RED},
        'pt-0': {'o': 1, 'fill': YELLOW},
        'cx-gap': {'o': 1, 'stroke': YELLOW},
        'c-prog': {'fill': RED, 'text': bi('✗ x + 1', '✗ x + 1')},
        'c-stat': {'fill': YELLOW, 'text': bi(f'fails at x = {cx_x}', f'x = {cx_x} 处失配')},
    })

    # Step 4: Add counterexample (-2, 5); curve morphs into 1 + x*x
    sc.change(bi('Adding that failing input to the examples rules out the line and yields 1 plus x squared.',
                 '把该反例加入样本集排除直线后，新一轮搜索找到“x 的平方加 1”。'), {
        'p-bad': {'o': 0}, 'cx-gap': {'o': 0},
        'pt-0': {'fill': BLUE},
        'c-head': {'text': bi('3 examples', '3 个累积样本'), 'fill': BLUE},
        'cand-curve': {'points': pts_str(ax.pts(xs, ys_quad)), 'stroke': YELLOW},
        'c-prog': {'fill': YELLOW, 'text': bi('1 + x × x', '1 + x × x')},
        'c-stat': {'fill': YELLOW, 'text': bi('re-checking...', '重新全量验证')},
    })

    # Step 5: Verifier confirms all 5 domain points; takeaway
    sc.change(bi(f'Every 1 of the {n_dom} inputs now matches: examples guide search, while counterexamples remove ambiguity.',
                 f'全部 {n_dom} 个输入均通过核验：例子负责引导搜索，反例负责消除歧义。'), {
        'cand-curve': {'stroke': TEAL},
        'pt-0': {'fill': TEAL}, 'pt-1': {'o': 1, 'fill': TEAL},
        'pt-2': {'fill': TEAL}, 'pt-3': {'fill': TEAL}, 'pt-4': {'o': 1, 'fill': TEAL},
        'c-prog': {'fill': TEAL, 'text': bi('✓ 1 + x × x', '✓ 1 + x × x')},
        'c-stat': {'fill': TEAL, 'text': bi(f'✓ all {n_dom} inputs', f'✓ {n_dom} 个输入全对')},
    })

    return sc


dims['counterexample-loop'] = scene_counterexample_loop().write(OUT, 'counterexample-loop')
print(json.dumps(dims))
