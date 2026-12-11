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

    sc = Scene(bi('Adding vectors adds each coordinate', '向量相加就是逐坐标相加'), h=245)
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
    s1.update({'vx': {'o': 1}, 'lx': {'o': 1},
               'foot': {'o': 1, 'text': bi(f'Order x = ({x[0]}, {x[1]}): {x[0]} apples, {x[1]} loaves',
                                           f'订单 x = ({x[0]}, {x[1]})：{x[0]} 个苹果，{x[1]} 条面包')}})
    sc.change(bi(f'Start with order x = ({x[0]}, {x[1]}): {x[0]} apples along x₁ and {x[1]} loaves along x₂.',
                 f'先画出订单 x = ({x[0]}, {x[1]})：沿 x₁ 轴 {x[0]} 个苹果，沿 x₂ 轴 {x[1]} 条面包。'), s1)

    sc.change(bi(f'A second order y = ({y[0]}, {y[1]}) arrives on the same apples-first, bread-second axes.',
                 f'第二张订单 y = ({y[0]}, {y[1]}) 也在同一个“苹果在前、面包在后”的坐标系里。'),
              {'vx': {'color': BLUE}, 'lx': {'color': BLUE},
               'vy': {'o': 1}, 'ly': {'o': 1},
               'foot': {'text': bi(f'Order y = ({y[0]}, {y[1]}): {y[0]} apple, {y[1]} loaves',
                                   f'订单 y = ({y[0]}, {y[1]})：{y[0]} 个苹果，{y[1]} 条面包')}})

    sc.change(bi('Slide y to start at the tip of x: its coordinates add directly onto x.',
                 '把 y 平移到 x 的终点：它的两个坐标直接累加到 x 上。'),
              {'vy': {'x1': ax.X(x[0]), 'y1': ax.Y(x[1]), 'x2': ax.X(s[0]), 'y2': ax.Y(s[1]), 'color': YELLOW},
               'ly': {'x': ax.X(s[0]) + 10, 'y': ax.Y(4.2), 'anchor': 'start', 'color': YELLOW}})

    sc.change(bi(f'The combined arrow reaches x + y = ({s[0]}, {s[1]}): {x[0]}+{y[0]} = {s[0]} apples, {x[1]}+{y[1]} = {s[1]} loaves.',
                 f'合成箭头落在 x + y = ({s[0]}, {s[1]})：{x[0]}+{y[0]} = {s[0]} 个苹果，{x[1]}+{y[1]} = {s[1]} 条面包。'),
              {'vs': {'o': 1}, 'ls': {'o': 1}, 'gx': {'o': 1}, 'gy': {'o': 1},
               'vy': {'color': BLUE, 'o': 0.6}, 'ly': {'color': BLUE, 'o': 0.6}})

    sc.change(bi('Vector addition adds matching slots only: apples with apples, bread with bread.',
                 '向量加法只把同位坐标相加：苹果配苹果，面包配面包。'),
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
    s1.update({'vx': {'o': 1}, 'lx': {'o': 1},
               'foot': {'o': 1, 'text': bi(f'Start: x = ({x[0]}, {x[1]})', f'起点：x = ({x[0]}, {x[1]})')}})
    sc.change(bi(f'Start with x = ({x[0]}, {x[1]}). We will form the linear combination 2x − y.',
                 f'从 x = ({x[0]}, {x[1]}) 出发，下面构造线性组合 2x − y。'), s1)

    sc.change(bi(f'Multiply by scalar 2: both coordinates double, stretching x to 2x = ({x2[0]}, {x2[1]}).',
                 f'乘以标量 2：两个坐标同时翻倍，x 拉长到 2x = ({x2[0]}, {x2[1]})。'),
              {'vx': {'x2': ax.X(x2[0]), 'y2': ax.Y(x2[1]), 'color': YELLOW},
               'lx': {'x': ax.X(x2[0]) - 6, 'y': ax.Y(x2[1]) - 10, 'anchor': 'end', 'color': YELLOW,
                      'text': f'2x = ({x2[0]}, {x2[1]})'},
               'foot': {'text': bi(f'2x = ({x2[0]}, {x2[1]})', f'2x = ({x2[0]}, {x2[1]})')}})

    sc.change(bi(f'Now add −y = (−{y[0]}, −{y[1]}) from the tip of 2x, stepping left by {y[0]} and down by {y[1]}.',
                 f'从 2x 的终点加上 −y = (−{y[0]}, −{y[1]})：向左退 {y[0]}、向下退 {y[1]}。'),
              {'vx': {'color': BLUE, 'o': 0.55}, 'lx': {'color': BLUE, 'o': 0.55},
               'vny': {'o': 1, 'x2': ax.X(res[0]), 'y2': ax.Y(res[1]), 'color': YELLOW},
               'lny': {'o': 1, 'x': ax.X(x2[0]) + 6, 'y': ax.Y(2.5), 'color': YELLOW}})

    sc.change(bi(f'The result lands at ({res[0]}, {res[1]}): {res[0]} apples and {res[1]} loaves of bread.',
                 f'结果落在 ({res[0]}, {res[1]})：{res[0]} 个苹果、{res[1]} 条面包。'),
              {'vr': {'o': 1, 'color': YELLOW}, 'lr': {'o': 1, 'color': YELLOW},
               'vny': {'color': RED, 'o': 0.55}, 'lny': {'color': RED, 'o': 0.55}})

    sc.change(bi('Negative scalars are valid in linear combinations; application rules decide if subtracting an order is allowed.',
                 '负系数在数学的线性组合里合法；实际业务中能否减单，由应用规则决定。'),
              {'vr': {'color': TEAL}, 'lr': {'color': TEAL},
               'foot': {'color': YELLOW, 'text': bi(f'2({x[0]}, {x[1]}) − ({y[0]}, {y[1]}) = ({res[0]}, {res[1]})',
                                                    f'2({x[0]}, {x[1]}) − ({y[0]}, {y[1]}) = ({res[0]}, {res[1]})')}})
    return sc


if __name__ == '__main__':
    dims = {}
    for name, fn in (('vector-addition', vector_addition), ('linear-combination', linear_combination)):
        dims[name] = fn().write(OUT, name)
    print(json.dumps(dims))
