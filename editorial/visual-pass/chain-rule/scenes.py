import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('chain-rule')
scalar_fn = ns['scalar_value_and_derivative']
branched_fn = ns['branched']

x0 = 2
u0 = 2 * x0 - 1                     # 3
L0, dLdx = scalar_fn(x0)            # 27, 54
dudx = 2
dLdu = 3 * u0 * u0                  # 27

bx, by = 2, 3
bu, bv = bx + by, bx * by           # 5, 6
bval, bgrad = branched_fn(bx, by)   # 31, [13, 12]
path_u_x = 2 * bu * 1               # 10
path_v_x = 1 * by                   # 3

OUT = R / 'public' / 'anim' / 'chain-rule'
dims = {}


def scene_two_stage_multiply():
    sc = Scene(bi('Multiply local slopes along a chain', '沿两道工序把局部导数相乘'), h=305)

    # Forward nodes: x=2 -> u=3 -> L=27
    sc.rect('nx', 24, 86, 80, 48, fill='#172136', stroke=BLUE, sw=1.5, rx=8, o=0)
    sc.text('tx', 64, 86 + 24 + 5, f'x = {x0}', size=14, color=WHITE, weight=700, o=0)

    sc.arrow('a1', 108, 110, 154, 110, color=GREY, sw=2.2, o=0)
    sc.text('la1', 131, 96, '2x−1', size=13, color=GREY, weight=700, o=0)

    sc.rect('nu', 158, 86, 84, 48, fill='#172136', stroke=TEAL, sw=1.5, rx=8, o=0)
    sc.text('tu', 200, 86 + 24 + 5, f'u = {u0}', size=14, color=WHITE, weight=700, o=0)

    sc.arrow('a2', 246, 110, 292, 110, color=GREY, sw=2.2, o=0)
    sc.text('la2', 269, 96, 'u³', size=13, color=GREY, weight=700, o=0)

    sc.rect('nL', 296, 86, 80, 48, fill='#172136', stroke=TEAL, sw=1.5, rx=8, o=0)
    sc.text('tL', 336, 86 + 24 + 5, f'L = {L0}', size=14, color=WHITE, weight=700, o=0)

    # Local derivative cards underneath each arrow
    sc.rect('d1', 36, 166, 140, 44, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('td1', 106, 166 + 22 + 5, f'du/dx = {dudx}', size=14, color=YELLOW, weight=700, o=0)

    sc.text('mul', 200, 193, '×', size=18, color=WHITE, weight=700, o=0)

    sc.rect('d2', 224, 166, 152, 44, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('td2', 300, 166 + 22 + 5, f'dL/du = 3u² = {dLdu}', size=13, color=YELLOW, weight=700, o=0)

    # Bottom result bar
    sc.rect('bar', 20, 240, 360, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 240 + 20 + 5,
            f'dL/dx = (dL/du)·(du/dx) = {dLdu} × {dudx} = {dLdx}',
            size=14, color=YELLOW, weight=700, o=0)

    # Step 1: Forward pass x=2 -> u=3 -> L=27
    sc.change(bi(f'Forward pass at x = {x0}: first u = 2x − 1 = {u0}, then L = u³ = {L0}.',
                 f'前向计算 x = {x0}：先得 u = 2x − 1 = {u0}，再得 L = u³ = {L0}。'), {
        'nx': {'o': 1, 'stroke': YELLOW}, 'tx': {'o': 1},
        'a1': {'o': 1}, 'la1': {'o': 1},
        'nu': {'o': 1, 'stroke': YELLOW}, 'tu': {'o': 1},
        'a2': {'o': 1}, 'la2': {'o': 1},
        'nL': {'o': 1, 'stroke': YELLOW}, 'tL': {'o': 1},
    })

    # Step 2: Inner local slope du/dx = 2
    sc.change(bi(f'Stage 1 sensitivity is du/dx = {dudx}: nudging x changes u twice as fast.',
                 f'第一道工序的局部斜率 du/dx = {dudx}：x 动一点，u 的变化是它的两倍。'), {
        'nx': {'stroke': BLUE}, 'nu': {'stroke': TEAL}, 'nL': {'stroke': TEAL},
        'a1': {'stroke': YELLOW}, 'la1': {'fill': YELLOW},
        'd1': {'o': 1}, 'td1': {'o': 1},
    })

    # Step 3: Outer local slope dL/du = 3u^2 = 27 evaluated at u = 3
    sc.change(bi(f'Stage 2 sensitivity is evaluated at the inner output u = {u0}: dL/du = 3u² = {dLdu}.',
                 f'第二道斜率必须在内层输出 u = {u0} 处求值：dL/du = 3u² = {dLdu}。'), {
        'a1': {'stroke': GREY}, 'la1': {'fill': GREY}, 'd1': {'stroke': TEAL}, 'td1': {'fill': TEAL},
        'nu': {'stroke': YELLOW},
        'a2': {'stroke': YELLOW}, 'la2': {'fill': YELLOW},
        'd2': {'o': 1}, 'td2': {'o': 1},
    })

    # Step 4: Multiply local slopes -> 27 * 2 = 54
    sc.change(bi(f'Multiply both local rates: dL/dx = {dLdu} × {dudx} = {dLdx}.',
                 f'把两道局部导数相乘：dL/dx = {dLdu} × {dudx} = {dLdx}。'), {
        'nu': {'stroke': TEAL},
        'a2': {'stroke': GREY}, 'la2': {'fill': GREY}, 'd2': {'stroke': TEAL}, 'td2': {'fill': TEAL},
        'mul': {'o': 1}, 'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_branched_sum_paths():
    sc = Scene(bi('Add sensitivities across branched paths', '多路径分支：把各路径的灵敏度相加'), h=308)

    # Left inputs x=2, y=3
    sc.rect('nx', 22, 74, 72, 40, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.text('tx', 58, 74 + 20 + 5, f'x = {bx}', size=13, color=WHITE, weight=700, o=0)

    sc.rect('ny', 22, 168, 72, 40, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.text('ty', 58, 168 + 20 + 5, f'y = {by}', size=13, color=WHITE, weight=700, o=0)

    # Middle intermediates u = x+y = 5, v = xy = 6
    sc.rect('nu', 152, 74, 96, 40, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('tu', 200, 74 + 20 + 5, f'u=x+y={bu}', size=13, color=WHITE, weight=700, o=0)

    sc.rect('nv', 152, 168, 96, 40, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('tv', 200, 168 + 20 + 5, f'v=xy={bv}', size=13, color=WHITE, weight=700, o=0)

    # Right output L = u^2 + v = 31
    sc.rect('nL', 300, 120, 80, 44, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('tL', 340, 120 + 22 + 5, f'L = {bval}', size=14, color=WHITE, weight=700, o=0)

    # Edges
    sc.arrow('exu', 96, 94, 148, 94, color=GREY, sw=2.0, o=0)
    sc.arrow('exv', 96, 108, 148, 178, color=GREY, sw=2.0, o=0)
    sc.arrow('eyu', 96, 174, 148, 106, color=GREY, sw=1.5, dash='4 3', o=0)
    sc.arrow('eyv', 96, 188, 148, 188, color=GREY, sw=1.5, dash='4 3', o=0)
    sc.arrow('euL', 250, 94, 296, 134, color=GREY, sw=2.0, o=0)
    sc.arrow('evL', 250, 188, 296, 150, color=GREY, sw=2.0, o=0)

    # Path contribution badges
    sc.text('pu', 200, 62, f'x→u→L: 1·(2u) = {path_u_x}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('pv', 200, 228, f'x→v→L: y·1 = {path_v_x}', size=13, color=YELLOW, weight=700, o=0)

    # Bottom sum bar
    sc.rect('bar', 20, 250, 360, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 19 + 5,
            f'∂L/∂x = {path_u_x} + {path_v_x} = {bgrad[0]}   |   ∂L/∂y = {bgrad[1]}',
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Forward graph at (2, 3) -> u=5, v=6, L=31
    sc.change(bi(f'At (x, y) = ({bx}, {by}), both u = x+y = {bu} and v = xy = {bv} feed into L = u² + v = {bval}.',
                 f'在 (x, y) = ({bx}, {by}) 处，u = x+y = {bu} 与 v = xy = {bv} 共同汇聚到 L = u² + v = {bval}。'), {
        'nx': {'o': 1}, 'tx': {'o': 1}, 'ny': {'o': 1}, 'ty': {'o': 1},
        'nu': {'o': 1, 'stroke': YELLOW}, 'tu': {'o': 1},
        'nv': {'o': 1, 'stroke': YELLOW}, 'tv': {'o': 1},
        'nL': {'o': 1, 'stroke': YELLOW}, 'tL': {'o': 1},
        'exu': {'o': 1}, 'exv': {'o': 1}, 'eyu': {'o': 0.5}, 'eyv': {'o': 0.5},
        'euL': {'o': 1}, 'evL': {'o': 1},
    })

    # Step 2: Upper path x -> u -> L gives 2u = 10
    sc.change(bi(f'Along the upper path x → u → L: (∂u/∂x)(∂L/∂u) = 1 · 2u = {path_u_x}.',
                 f'沿上路 x → u → L：(∂u/∂x)(∂L/∂u) = 1 · 2u = {path_u_x}。'), {
        'nu': {'stroke': YELLOW}, 'nv': {'stroke': TEAL}, 'nL': {'stroke': TEAL},
        'exu': {'stroke': YELLOW, 'sw': 2.8}, 'euL': {'stroke': YELLOW, 'sw': 2.8},
        'pu': {'o': 1},
    })

    # Step 3: Lower path x -> v -> L gives y = 3
    sc.change(bi(f'Along the lower path x → v → L: (∂v/∂x)(∂L/∂v) = y · 1 = {path_v_x}.',
                 f'沿下路 x → v → L：(∂v/∂x)(∂L/∂v) = y · 1 = {path_v_x}。'), {
        'nu': {'stroke': TEAL}, 'exu': {'stroke': TEAL, 'sw': 2.0}, 'euL': {'stroke': TEAL, 'sw': 2.0}, 'pu': {'fill': TEAL},
        'nv': {'stroke': YELLOW}, 'exv': {'stroke': YELLOW, 'sw': 2.8}, 'evL': {'stroke': YELLOW, 'sw': 2.8},
        'pv': {'o': 1},
    })

    # Step 4: Sum both paths -> dL/dx = 13, dL/dy = 12
    sc.change(bi(f'Sum both paths for ∂L/∂x = {path_u_x} + {path_v_x} = {bgrad[0]}; symmetrically ∂L/∂y = 2u + x = {bgrad[1]}.',
                 f'两条路径相加得 ∂L/∂x = {path_u_x} + {path_v_x} = {bgrad[0]}；同理 ∂L/∂y = 2u + x = {bgrad[1]}。'), {
        'nv': {'stroke': TEAL}, 'exv': {'stroke': TEAL, 'sw': 2.0}, 'evL': {'stroke': TEAL, 'sw': 2.0}, 'pv': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('two-stage-multiply', scene_two_stage_multiply),
                 ('branched-sum-paths', scene_branched_sum_paths)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
