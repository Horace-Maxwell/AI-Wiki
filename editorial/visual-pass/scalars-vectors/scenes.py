"""Stepped animations for the scalars-vectors article (follows ANIMATION-STANDARD.md)."""
import contextlib, io, json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *  # noqa: E402

mdx = (R / 'src/content/articles/en/scalars-vectors.mdx').read_text(encoding='utf-8')
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(re.search(r'```python\n(.*?)```', mdx, re.S).group(1), ns)
OUT = R / 'public' / 'anim' / 'scalars-vectors'


# ---------------------------------------------------------------------------------------------
# Scene 1: Adding x = (3, 2) and y = (1, 4) tip-to-tail to get (4, 6)
# ---------------------------------------------------------------------------------------------
def vector_addition():
    combine, x, y = ns['combine'], ns['x'], ns['y']
    s = combine(1, x, 1, y)   # [4, 6]

    sc = Scene(bi('Adding vectors adds matching slots', '向量相加就是把同位置数字相加'), h=245)
    ax = Axes(sc, 'ax', x=112, y=24, w=156, h=156, xlim=(0, 7), ylim=(0, 7),
              xlabel=bi('Apples (x₁)', '苹果（x₁）'),
              ylabel=bi('Bread (x₂)', '面包（x₂）'),
              xticks=[0, 2, 4, 6], yticks=[0, 2, 4, 6], equal=True)

    sc.arrow('vx', ax.X(0), ax.Y(0), ax.X(x[0]), ax.Y(x[1]), stroke=YELLOW, width=2.8, o=0)
    sc.text('lx', ax.X(4.22), ax.Y(1.45), f'x = ({x[0]}, {x[1]})',
            size=13, fill=YELLOW, anchor='start', weight=650, o=0)

    sc.arrow('vy', ax.X(0), ax.Y(0), ax.X(y[0]), ax.Y(y[1]), stroke=YELLOW, width=2.8, o=0)
    sc.text('ly', ax.X(y[0]) + 8, ax.Y(y[1]) - 8, f'y = ({y[0]}, {y[1]})',
            size=13, fill=YELLOW, anchor='start', weight=650, o=0)

    sc.line('gx', ax.X(s[0]), ax.Y(0), ax.X(s[0]), ax.Y(s[1]), stroke=DIM, width=1.5, dash='4 3', o=0)
    sc.line('gy', ax.X(0), ax.Y(s[1]), ax.X(s[0]), ax.Y(s[1]), stroke=DIM, width=1.5, dash='4 3', o=0)
    sc.arrow('vs', ax.X(0), ax.Y(0), ax.X(s[0]), ax.Y(s[1]), stroke=YELLOW, width=3, o=0)
    sc.text('ls', ax.X(s[0]) + 10, ax.Y(s[1]) + 4, f'x + y = ({s[0]}, {s[1]})',
            size=13, fill=YELLOW, anchor='start', weight=650, o=0)

    sc.text('foot', W / 2, 232, '', size=13, fill=WHITE, o=0)

    s1 = ax.show(1)
    s1.update({'vx': {'o': 1, 'color': YELLOW}, 'lx': {'o': 1, 'color': YELLOW},
               'foot': {'o': 1, 'text': bi(f'Order x = ({x[0]}, {x[1]}): {x[0]} apples, {x[1]} loaves',
                                           f'订单 x = ({x[0]}, {x[1]})：{x[0]} 个苹果，{x[1]} 条面包')}})
    sc.change(bi(f'In a made-up shop order x = ({x[0]}, {x[1]}), the first slot counts {x[0]} apples and the second counts {x[1]} loaves.',
                 f'在虚构的购物单 x = ({x[0]}, {x[1]}) 里，第一格记 {x[0]} 个苹果，第二格记 {x[1]} 条面包。'), s1)

    sc.change(bi(f'A second order y = ({y[0]}, {y[1]}) uses the exact same slot order: {y[0]} apple first, {y[1]} loaves second.',
                 f'第二张购物单 y = ({y[0]}, {y[1]}) 按同样顺序记录：{y[0]} 个苹果在前，{y[1]} 条面包在后。'),
              {'vx': {'color': BLUE}, 'lx': {'color': BLUE},
               'vy': {'o': 1, 'color': YELLOW}, 'ly': {'o': 1, 'color': YELLOW},
               'foot': {'text': bi(f'Order y = ({y[0]}, {y[1]}): {y[0]} apple, {y[1]} loaves',
                                   f'订单 y = ({y[0]}, {y[1]})：{y[0]} 个苹果，{y[1]} 条面包')}})

    sc.change(bi('Slide arrow y so it starts at the tip of x: its apple and bread counts add onto x.',
                 '把箭头 y 平移到 x 的尖端：它的苹果数和面包数直接叠在 x 后面。'),
              {'vy': {'x1': ax.X(x[0]), 'y1': ax.Y(x[1]), 'x2': ax.X(s[0]), 'y2': ax.Y(s[1]), 'color': YELLOW},
               'ly': {'x': ax.X(s[0]) + 10, 'y': ax.Y(4.2), 'anchor': 'start', 'color': YELLOW}})

    sc.change(bi(f'The combined arrow lands at x + y = ({s[0]}, {s[1]}): {s[0]} apples in total and {s[1]} loaves in total.',
                 f'合并后的总箭头落在 x + y = ({s[0]}, {s[1]})：一共 {s[0]} 个苹果、{s[1]} 条面包。'),
              {'vs': {'o': 1, 'color': YELLOW}, 'ls': {'o': 1, 'color': YELLOW}, 'gx': {'o': 1}, 'gy': {'o': 1},
               'vy': {'color': BLUE, 'o': 0.6}, 'ly': {'color': BLUE, 'o': 0.6}})

    sc.change(bi('Adding two vectors always pairs matching slots—apples with apples, bread with bread—never mixing columns.',
                 '两个向量相加只把对应格子配对相加：苹果加苹果，面包加面包，绝不错位混加。'),
              {'vs': {'color': TEAL}, 'ls': {'color': TEAL},
               'foot': {'color': YELLOW, 'text': bi(f'({x[0]}, {x[1]}) + ({y[0]}, {y[1]}) = ({s[0]}, {s[1]})',
                                                    f'({x[0]}, {x[1]}) + ({y[0]}, {y[1]}) = ({s[0]}, {s[1]})')}})
    return sc


