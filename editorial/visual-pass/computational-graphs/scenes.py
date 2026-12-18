import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('computational-graphs')
vals = ns['values']
parents = ns['parents']
g = ns['g']

vx, vy, vu, vv, vL = vals['x'], vals['y'], vals['u'], vals['v'], vals['loss']
gL = 1
gv_each = parents['loss'][0][1] * gL        # 8
gv = g['v']                                  # 16
gu = g['u']                                  # 16
gx_direct = gu * parents['v'][1][1]          # 16
gx_via_u = gu * parents['u'][0][1]           # 48
gx = g['x']                                  # 64
gy = g['y']                                  # 32

OUT = R / 'public' / 'anim' / 'computational-graphs'
dims = {}


def scene_reverse_gradient_accumulation():
    sc = Scene(bi('How shared variables add reverse gradients',
                  '共享变量如何累加反向梯度'), h=304)

    # 5 node boxes: x (top-left), y (bot-left), u (bot-mid), v (mid-right), L (right)
    # Centers: x=(56, 70), y=(56, 182), u=(166, 182), v=(252, 96), L=(352, 96)
    nodes = [
        ('x', 56, 70, f'x = {vx}', BLUE),
        ('y', 56, 182, f'y = {vy}', BLUE),
        ('u', 166, 182, f'u = {vu}', PURPLE),
        ('v', 252, 96, f'v = {vv}', PURPLE),
        ('L', 352, 96, f'L = {vL}', TEAL),
    ]

    # Dim forward dependency lines first (drawn underneath boxes/labels)
    # Reverse arrows (drawn cleanly between box edges, avoiding all text boxes!)
    # L (left edge 316) -> v (right edge 288): two curved reverse paths (top and bottom)
    sc.path('rv-1', 'M 316 84 Q 302 56 288 84', stroke=GREY, width=2.0, o=0)
    sc.path('rv-2', 'M 316 108 Q 302 136 288 108', stroke=GREY, width=2.0, o=0)
    sc.text('lv-1', 302, 52, f'+{gv_each}', size=13, fill=YELLOW, weight=700, o=0)
    sc.text('lv-2', 302, 148, f'+{gv_each}', size=13, fill=YELLOW, weight=700, o=0)

    # v (left edge 216) -> x (right edge 92): direct upper reverse arrow
    sc.arrow('rx-dir', 216, 84, 94, 68, stroke=GREY, width=2.0, o=0)
    sc.text('lx-dir', 156, 62, f'+{gx_direct}', size=13, fill=YELLOW, weight=700, o=0)

    # v (bottom-left 228, 120) -> u (top-right 190, 158)
    sc.arrow('ru', 232, 120, 192, 158, stroke=GREY, width=2.0, o=0)

    # u (top-left 140, 158) -> x (bottom-right 82, 94): second reverse path into x!
    sc.arrow('rx-mul', 142, 158, 84, 94, stroke=GREY, width=2.0, o=0)
    sc.text('lx-mul', 128, 122, f'+{gx_via_u}', size=13, fill=YELLOW, weight=700, o=0)

    # u (left edge 130) -> y (right edge 92)
    sc.arrow('ry', 130, 182, 94, 182, stroke=GREY, width=2.0, o=0)

    for nid, cx, cy, ftxt, col in nodes:
        sc.rect(f'bx-{nid}', cx - 36, cy - 24, 72, 48, fill='#172136', stroke=col, sw=1.5, rx=6, o=0)
        sc.text(f'tf-{nid}', cx, cy - 4, ftxt, size=13, fill=WHITE, weight=700, o=0)
        sc.text(f'tg-{nid}', cx, cy + 16, bi('grad 0', '导数 0'), size=13, fill=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 18 + 5,
            bi('Every use adds a reverse path: x gets 16 + 48 = 64',
               '每次使用都贡献一条反向路径：x 收到 16 + 48 = 64'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Forward values ready; start reverse pass at L (grad = 1)
    s1 = {}
    for nid, _, _, _, _ in nodes:
        s1[f'bx-{nid}'] = {'o': 1}
        s1[f'tf-{nid}'] = {'o': 1}
        s1[f'tg-{nid}'] = {'o': 1}
    s1['bx-L'] = {'o': 1, 'stroke': YELLOW}
    s1['tg-L'] = {'o': 1, 'text': bi(f'grad {gL}', f'导数 {gL}'), 'fill': YELLOW}
    sc.change(bi(f'Start from the article example at x = {vx}, y = {vy} (giving L = {vL}), and seed the reverse pass at L with derivative {gL}.',
                 f'从正文算例 x = {vx}、y = {vy}（得 L = {vL}）出发，在终点 L 放入初始反向导数 {gL}。'), s1)

    # Step 2: L = v * v sends TWO +8 contributions back to v -> grad 16
    sc.change(bi(f'Because L = v × v uses v twice, both inputs send +{gv_each} back to v, adding up to derivative {gv}.',
                 f'因为 L = v × v 使用了两次 v，两个输入位置各向 v 传回 +{gv_each}，累加得到导数 {gv}。'), {
        'bx-L': {'stroke': TEAL}, 'tg-L': {'fill': TEAL},
        'rv-1': {'o': 1, 'stroke': YELLOW}, 'rv-2': {'o': 1, 'stroke': YELLOW},
        'lv-1': {'o': 1}, 'lv-2': {'o': 1},
        'bx-v': {'stroke': YELLOW},
        'tg-v': {'text': bi(f'grad {gv}', f'导数 {gv}'), 'fill': YELLOW},
    })

    # Step 3: v = u + x passes 16 to u and the FIRST +16 directly to x
    sc.change(bi(f'Through addition v = u + x, u receives {gu} and x receives its first +{gx_direct} along the direct edge.',
                 f'经过加法 v = u + x，u 收到 {gu}，x 也沿上方直接边先收到第一笔 +{gx_direct}。'), {
        'rv-1': {'stroke': TEAL}, 'rv-2': {'stroke': TEAL},
        'lv-1': {'o': 0}, 'lv-2': {'o': 0},
        'bx-v': {'stroke': PURPLE}, 'tg-v': {'fill': TEAL},
        'ru': {'o': 1, 'stroke': YELLOW}, 'rx-dir': {'o': 1, 'stroke': YELLOW}, 'lx-dir': {'o': 1},
        'bx-u': {'stroke': YELLOW}, 'tg-u': {'text': bi(f'grad {gu}', f'导数 {gu}'), 'fill': YELLOW},
        'bx-x': {'stroke': YELLOW}, 'tg-x': {'text': bi(f'grad {gx_direct}', f'导数 {gx_direct}'), 'fill': YELLOW},
    })

    # Step 4: u = x * y sends 16*3 = +48 to x (16 -> 64) and 16*2 = 32 to y
    sc.change(bi(f'Product u = xy sends +{gx_via_u} to x and {gy} to y, raising x from {gx_direct} to {gx}.',
                 f'乘法 u = xy 再向 x 传回 +{gx_via_u}、向 y 传回 {gy}，把 x 的导数从 {gx_direct} 累加到 {gx}。'), {
        'ru': {'stroke': TEAL}, 'rx-dir': {'stroke': TEAL}, 'lx-dir': {'o': 0},
        'bx-u': {'stroke': PURPLE}, 'tg-u': {'fill': TEAL},
        'rx-mul': {'o': 1, 'stroke': YELLOW}, 'lx-mul': {'o': 1},
        'ry': {'o': 1, 'stroke': YELLOW},
        'bx-x': {'stroke': YELLOW}, 'tg-x': {'text': bi(f'grad {gx}', f'导数 {gx}'), 'fill': YELLOW},
        'bx-y': {'stroke': YELLOW}, 'tg-y': {'text': bi(f'grad {gy}', f'导数 {gy}'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small graph, every downstream use adds to a variable’s derivative—wait for all paths before moving on.',
                 '在这个小计算图里，变量的每次下游使用都会累加导数；反向传播必须等所有路径到齐。'), {
        'rx-mul': {'stroke': TEAL}, 'lx-mul': {'o': 0}, 'ry': {'stroke': TEAL},
        'bx-x': {'stroke': BLUE}, 'tg-x': {'fill': TEAL},
        'bx-y': {'stroke': BLUE}, 'tg-y': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['reverse-gradient-accumulation'] = scene_reverse_gradient_accumulation().write(OUT, 'reverse-gradient-accumulation')
print(json.dumps(dims))
