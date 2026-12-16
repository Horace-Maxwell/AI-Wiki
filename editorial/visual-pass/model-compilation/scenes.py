import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('model-compilation')
trace_fn = ns['trace']
block_fn = ns['block']
x_ex = ns['x_example']
params = ns['params']
count_ops = ns['count_ops']
traffic_fn = ns['traffic']
fold_constants = ns['fold_constants']
to_affine = ns['to_affine']
reachable = ns['reachable']

g0, out0 = trace_fn(block_fn, x_ex, params)
all_ids0 = list(range(len(g0.nodes)))
ops_eager = int(count_ops(g0, all_ids0))
t_eager = int(traffic_fn(g0, all_ids0))

n_fold = int(fold_constants(g0))
ops_fold = int(count_ops(g0, range(len(g0.nodes))))

to_affine(g0, out0)
live_s = reachable(g0, out0)
ops_simp = int(count_ops(g0, live_s))
t_simp = int(traffic_fn(g0, live_s))

t_fused = int(ns['fused'])
ratio = t_eager / t_fused

OUT = R / 'public' / 'anim' / 'model-compilation'
dims = {}


def scene_graph_rewrite_and_fusion():
    sc = Scene(bi('Graph rewrites and kernel fusion',
                  '模型编译：化简计算图并融合成单核'), h=296)

    # Top: Computation graph nodes & edges
    sc.rect('nx', 14, 54, 34, 26, fill='#131c30', stroke=BLUE, sw=1.3, rx=4, o=0)
    sc.text('tx', 31, 72, 'x', size=13, fill=WHITE, weight=700, o=0)

    sc.rect('nc', 70, 14, 88, 24, fill='#131c30', stroke=PURPLE, sw=1.3, rx=4, o=0)
    sc.text('tc', 114, 31, bi('√(var+ε)', '√(方差+ε)'), size=13, fill=PURPLE, weight=700, o=0)

    sc.rect('nn', 66, 54, 72, 26, fill='#131c30', stroke=BLUE, sw=1.3, rx=4, o=0)
    sc.text('tn', 102, 72, bi('norm', '归一化'), size=13, fill=BLUE, weight=700, o=0)

    sc.rect('nm', 154, 54, 74, 26, fill='#131c30', stroke=BLUE, sw=1.3, rx=4, o=0)
    sc.text('tm', 191, 72, bi('0.5h+0.5x', '残差混合'), size=13, fill=BLUE, weight=700, o=0)

    # Simplified affine fma node (replaces norm + mix in Step 3)
    sc.rect('nf', 84, 54, 126, 26, fill='#131c30', stroke=TEAL, sw=1.5, rx=4, o=0)
    sc.text('tf', 147, 72, bi('s·x + b', '缩放平移 s·x+b'), size=13, fill=TEAL, weight=700, o=0)

    # Dead debug node
    sc.rect('nd', 98, 96, 100, 24, fill='#131c30', stroke=RED, sw=1.3, dash='3 2', rx=4, o=0)
    sc.text('td', 148, 113, bi('exp (unused)', 'exp (未用)'), size=13, fill=RED, weight=700, o=0)

    sc.rect('nr', 246, 54, 66, 26, fill='#131c30', stroke=BLUE, sw=1.3, rx=4, o=0)
    sc.text('tr', 279, 72, bi('ReLU', '激活层'), size=13, fill=BLUE, weight=700, o=0)

    sc.rect('ny', 332, 54, 48, 26, fill='#131c30', stroke=TEAL, sw=1.3, rx=4, o=0)
    sc.text('ty', 356, 72, bi('out', '输出'), size=13, fill=WHITE, weight=700, o=0)

    # Outer fused kernel capsule (Step 4)
    sc.rect('fcap', 76, 46, 244, 42, fill='none', stroke=TEAL, sw=2.0, dash='5 3', rx=8, o=0)

    # Graph arrows
    sc.arrow('a-xn', 48, 67, 66, 67, stroke=GREY, width=1.5, o=0)
    sc.arrow('a-cn', 114, 38, 114, 54, stroke=PURPLE, width=1.5, o=0)
    sc.arrow('a-nm', 138, 67, 154, 67, stroke=GREY, width=1.5, o=0)
    sc.arrow('a-nd', 114, 80, 114, 96, stroke=RED, width=1.5, o=0)
    sc.arrow('a-mr', 228, 67, 246, 67, stroke=GREY, width=1.5, o=0)
    sc.arrow('a-xf', 48, 67, 84, 67, stroke=TEAL, width=1.6, o=0)
    sc.arrow('a-fr', 210, 67, 246, 67, stroke=TEAL, width=1.6, o=0)
    sc.arrow('a-ry', 312, 67, 332, 67, stroke=GREY, width=1.5, o=0)

    # Bottom: Memory traffic meter across the 3 compilation stages
    sc.text('mh', 200, 138, bi('elements moved through device memory', '设备显存读写的元素总数'),
            size=13, fill=GREY, weight=700, o=0)

    x0 = 104.0
    max_w = 166.0
    rows = [
        (bi('11 kernels', '11 个核'), t_eager, RED, f'{t_eager:,}'),
        (bi('2 kernels', '2 个核'), t_simp, BLUE, f'{t_simp:,}'),
        (bi('1 fused', '1 个融合核'), t_fused, TEAL,
         bi(f'{t_fused:,} ({ratio:.1f}× ✓)', f'{t_fused:,} (省{ratio:.1f}倍✓)')),
    ]
    for r, (rlab, val, col, rtxt) in enumerate(rows):
        yr = 152.0 + r * 30.0
        sc.text(f'ml-{r}', 54, yr + 13, rlab, size=13, fill=GREY, weight=700, o=0)
        bw = val / t_eager * max_w
        sc.rect(f'mb-{r}', x0, yr, bw, 16, fill=col, stroke=col, sw=0.8, rx=2, o=0)
        sc.text(f'mv-{r}', 334, yr + 13, rtxt, size=13, fill=col, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 22,
            bi('Fold constants, drop dead ops, fuse into 1 loop',
               '折叠常量、删死代码并融合成单核，省去中间读写'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Traced eager graph (11 ops, 19,587 elements)
    sc.change(bi(f'In a toy example, running a small model step by step records {ops_eager} operations, moving {t_eager:,} numbers in and out of memory.',
                 f'在一个玩具例子里，一步一步地运行小模型，记下 {ops_eager} 个运算，在内存里搬进搬出 {t_eager:,} 个数。'),
              {'nx': {'o': 1}, 'tx': {'o': 1},
               'nc': {'o': 1}, 'tc': {'o': 1},
               'nn': {'o': 1}, 'tn': {'o': 1},
               'nm': {'o': 1}, 'tm': {'o': 1},
               'nd': {'o': 1}, 'td': {'o': 1},
               'nr': {'o': 1}, 'tr': {'o': 1},
               'ny': {'o': 1}, 'ty': {'o': 1},
               'a-xn': {'o': 1}, 'a-cn': {'o': 1}, 'a-nm': {'o': 1},
               'a-nd': {'o': 1}, 'a-mr': {'o': 1}, 'a-ry': {'o': 1},
               'mh': {'o': 1},
               'ml-0': {'o': 1, 'fill': YELLOW},
               'mb-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'mv-0': {'o': 1, 'fill': YELLOW}})

    # Step 2: Constant folding (2 ops evaluated at compile time -> 9 ops)
    sc.change(bi(f'Steps that use only fixed numbers are worked out ahead of time. {n_fold} are removed, leaving {ops_fold} operations to run.',
                 f'只用固定数字的步骤，提前就算好了。去掉 {n_fold} 步，还剩 {ops_fold} 个运算要运行。'),
              {'ml-0': {'fill': GREY}, 'mb-0': {'fill': RED, 'stroke': RED}, 'mv-0': {'fill': RED},
               'nc': {'stroke': YELLOW},
               'tc': {'text': bi('const ✓', '已折叠常量✓'), 'fill': YELLOW},
               'a-cn': {'stroke': YELLOW}})

    # Step 3: Algebraic rewrite + dead-code elimination -> 2 ops (4,128 elements)
    sc.change(bi(f'Merging some arithmetic and deleting an unused branch leaves {ops_simp} operations, moving {t_simp:,} numbers.',
                 f'合并一些算术，再删掉没用的分支，只剩 {ops_simp} 个运算，搬运 {t_simp:,} 个数。'),
              {'nc': {'o': 0}, 'tc': {'o': 0}, 'a-cn': {'o': 0},
               'nn': {'o': 0}, 'tn': {'o': 0}, 'nm': {'o': 0}, 'tm': {'o': 0},
               'a-xn': {'o': 0}, 'a-nm': {'o': 0}, 'a-mr': {'o': 0},
               'nd': {'o': 0.15}, 'td': {'o': 0.15}, 'a-nd': {'o': 0.15},
               'nf': {'o': 1, 'stroke': YELLOW},
               'tf': {'o': 1, 'fill': YELLOW},
               'a-xf': {'o': 1, 'stroke': YELLOW},
               'a-fr': {'o': 1, 'stroke': YELLOW},
               'ml-1': {'o': 1, 'fill': YELLOW},
               'mb-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'mv-1': {'o': 1, 'fill': YELLOW}})

    # Step 4: Fused into 1 kernel -> 2,080 elements (9.4x less traffic)
    sc.change(bi(f'Joining those {ops_simp} operations into one loop keeps middle results close by, so only {t_fused:,} numbers move: {ratio:.1f} times fewer than at first.',
                 f'把这 {ops_simp} 个运算并成一个循环，中间结果就留在手边，只需搬 {t_fused:,} 个数：比一开始少了 {ratio:.1f} 倍。'),
              {'nf': {'stroke': TEAL}, 'tf': {'fill': TEAL},
               'a-xf': {'stroke': TEAL}, 'a-fr': {'stroke': TEAL},
               'ml-1': {'fill': GREY}, 'mb-1': {'fill': BLUE, 'stroke': BLUE}, 'mv-1': {'fill': BLUE},
               'fcap': {'o': 1, 'stroke': YELLOW},
               'nr': {'stroke': YELLOW}, 'tr': {'fill': YELLOW},
               'ml-2': {'o': 1, 'fill': YELLOW},
               'mb-2': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'mv-2': {'o': 1, 'fill': YELLOW}})

    # Step 5: Takeaway
    sc.change(bi('A compiler that sees the whole graph can precompute fixed numbers and drop unused branches. This counts numbers moved, not speed.',
                 '编译器看到整张图，就能提前算好固定的数、去掉没用的分支，一趟做完。这里数的是搬运量，不是速度。'),
              {'fcap': {'stroke': TEAL}, 'nr': {'stroke': TEAL}, 'tr': {'fill': TEAL},
               'ml-2': {'fill': GREY}, 'mb-2': {'fill': TEAL, 'stroke': TEAL}, 'mv-2': {'fill': TEAL},
               'bar': {'o': 1}, 'bt': {'o': 1}})

    return sc


dims['graph-rewrite-and-fusion'] = scene_graph_rewrite_and_fusion().write(OUT, 'graph-rewrite-and-fusion')
print(json.dumps(dims))