# ---------------------------------------------------------------------------------------------
# Scene 2: Linear combination 2x - y = (5, 0) from combine(2, x, -1, y)
# ---------------------------------------------------------------------------------------------
def linear_combination():
    combine, x, y = ns['combine'], ns['x'], ns['y']
    x2 = combine(2, x, 0, y)      # [6, 4]
    res = combine(2, x, -1, y)    # [5, 0]

    sc = Scene(bi(f'Scaling and subtracting: 2x − y = ({res[0]}, {res[1]})',
                  f'缩放再相减：2x − y = ({res[0]}, {res[1]})'), h=245)
    ax = Axes(sc, 'ax', x=84, y=28, w=208, h=156, xlim=(0, 8), ylim=(0, 6),
              xlabel=bi('Apples (x₁)', '苹果（x₁）'),
              ylabel=bi('Bread (x₂)', '面包（x₂）'),
              xticks=[0, 2, 4, 6, 8], yticks=[0, 2, 4, 6], equal=True)

    sc.arrow('vx', ax.X(0), ax.Y(0), ax.X(x[0]), ax.Y(x[1]), stroke=YELLOW, width=2.8, o=0)
    sc.text('lx', ax.X(x[0]) + 8, ax.Y(x[1]) + 4, f'x = ({x[0]}, {x[1]})',
            size=13, fill=YELLOW, anchor='start', weight=650, o=0)

    sc.arrow('vny', ax.X(x2[0]), ax.Y(x2[1]), ax.X(x2[0]), ax.Y(x2[1]), stroke=YELLOW, width=2.6, o=0)
    sc.text('lny', ax.X(x2[0]) + 6, ax.Y(2.5), f'−y = (−{y[0]}, −{y[1]})',
            size=13, fill=YELLOW, anchor='start', weight=650, o=0)

    sc.arrow('vr', ax.X(0), ax.Y(0), ax.X(res[0]), ax.Y(res[1]), stroke=YELLOW, width=3.2, o=0)
    sc.text('lr', ax.X(res[0]) + 8, ax.Y(res[1]) - 14, f'2x − y = ({res[0]}, {res[1]})',
            size=13, fill=YELLOW, anchor='start', weight=650, o=0)

    sc.text('foot', W / 2, 232, '', size=13, fill=WHITE, o=0)

    s1 = ax.show(1)
    s1.update({'vx': {'o': 1, 'color': YELLOW}, 'lx': {'o': 1, 'color': YELLOW},
               'foot': {'o': 1, 'text': bi(f'Start: x = ({x[0]}, {x[1]})', f'起点：x = ({x[0]}, {x[1]})')}})
    sc.change(bi(f'Start from our made-up order x = ({x[0]}, {x[1]}); scaling vectors by single numbers and adding them builds a linear combination.',
                 f'从虚构购物单 x = ({x[0]}, {x[1]}) 出发：把向量按单个数字缩放再相加，就叫线性组合。'), s1)

    sc.change(bi(f'Multiply by the single number (scalar) 2: both slots double, stretching x to 2x = ({x2[0]}, {x2[1]}).',
                 f'乘上单个数字（标量）2：两个格子同时翻倍，箭头拉长到 2x = ({x2[0]}, {x2[1]})。'),
              {'vx': {'x2': ax.X(x2[0]), 'y2': ax.Y(x2[1]), 'color': YELLOW},
               'lx': {'x': ax.X(x2[0]) - 6, 'y': ax.Y(x2[1]) - 10, 'anchor': 'end', 'color': YELLOW,
                      'text': f'2x = ({x2[0]}, {x2[1]})'},
               'foot': {'text': bi(f'2x = ({x2[0]}, {x2[1]})', f'2x = ({x2[0]}, {x2[1]})')}})

    sc.change(bi(f'Next add −y = (−{y[0]}, −{y[1]}) from that tip, stepping left by {y[0]} apple and down by {y[1]} loaves.',
                 f'再从该尖端加上 −y = (−{y[0]}, −{y[1]})：向左退 {y[0]} 个苹果，向下退 {y[1]} 条面包。'),
              {'vx': {'color': BLUE, 'o': 0.55}, 'lx': {'color': BLUE, 'o': 0.55},
               'vny': {'o': 1, 'x2': ax.X(res[0]), 'y2': ax.Y(res[1]), 'color': YELLOW},
               'lny': {'o': 1, 'x': ax.X(x2[0]) + 6, 'y': ax.Y(2.5), 'color': YELLOW}})

    sc.change(bi(f'The final arrow lands at ({res[0]}, {res[1]}): {res[0]} apples left and {res[1]} loaves of bread.',
                 f'最终箭头落在 ({res[0]}, {res[1]})：剩下 {res[0]} 个苹果、{res[1]} 条面包。'),
              {'vr': {'o': 1, 'color': YELLOW}, 'lr': {'o': 1, 'color': YELLOW},
               'vny': {'color': RED, 'o': 0.55}, 'lny': {'color': RED, 'o': 0.55}})

    sc.change(bi('Negative multipliers work cleanly in math, while real-world rules decide whether subtracting an order makes sense.',
                 '负倍数在数学里完全合法；至于实际场景能否减掉一张订单，则由业务规则决定。'),
              {'vr': {'color': TEAL}, 'lr': {'color': TEAL},
               'foot': {'color': YELLOW, 'text': bi(f'2({x[0]}, {x[1]}) − ({y[0]}, {y[1]}) = ({res[0]}, {res[1]})',
                                                    f'2({x[0]}, {x[1]}) − ({y[0]}, {y[1]}) = ({res[0]}, {res[1]})')}})
    return sc


if __name__ == '__main__':
    dims = {}
    for name, fn in (('vector-addition', vector_addition), ('linear-combination', linear_combination)):
        dims[name] = fn().write(OUT, name)
    print(json.dumps(dims))
