import json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Parse the exact campus walkway facts and verified SWI-Prolog output from the article
mdx = (R / 'src' / 'content' / 'articles' / 'en' / 'prolog.mdx').read_text()
edges = tuple(re.findall(r'^edge\((\w+),\s*(\w+)\)\.', mdx, re.M))
assert len(edges) == 6


def solve_routes(x, y, deep_first=False):
    out = []
    if not deep_first:
        for u, v in edges:
            if (u, v) == (x, y):
                out.append([x, y])
        for u, z in edges:
            if u == x:
                for rest in solve_routes(z, y, deep_first):
                    out.append([x] + rest)
    else:
        for u, z in edges:
            if u == x:
                for rest in solve_routes(z, y, deep_first):
                    out.append([x] + rest)
        for u, v in edges:
            if (u, v) == (x, y):
                out.append([x, y])
    return out


routes_base = solve_routes('atrium', 'exit', deep_first=False)
routes_deep = solve_routes('atrium', 'exit', deep_first=True)
assert routes_base == [['atrium', 'lab', 'exit'],
                       ['atrium', 'lab', 'garden', 'exit'],
                       ['atrium', 'cafe', 'garden', 'exit']]
assert routes_deep == [['atrium', 'lab', 'garden', 'exit'],
                       ['atrium', 'lab', 'exit'],
                       ['atrium', 'cafe', 'garden', 'exit']]
assert 'routes([[atrium,lab,exit],[atrium,lab,garden,exit],[atrium,cafe,garden,exit]])' in mdx
assert 'recursive_clause_first([[atrium,lab,garden,exit],[atrium,lab,exit],[atrium,cafe,garden,exit]])' in mdx

n_edges = len(edges)
n_routes = len(routes_base)
hops_short = len(routes_base[0]) - 1
hops_long = len(routes_deep[0]) - 1

OUT = R / 'public' / 'anim' / 'prolog'


