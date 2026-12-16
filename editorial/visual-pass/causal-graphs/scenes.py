import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('causal-graphs')
partial_corr = ns['partial_corr']

r_none = round(float(partial_corr('B', 'C', [])), 2)
r_a = round(float(partial_corr('B', 'C', ['A'])), 2) + 0.0
r_ad = round(float(partial_corr('B', 'C', ['A', 'D'])), 2)
r_ae = round(float(partial_corr('B', 'C', ['A', 'E'])), 2)

OUT = R / 'public' / 'anim' / 'causal-graphs'


def node_box(sc, nid, cx, cy, label, stroke=GREY, o=0):
    sc.rect(f'{nid}-ring', cx - 18, cy - 16, 36, 32, fill='none', stroke=YELLOW, sw=2.0, rx=8, o=0)
    sc.rect(f'{nid}-b', cx - 14, cy - 12, 28, 24, fill='#172136', stroke=stroke, sw=1.6, rx=6, o=o)
    sc.text(f'{nid}-t', cx, cy + 5, label, size=14, color=WHITE, weight=700, o=o)


def scene_blocking_and_opening_paths():
    sc = Scene(bi('Holding variables fixed blocks or opens paths',
                  '固定变量如何阻断或打开路径'), h=268)

    sc.text('fixed-lbl', 20, 26,
            bi('Held fixed: none', '已固定：无'),
            size=13, color=GREY, anchor='start', weight=700, o=0)

    # 6-node DAG: A(165,30), F(305,30), B(115,88), C(245,88), D(180,142), E(295,142)
    node_box(sc, 'na', 165, 30, 'A', stroke=PURPLE)
    node_box(sc, 'nf', 305, 30, 'F', stroke=GREY)
    node_box(sc, 'nb', 115, 88, 'B', stroke=BLUE)
    node_box(sc, 'nc', 245, 88, 'C', stroke=BLUE)
    node_box(sc, 'nd', 180, 142, 'D', stroke=GREY)
    node_box(sc, 'ne', 295, 142, 'E', stroke=GREY)

    sc.arrow('ea-b', 153, 44, 127, 74, color=BLUE, sw=2.2, o=0)
    sc.arrow('ea-c', 179, 44, 231, 74, color=BLUE, sw=2.2, o=0)
    sc.arrow('ef-c', 292, 44, 259, 74, color=DIM, sw=1.8, o=0)
    sc.arrow('eb-d', 129, 100, 165, 130, color=DIM, sw=2.0, o=0)
    sc.arrow('ec-d', 231, 100, 195, 130, color=DIM, sw=2.0, o=0)
    sc.arrow('ed-e', 197, 142, 277, 142, color=DIM, sw=2.0, o=0)

    # Correlation gauge at bottom
    ax = Axes(sc, 'ax', x=56, y=198, w=288, h=22,
              xlim=(-0.5, 0.5), ylim=(0, 1),
              xticks=[-0.4, -0.2, 0, 0.2, 0.4], yticks=[],
              xlabel=bi('Partial correlation between B and C', 'B 与 C 之间的偏相关'), shown=False)

    x0 = ax.X(0)
    sc.line('zline', x0, 195, x0, 222, color=GREY, sw=1.5, o=0)
    sc.rect('cbar', x0, 201, ax.X(r_none) - x0, 16, fill=BLUE, rx=3, o=0)
    sc.text('cval', 200, 184, f'+{r_none:.2f}', size=14, color=BLUE, weight=700, o=0)

    # Step 1: Nothing held fixed -> fork open (+0.32), collider closed
    s1 = ax.show(1)
    for n in ('na', 'nf', 'nb', 'nc', 'nd', 'ne'):
        s1[f'{n}-b'] = {'o': 1}
        s1[f'{n}-t'] = {'o': 1}
    s1.update({
        'fixed-lbl': {'o': 1},
        'ea-b': {'o': 1, 'stroke': YELLOW}, 'ea-c': {'o': 1, 'stroke': YELLOW},
        'ef-c': {'o': 1}, 'eb-d': {'o': 1}, 'ec-d': {'o': 1}, 'ed-e': {'o': 1},
        'na-b': {'o': 1, 'stroke': YELLOW},
        'zline': {'o': 1},
        'cbar': {'o': 1, 'fill': YELLOW}, 'cval': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up graph, with nothing held fixed, shared cause A links B and C (+{r_none:.2f}), while common effect D blocks the lower path.',
                 f'在这个虚构的图里，不固定任何变量时，共同原因 A 让 B 与 C 相关（+{r_none:.2f}），而共同结果 D 默认阻断下方路径。'), s1)

    # Step 2: Hold A fixed -> blocks fork -> 0.00
    sc.change(bi(f'Holding common cause A fixed blocks the upper fork; with both paths closed, the link drops to {abs(r_a):.2f}.',
                 f'固定共同原因 A 会阻断上方分叉；两条路径都关闭后，关联降为 {abs(r_a):.2f}。'), {
        'fixed-lbl': {'text': bi('Held fixed: A', '已固定：A'), 'fill': YELLOW},
        'na-ring': {'o': 1, 'stroke': YELLOW}, 'na-b': {'stroke': PURPLE},
        'ea-b': {'stroke': DIM, 'dash': '3 3'}, 'ea-c': {'stroke': DIM, 'dash': '3 3'},
        'cbar': {'x': x0 - 1.5, 'width': 3, 'fill': YELLOW},
        'cval': {'text': f'{abs(r_a):.2f}', 'fill': YELLOW},
    })

    # Step 3: Also hold collider D fixed -> opens collider path -> -0.39
    sc.change(bi(f'Also holding common effect D fixed opens the lower collider path, creating a new {r_ad:.2f} negative link.',
                 f'再固定共同结果 D 反而打开下方的碰撞路径，制造出 {r_ad:.2f} 的负关联。'), {
        'fixed-lbl': {'text': bi('Held fixed: A, D', '已固定：A, D'), 'fill': YELLOW},
        'na-ring': {'stroke': TEAL},
        'nd-ring': {'o': 1, 'stroke': YELLOW}, 'nd-b': {'stroke': YELLOW},
        'eb-d': {'stroke': YELLOW, 'sw': 2.4}, 'ec-d': {'stroke': YELLOW, 'sw': 2.4},
        'cbar': {'x': ax.X(r_ad), 'width': x0 - ax.X(r_ad), 'fill': YELLOW},
        'cval': {'text': f'{r_ad:.2f}', 'fill': YELLOW},
    })

    # Step 4: Hold E instead of D -> descendant of collider still opens it (-0.25)
    sc.change(bi(f'Holding E fixed instead—a downstream result of D—still partly opens the collider at D ({r_ae:.2f}).',
                 f'改固定 D 下游的结果 E，同样会部分打开 D 处的碰撞路径（{r_ae:.2f}）。'), {
        'fixed-lbl': {'text': bi('Held fixed: A, E', '已固定：A, E'), 'fill': YELLOW},
        'nd-ring': {'o': 0}, 'nd-b': {'stroke': RED},
        'ne-ring': {'o': 1, 'stroke': YELLOW}, 'ne-b': {'stroke': YELLOW},
        'ed-e': {'stroke': YELLOW, 'sw': 2.4},
        'eb-d': {'stroke': RED}, 'ec-d': {'stroke': RED},
        'cbar': {'x': ax.X(r_ae), 'width': x0 - ax.X(r_ae), 'fill': YELLOW},
        'cval': {'text': f'{r_ae:.2f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Fixing a shared cause blocks a path, but fixing a shared outcome—or its result—opens one.',
                 '固定共同原因会阻断路径；固定共同结果（或其后代）反而会打开路径。'), {
        'fixed-lbl': {'fill': WHITE},
        'ne-ring': {'stroke': RED}, 'ne-b': {'stroke': RED},
        'ed-e': {'stroke': RED},
        'cbar': {'fill': RED}, 'cval': {'fill': RED},
    })

    return sc


dims = {'blocking-and-opening-paths': scene_blocking_and_opening_paths().write(OUT, 'blocking-and-opening-paths')}
print(json.dumps(dims))
