import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *
import numpy as np

R = Path(__file__).resolve().parents[3]
ns = article_ns('realnvp')
TEACHER = ns['TEACHER']
transform = ns['transform']

# Build single-layer parameter matrices for Layer 0 and Layer 1 of TEACHER
p_l0 = np.zeros((4, 5)); p_l0[0] = TEACHER[0]
p_l1 = np.zeros((4, 5)); p_l1[1] = TEACHER[1]

# Track one point x0 = (1.5, 0.5) through L0 -> L1 -> inv(L1) -> inv(L0)
x0 = np.array([[1.5, 0.5]])
x1 = transform(x0, p_l0, inverse=False)[0]   # x fixed, y moves vertically
x2 = transform(x1, p_l1, inverse=False)[0]   # y fixed, x moves horizontally
x3 = transform(x2, p_l1, inverse=True)[0]    # exact undo of L1 -> equals x1
x4 = transform(x3, p_l0, inverse=True)[0]    # exact undo of L0 -> equals x0

p0 = (float(x0[0, 0]), float(x0[0, 1]))
p1 = (float(x1[0, 0]), float(x1[0, 1]))
p2 = (float(x2[0, 0]), float(x2[0, 1]))

OUT = R / 'public' / 'anim' / 'realnvp'
dims = {}