def scene_campus_route_search_order():
    sc = Scene(bi('How clause order picks the first route',
                  '子句顺序如何决定哪条路线先出现'), h=268)

    # 6 campus walkway arrows (all in clear corridors, drawn before boxes and texts)
    sc.arrow('e-al', 92, 88, 126, 50, stroke=GREY, width=2.0, o=0)
    sc.arrow('e-ac', 92, 104, 126, 142, stroke=GREY, width=2.0, o=0)
    sc.arrow('e-le', 198, 42, 316, 62, stroke=GREY, width=2.0, o=0)
    sc.arrow('e-lg', 198, 52, 232, 82, stroke=GREY, width=2.0, o=0)
    sc.arrow('e-cg', 198, 142, 232, 110, stroke=GREY, width=2.0, o=0)
    sc.arrow('e-ge', 298, 90, 316, 76, stroke=GREY, width=2.0, o=0)

    # 5 place boxes + 2 bottom answer/comparison bars (all rects before texts)
    sc.rect('b-atr', 20, 82, 72, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-lab', 126, 30, 72, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-caf', 126, 134, 72, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-gar', 226, 82, 72, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-ext', 316, 56, 66, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    sc.rect('ans-box', 20, 180, 360, 30, fill='#172136', stroke=DIM, sw=1.6, rx=7, o=0)
    sc.rect('bar', 20, 218, 360, 32, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Texts
    sc.text('t-atr', 56, 101, bi('atrium', '中庭'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-lab', 162, 49, bi('lab', '实验室'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-caf', 162, 153, bi('cafe', '咖啡厅'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-gar', 262, 101, bi('garden', '花园'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-ext', 349, 75, bi('exit', '出口'), size=13, fill=WHITE, weight=700, o=0)

    sc.text('ans-txt', 200, 200,
            bi('Query: atrium → ? → exit', '查询：中庭 → ? → 出口'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('bar-txt', 200, 239,
            bi('Base first: lab→exit #1  |  Recursive first: garden #1',
               '基例在前：直达线第 1  ｜  递归在前：花园线第 1'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Campus walkways and query atrium -> exit
    sc.change(bi(f'This campus has {n_edges} one-way walkways. A Prolog query asks for routes from the atrium to the exit.',
                 f'园区共有 {n_edges} 条单向步道。Prolog 查询要求找出从中庭到出口的路线。'), {
        'e-al': {'o': 1}, 'e-ac': {'o': 1}, 'e-le': {'o': 1},
        'e-lg': {'o': 1}, 'e-cg': {'o': 1}, 'e-ge': {'o': 1},
        'b-atr': {'o': 1, 'stroke': YELLOW}, 't-atr': {'o': 1, 'fill': YELLOW},
        'b-lab': {'o': 1}, 't-lab': {'o': 1},
        'b-caf': {'o': 1}, 't-caf': {'o': 1},
        'b-gar': {'o': 1}, 't-gar': {'o': 1},
        'b-ext': {'o': 1, 'stroke': YELLOW}, 't-ext': {'o': 1, 'fill': YELLOW},
        'ans-box': {'o': 1}, 'ans-txt': {'o': 1},
    })

    # Step 2: Base clause first -> #1 [atrium, lab, exit]
    sc.change(bi(f'With the direct-edge rule first, Prolog steps to the lab and checks direct edges first, finding route 1 in {hops_short} hops.',
                 f'把直接边规则放前面时，Prolog 先到实验室并优先查直达边，第 1 个找到 {hops_short} 步短线。'), {
        'e-al': {'stroke': YELLOW, 'sw': 2.6},
        'e-le': {'stroke': YELLOW, 'sw': 2.6},
        'b-lab': {'stroke': YELLOW}, 't-lab': {'fill': YELLOW},
        'ans-box': {'stroke': YELLOW},
        'ans-txt': {'text': bi('#1: atrium → lab → exit',
                               '答案 #1：中庭 → 实验室 → 出口'), 'fill': YELLOW},
    })

    # Step 3: Backtrack at lab to recursive clause -> #2 [atrium, lab, garden, exit]
    sc.change(bi('Asking for the next answer backtracks at the lab and tries recursion, finding route 2 through the garden.',
                 '请求下一个答案时，在实验室处回溯改走递归分支，第 2 个找到经花园的路线。'), {
        'e-le': {'stroke': TEAL, 'sw': 2.0},
        'e-lg': {'stroke': YELLOW, 'sw': 2.6},
        'e-ge': {'stroke': YELLOW, 'sw': 2.6},
        'b-gar': {'stroke': YELLOW}, 't-gar': {'fill': YELLOW},
        'ans-txt': {'text': bi('#2: atrium → lab → garden → exit',
                               '答案 #2：中庭 → 实验室 → 花园 → 出口'), 'fill': YELLOW},
    })

    # Step 4: Backtrack to atrium -> cafe -> garden -> exit (#3)
    sc.change(bi(f'Backtracking to the atrium tries the cafe walkway last, completing all {n_routes} valid routes to the exit.',
                 f'再回溯到中庭改走咖啡厅步道，找齐通往出口的全部 {n_routes} 条合法路线。'), {
        'e-al': {'stroke': TEAL, 'sw': 2.0}, 'e-lg': {'stroke': TEAL, 'sw': 2.0},
        'b-lab': {'stroke': TEAL}, 't-lab': {'fill': WHITE},
        'e-ac': {'stroke': YELLOW, 'sw': 2.6},
        'e-cg': {'stroke': YELLOW, 'sw': 2.6},
        'e-ge': {'stroke': YELLOW, 'sw': 2.6},
        'b-caf': {'stroke': YELLOW}, 't-caf': {'fill': YELLOW},
        'ans-txt': {'text': bi('#3: atrium → cafe → garden → exit',
                               '答案 #3：中庭 → 咖啡厅 → 花园 → 出口'), 'fill': YELLOW},
    })

    # Step 5: Swap the two rules (recursive first) -> 3-hop garden path arrives #1!
    sc.change(bi(f'Swap the two rules so recursion comes first: Prolog dives into the garden first, returning the {hops_long}-hop route 1st.',
                 f'对调两条规则让递归排在前面：搜索先深入花园，{hops_long} 步长线反而第 1 个返回。'), {
        'e-ac': {'stroke': TEAL, 'sw': 2.0}, 'e-cg': {'stroke': TEAL, 'sw': 2.0},
        'b-caf': {'stroke': TEAL}, 't-caf': {'fill': WHITE},
        'e-al': {'stroke': YELLOW, 'sw': 2.6},
        'e-lg': {'stroke': YELLOW, 'sw': 2.6},
        'e-ge': {'stroke': YELLOW, 'sw': 2.6},
        'b-lab': {'stroke': YELLOW}, 't-lab': {'fill': YELLOW},
        'b-gar': {'stroke': YELLOW}, 't-gar': {'fill': YELLOW},
        'ans-txt': {'text': bi('Swapped #1: atrium → lab → garden → exit',
                               '对调后 #1：中庭 → 实验室 → 花园 → 出口'), 'fill': YELLOW},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bar-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('Logic says which routes are valid; clause and fact order decide which answer arrives first—and whether search finishes.',
                 '逻辑规则决定哪些答案成立；子句与事实顺序决定谁先出现，甚至搜索能否终止。'), {
        'e-al': {'stroke': TEAL, 'sw': 2.0}, 'e-lg': {'stroke': TEAL, 'sw': 2.0},
        'e-ge': {'stroke': TEAL, 'sw': 2.0},
        'b-atr': {'stroke': TEAL}, 't-atr': {'fill': TEAL},
        'b-lab': {'stroke': TEAL}, 't-lab': {'fill': WHITE},
        'b-gar': {'stroke': TEAL}, 't-gar': {'fill': WHITE},
        'b-ext': {'stroke': TEAL}, 't-ext': {'fill': TEAL},
        'ans-box': {'stroke': TEAL}, 'ans-txt': {'fill': TEAL},
        'bar': {'stroke': TEAL}, 'bar-txt': {'fill': TEAL},
    })

    return sc


dims = {'campus-route-search-order': scene_campus_route_search_order().write(OUT, 'campus-route-search-order')}
print(json.dumps(dims))
