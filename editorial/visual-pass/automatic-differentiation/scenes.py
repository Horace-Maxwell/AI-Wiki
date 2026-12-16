import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('automatic-differentiation')
Dual = ns['Dual']
sin = ns['sin']
x_val = ns['x']   # 0.4
y_val = ns['y']   # 3.0

# Sweep 1: seed (1, 0) for df/dx
a1, b1 = Dual(x_val, 1.0), Dual(y_val, 0.0)
u1 = a1 * a1
v1 = u1 * b1
s1 = sin(a1)
o1 = v1 + s1

u1_v, u1_t = u1.value, u1.tangent
v1_v, v1_t = v1.value, v1.tangent
s1_v, s1_t = s1.value, s1.tangent
o1_v, o1_t = o1.value, o1.tangent

# Sweep 2: seed (0, 1) for df/dy
a2, b2 = Dual(x_val, 0.0), Dual(y_val, 1.0)
u2 = a2 * a2
v2 = u2 * b2
s2 = sin(a2)
o2 = v2 + s2

u2_t, v2_t, s2_t, o2_t = u2.tangent, v2.tangent, s2.tangent, o2.tangent

OUT = R / 'public' / 'anim' / 'automatic-differentiation'
dims = {}


def scene_forward_dual_sweep():
    sc = Scene(bi('Carrying a rate of change through a program',
                  '让变化率跟着程序一起算'), h=238)

    def node(nid, x, y, w, h, top_txt, bot_txt, stroke=BLUE):
        sc.rect(f'b-{nid}', x, y, w, h, fill='#172136', stroke=stroke, sw=1.5, rx=6, o=0)
        sc.text(f'v-{nid}', x + w / 2, y + 19, top_txt, size=13, color=WHITE, weight=700, o=0)
        sc.text(f't-{nid}', x + w / 2, y + 39, bot_txt, size=13, color=TEAL, weight=700, o=0)

    # Nodes of f(x, y) = x^2 * y + sin(x)
    node('x', 12, 116, 76, 48, f'x = {x_val:g}', bi('rate 1', '变化率 1'), stroke=BLUE)
    node('u', 106, 22, 82, 48, f'x² = {u1_v:.2f}', bi(f'rate {u1_t:g}', f'变化率 {u1_t:g}'), stroke=BLUE)
    node('y', 106, 98, 82, 48, f'y = {y_val:g}', bi('rate 0', '变化率 0'), stroke=BLUE)
    node('v', 206, 60, 84, 48, f'x²y = {v1_v:.2f}', bi(f'rate {v1_t:g}', f'变化率 {v1_t:g}'), stroke=BLUE)
    node('s', 206, 162, 84, 48, f'sin = {s1_v:.2f}', bi(f'rate {s1_t:.2f}', f'变化率 {s1_t:.2f}'), stroke=BLUE)
    node('f', 308, 110, 80, 52, f'f = {o1_v:.2f}', bi(f'rate {o1_t:.2f}', f'变化率 {o1_t:.2f}'), stroke=TEAL)

    # Directed wires between columns (never crossing any node)
    sc.arrow('w-xu', 88, 128, 104, 54, color=GREY, sw=1.7, o=0)
    sc.arrow('w-xs', 88, 154, 204, 188, color=GREY, sw=1.7, o=0)
    sc.arrow('w-uv', 188, 52, 204, 74, color=GREY, sw=1.7, o=0)
    sc.arrow('w-yv', 188, 116, 204, 94, color=GREY, sw=1.7, o=0)
    sc.arrow('w-vf', 290, 90, 306, 124, color=GREY, sw=1.7, o=0)
    sc.arrow('w-sf', 290, 180, 306, 148, color=GREY, sw=1.7, o=0)

    # Step 1: Seed inputs (x = 0.4 with rate 1, y = 3 with rate 0)
    sc.change(bi(
        f'Start at x = {x_val:g} and y = {y_val:g}. Give x change rate 1 and y rate 0 to see how fast the output moves with x.',
        f'在 x = {x_val:g}、y = {y_val:g} 处，给 x 附上变化率 1、给 y 附上 0，追踪只动 x 时的输出变化率。'
    ), {
        'b-x': {'o': 1, 'stroke': YELLOW}, 'v-x': {'o': 1}, 't-x': {'o': 1, 'fill': YELLOW},
        'b-y': {'o': 1, 'stroke': YELLOW}, 'v-y': {'o': 1}, 't-y': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Product branch x^2 -> x^2 * y
    sc.change(bi(
        f'Each multiply updates both numbers by the product rule: x² gets {u1_v:.2f} (rate {u1_t:g}), and x²y gets {v1_v:.2f} (rate {v1_t:g}).',
        f'每次乘法同时按乘积法则更新两项：x² 得 {u1_v:.2f}（变化率 {u1_t:g}），x²y 得 {v1_v:.2f}（变化率 {v1_t:g}）。'
    ), {
        'b-x': {'stroke': BLUE}, 't-x': {'fill': TEAL},
        'b-y': {'stroke': BLUE}, 't-y': {'fill': GREY},
        'w-xu': {'o': 1, 'stroke': YELLOW},
        'b-u': {'o': 1, 'stroke': YELLOW}, 'v-u': {'o': 1}, 't-u': {'o': 1, 'fill': YELLOW},
        'w-uv': {'o': 1, 'stroke': YELLOW}, 'w-yv': {'o': 1},
        'b-v': {'o': 1, 'stroke': YELLOW}, 'v-v': {'o': 1}, 't-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Sine branch + addition gives f and df/dx = 3.32
    sc.change(bi(
        f'The sine branch gives {s1_v:.2f} (rate {s1_t:.2f}). Adding both branches gives output {o1_v:.2f} and x-slope {o1_t:.2f} in one pass.',
        f'正弦支路算出 {s1_v:.2f}（变化率 {s1_t:.2f}），两路相加，一次运行就得出结果 {o1_v:.2f} 与对 x 的斜率 {o1_t:.2f}。'
    ), {
        'w-xu': {'stroke': GREY}, 'w-uv': {'stroke': GREY},
        'b-u': {'stroke': BLUE}, 't-u': {'fill': TEAL},
        'b-v': {'stroke': BLUE}, 't-v': {'fill': TEAL},
        'w-xs': {'o': 1, 'stroke': YELLOW},
        'b-s': {'o': 1, 'stroke': YELLOW}, 'v-s': {'o': 1}, 't-s': {'o': 1, 'fill': YELLOW},
        'w-vf': {'o': 1, 'stroke': YELLOW}, 'w-sf': {'o': 1, 'stroke': YELLOW},
        'b-f': {'o': 1, 'stroke': YELLOW}, 'v-f': {'o': 1}, 't-f': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Switch seed to (0, 1) -> values unchanged, carried rate becomes df/dy = 0.16
    sc.change(bi(
        f'Flip the input rates to 0 on x and 1 on y: the output value stays {o1_v:.2f}, while the carried rate becomes y-slope {o2_t:.2f}.',
        f'改把 x 的变化率设为 0、y 设为 1：输出值仍为 {o1_v:.2f}，随路传播的变化率则直接变成对 y 的斜率 {o2_t:.2f}。'
    ), {
        'w-xs': {'stroke': GREY}, 'b-s': {'stroke': BLUE},
        'w-sf': {'stroke': GREY},
        't-x': {'text': bi('rate 0', '变化率 0'), 'fill': GREY},
        'b-y': {'stroke': YELLOW},
        't-y': {'text': bi('rate 1', '变化率 1'), 'fill': YELLOW},
        't-u': {'text': bi(f'rate {u2_t:g}', f'变化率 {u2_t:g}'), 'fill': GREY},
        't-s': {'text': bi(f'rate {s2_t:g}', f'变化率 {s2_t:g}'), 'fill': GREY},
        'w-yv': {'stroke': YELLOW},
        'b-v': {'stroke': YELLOW},
        't-v': {'text': bi(f'rate {v2_t:.2f}', f'变化率 {v2_t:.2f}'), 'fill': YELLOW},
        'w-vf': {'stroke': YELLOW},
        'b-f': {'stroke': YELLOW},
        't-f': {'text': bi(f'rate {o2_t:.2f}', f'变化率 {o2_t:.2f}'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(
        'Automatic differentiation pairs each step with its local slope rule, computing derivatives alongside values without a small test step.',
        '自动微分让每一步基本运算自带局部求导规则，不靠微小步长试探就能随数值一起算出导数。'
    ), {
        'b-y': {'stroke': BLUE}, 't-y': {'fill': TEAL},
        'w-yv': {'stroke': GREY}, 'w-vf': {'stroke': GREY},
        'b-v': {'stroke': BLUE}, 't-v': {'fill': TEAL},
        'b-f': {'stroke': TEAL}, 't-f': {'fill': TEAL},
    })

    return sc


dims['forward-dual-sweep'] = scene_forward_dual_sweep().write(OUT, 'forward-dual-sweep')
print(json.dumps(dims))