def scene_alternating_coupling():
    sc = Scene(bi('Two numbers change in turns, then back',
                  '两个数轮流改，还能原路返回'), h=304)

    ax = Axes(sc, 'ax', x=48, y=30, w=186, h=170,
              xlim=(0.0, 2.6), ylim=(0.0, 2.4),
              xticks=[0, 1, 2], yticks=[0, 1, 2],
              xlabel=bi('x coordinate', 'x 坐标'), ylabel=bi('y', 'y'),
              shown=False, equal=True)

    # Trail segments: vertical step (L0) and horizontal step (L1)
    sc.line('seg-v', ax.X(p0[0]), ax.Y(p0[1]), ax.X(p1[0]), ax.Y(p1[1]),
            color=BLUE, sw=2.4, dash='4 3', o=0)
    sc.line('seg-h', ax.X(p1[0]), ax.Y(p1[1]), ax.X(p2[0]), ax.Y(p2[1]),
            color=PURPLE, sw=2.4, dash='4 3', o=0)

    # Start anchor ring so reader sees exact round-trip return
    sc.circle('home', ax.X(p0[0]), ax.Y(p0[1]), 8.0, fill='none', stroke=TEAL, sw=1.8, dash='3 2', o=0)
    # Moving point
    sc.circle('pt', ax.X(p0[0]), ax.Y(p0[1]), 5.5, fill=YELLOW, o=0)

    # Right info card
    sc.rect('card', 248, 34, 138, 166, fill='#172136', stroke=DIM, sw=1.2, rx=8, o=0)
    sc.text('c-step', 317, 56, bi('Start', '起点'), size=14, color=YELLOW, weight=700, o=0)
    sc.text('c-x', 317, 92, f'x = {p0[0]:.2f}', size=14, color=WHITE, weight=700, o=0)
    sc.text('c-y', 317, 120, f'y = {p0[1]:.2f}', size=14, color=WHITE, weight=700, o=0)
    sc.text('c-lock', 317, 156, bi('start values', '初始值'), size=13, color=GREY, o=0)
    sc.text('c-dir', 317, 182, bi('Forward', '正向'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 252, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 252 + 19 + 5,
            bi('Keep one number, change the other, then undo',
               '每层留一个数、改另一个，倒序撤销可还原'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Start point (1.50, 0.50)
    s1 = ax.show(1)
    s1.update({
        'home': {'o': 1}, 'pt': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'c-step': {'o': 1}, 'c-x': {'o': 1, 'fill': YELLOW},
        'c-y': {'o': 1, 'fill': YELLOW}, 'c-lock': {'o': 1}, 'c-dir': {'o': 1},
    })
    sc.change(bi(f'Made-up example: a point at ({p0[0]:.2f}, {p0[1]:.2f}). Each layer keeps one of its two numbers and uses it to change the other.',
                 f'虚构例子：一个点在 ({p0[0]:.2f}, {p0[1]:.2f})。每一层保留其中一个数，用它去改另一个。'), s1)

    # Step 2: Layer 1 (x frozen, y moves vertically)
    sc.change(bi(f'Layer 1 keeps x = {p1[0]:.2f}. From x it works out a stretch and a shift for y, which moves up to {p1[1]:.2f}.',
                 f'第 1 层保持 x = {p1[0]:.2f}，由 x 算出 y 的缩放和平移，y 上移到 {p1[1]:.2f}。'), {
        'seg-v': {'o': 1, 'stroke': YELLOW},
        'pt': {'cx': ax.X(p1[0]), 'cy': ax.Y(p1[1]), 'fill': YELLOW},
        'c-step': {'text': bi('Layer 1 (y moves)', '第 1 层（动 y）'), 'fill': YELLOW},
        'c-x': {'text': f'x = {p1[0]:.2f}', 'fill': BLUE},
        'c-y': {'text': f'y = {p1[1]:.2f}', 'fill': YELLOW},
        'c-lock': {'text': bi('x kept', 'x 保持不变'), 'fill': BLUE},
    })

    # Step 3: Layer 2 (y frozen, x moves horizontally)
    sc.change(bi(f'Layer 2 swaps roles: it keeps y = {p2[1]:.2f} and uses it to change x, which moves left to {p2[0]:.2f}.',
                 f'第 2 层交换角色：保持 y = {p2[1]:.2f}，用它改 x，x 左移到 {p2[0]:.2f}。'), {
        'seg-v': {'stroke': BLUE},
        'seg-h': {'o': 1, 'stroke': YELLOW},
        'pt': {'cx': ax.X(p2[0]), 'cy': ax.Y(p2[1]), 'fill': YELLOW},
        'c-step': {'text': bi('Layer 2 (x moves)', '第 2 层（动 x）'), 'fill': YELLOW},
        'c-x': {'text': f'x = {p2[0]:.2f}', 'fill': YELLOW},
        'c-y': {'text': f'y = {p2[1]:.2f}', 'fill': BLUE},
        'c-lock': {'text': bi('y kept', 'y 保持不变'), 'fill': BLUE},
    })

    # Step 4: Inverse Layer 2 (undo horizontal step)
    sc.change(bi(f'To go back, undo layer 2 first. It kept y, so its stretch and shift can be worked out again: x returns to {p1[0]:.2f}.',
                 f'返回时先撤销第 2 层。y 没变过，缩放和平移能重新算出，x 回到 {p1[0]:.2f}。'), {
        'seg-h': {'stroke': YELLOW},
        'pt': {'cx': ax.X(p1[0]), 'cy': ax.Y(p1[1]), 'fill': YELLOW},
        'c-step': {'text': bi('Undo Layer 2', '逆向第 2 层'), 'fill': YELLOW},
        'c-x': {'text': f'x = {p1[0]:.2f}', 'fill': YELLOW},
        'c-y': {'text': f'y = {p1[1]:.2f}', 'fill': BLUE},
        'c-dir': {'text': bi('Going back', '倒回去'), 'fill': TEAL},
    })

    # Step 5: Inverse Layer 1 -> back to exact start + Takeaway
    sc.change(bi(f'Layer 1 kept x, so it can be undone the same way. The point is back at ({p0[0]:.2f}, {p0[1]:.2f}).',
                 f'第 1 层保留了 x，同样能撤销。点回到 ({p0[0]:.2f}, {p0[1]:.2f})。'), {
        'seg-h': {'stroke': PURPLE},
        'seg-v': {'stroke': TEAL},
        'pt': {'cx': ax.X(p0[0]), 'cy': ax.Y(p0[1]), 'fill': TEAL},
        'c-step': {'text': bi('Exact return ✓', '精确还原 ✓'), 'fill': TEAL},
        'c-x': {'text': f'x = {p0[0]:.2f}', 'fill': TEAL},
        'c-y': {'text': f'y = {p0[1]:.2f}', 'fill': TEAL},
        'c-lock': {'text': bi('back at start', '回到起点'), 'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['alternating-coupling'] = scene_alternating_coupling().write(OUT, 'alternating-coupling')
print(json.dumps(dims))
