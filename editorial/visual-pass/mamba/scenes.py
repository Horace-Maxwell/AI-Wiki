import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('mamba')
selective_scan = ns['selective_scan']

u_all = np.array([1., 0, 2, -1, 0, .5, 0, 1])
_, states, (a_arr, b_arr, _) = selective_scan(u_all)

u4 = [float(x) for x in u_all[:4]]
a4 = [float(x) for x in a_arr[:4, 0]]
h4 = [float(x) for x in states[:4, 0]]

OUT = R / 'public' / 'anim' / 'mamba'
dims = {}


def scene_selective_memory_tank():
    sc = Scene(bi('How each input reshapes running memory',
                  '每个输入如何改变运行中的记忆'), h=276)

    # Left panel: live input badge, keep factor, and vertical memory tank
    sc.rect('in-box', 34, 18, 132, 28, fill='#172136', stroke=BLUE, sw=1.4, rx=5, o=0)
    sc.text('in-lbl', 100, 37,
            bi(f'input = {fmt(u4[0])}', f'输入 = {fmt(u4[0])}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('keep-lbl', 100, 62,
            bi(f'keep ×{a4[0]:.2f}', f'保留 ×{a4[0]:.2f}'),
            size=13, color=PURPLE, weight=700, o=0)

    tank_y, tank_h, max_v = 74, 114, 4.6
    tank_base = tank_y + tank_h

    def H(v):
        return v / max_v * tank_h

    sc.rect('tank', 70, tank_y, 60, tank_h, fill='#141d30', stroke=GREY, sw=1.6, rx=5, o=0)
    sc.rect('mem-fill', 72, tank_base, 56, 0, fill=TEAL, rx=3, o=0)
    sc.text('mem-lbl', 100, 207,
            bi(f'memory = {h4[0]:.2f}', f'记忆 = {h4[0]:.2f}'),
            size=13, color=TEAL, weight=700, o=0)

    # Right panel: 4-step state history chart
    ax = Axes(sc, 'ax', x=222, y=32, w=154, h=148,
              xlim=(0.7, 4.3), ylim=(0, 4.6),
              xticks=[1, 2, 3, 4], yticks=[0, 2, 4],
              xlabel=bi('token step', '第几步'),
              ylabel=bi('memory', '记忆值'), shown=False)

    for i in range(3):
        sc.line(f'seg{i}', ax.X(i + 1), ax.Y(h4[i]), ax.X(i + 2), ax.Y(h4[i + 1]),
                stroke=TEAL, width=2.4, o=0)
    for i in range(4):
        sc.circle(f'd{i}', ax.X(i + 1), ax.Y(h4[i]), 4.8, fill=TEAL, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 232, 364, 34, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('bt', 200, 254,
            bi('Each input changes how much old memory stays',
               '每个输入都会改变旧记忆保留的比例'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Token 1 (u = 1) -> h = 1.31
    h_px0 = H(h4[0])
    s1 = ax.show(1)
    s1.update({
        'in-box': {'o': 1, 'stroke': YELLOW},
        'in-lbl': {'o': 1, 'fill': YELLOW},
        'keep-lbl': {'o': 1},
        'tank': {'o': 1},
        'mem-fill': {'o': 1, 'y': tank_base - h_px0, 'height': h_px0, 'fill': YELLOW},
        'mem-lbl': {'o': 1, 'fill': YELLOW},
        'd0': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this hand-chosen scan, memory starts empty; first input {fmt(u4[0])} writes {h4[0]:.2f} into the memory tank.',
                 f'在这个手选参数的扫描例子里，记忆从零开始；第 1 个输入 {fmt(u4[0])} 写入后，记忆升至 {h4[0]:.2f}。'), s1)

    # Step 2: Token 2 (u = 0) -> keeps 0.50, shrinks to 0.66
    h_px1 = H(h4[1])
    sc.change(bi(f'Next input {fmt(u4[1])} keeps {a4[1]:.2f} of old memory and adds nothing, shrinking the tank to {h4[1]:.2f}.',
                 f'下一个输入 {fmt(u4[1])} 保留旧记忆的 {a4[1]:.2f} 且不写入新值，记忆缩至 {h4[1]:.2f}。'), {
        'd0': {'fill': TEAL},
        'in-lbl': {'text': bi(f'input = {fmt(u4[1])}', f'输入 = {fmt(u4[1])}'), 'fill': YELLOW},
        'keep-lbl': {'text': bi(f'keep ×{a4[1]:.2f}', f'保留 ×{a4[1]:.2f}'), 'fill': YELLOW},
        'mem-fill': {'y': tank_base - h_px1, 'height': h_px1, 'fill': YELLOW},
        'mem-lbl': {'text': bi(f'memory = {h4[1]:.2f}', f'记忆 = {h4[1]:.2f}'), 'fill': YELLOW},
        'seg0': {'o': 1, 'stroke': YELLOW},
        'd1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Token 3 (u = 2) -> keeps 0.12, surges to 4.33
    h_px2 = H(h4[2])
    sc.change(bi(f'Large input {fmt(u4[2])} drops old retention to {a4[2]:.2f} and writes fresh input, surging memory to {h4[2]:.2f}.',
                 f'较大输入 {fmt(u4[2])} 把旧记忆保留率压到 {a4[2]:.2f} 并写入新值，记忆跃升至 {h4[2]:.2f}。'), {
        'seg0': {'stroke': TEAL}, 'd1': {'fill': TEAL},
        'in-lbl': {'text': bi(f'input = {fmt(u4[2])}', f'输入 = {fmt(u4[2])}'), 'fill': YELLOW},
        'keep-lbl': {'text': bi(f'keep ×{a4[2]:.2f}', f'保留 ×{a4[2]:.2f}'), 'fill': YELLOW},
        'mem-fill': {'y': tank_base - h_px2, 'height': h_px2, 'fill': YELLOW},
        'mem-lbl': {'text': bi(f'memory = {h4[2]:.2f}', f'记忆 = {h4[2]:.2f}'), 'fill': YELLOW},
        'seg1': {'o': 1, 'stroke': YELLOW},
        'd2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Token 4 (u = -1) -> keeps 0.73, settles to 2.85
    h_px3 = H(h4[3])
    sc.change(bi(f'Negative input {fmt(u4[3])} raises retention to {a4[3]:.2f}, holding most of the state as it settles to {h4[3]:.2f}.',
                 f'负输入 {fmt(u4[3])} 把保留率提到 {a4[3]:.2f}，留住大部分旧状态，落到 {h4[3]:.2f}。'), {
        'seg1': {'stroke': TEAL}, 'd2': {'fill': TEAL},
        'in-lbl': {'text': bi(f'input = {fmt(u4[3])}', f'输入 = {fmt(u4[3])}'), 'fill': YELLOW},
        'keep-lbl': {'text': bi(f'keep ×{a4[3]:.2f}', f'保留 ×{a4[3]:.2f}'), 'fill': YELLOW},
        'mem-fill': {'y': tank_base - h_px3, 'height': h_px3, 'fill': YELLOW},
        'mem-lbl': {'text': bi(f'memory = {h4[3]:.2f}', f'记忆 = {h4[3]:.2f}'), 'fill': YELLOW},
        'seg2': {'o': 1, 'stroke': YELLOW},
        'd3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway with scope limits
    sc.change(bi('In this small hand-chosen scan (not trained weights, Mamba-2 or Mamba-3), each input adjusts how much old memory survives.',
                 '在这个手写参数的小例子里（非训练权重或 Mamba-2/3），每个输入都会调整旧记忆留存比例。'), {
        'in-box': {'stroke': BLUE}, 'in-lbl': {'fill': BLUE},
        'keep-lbl': {'fill': PURPLE},
        'mem-fill': {'fill': TEAL}, 'mem-lbl': {'fill': TEAL},
        'seg2': {'stroke': TEAL}, 'd3': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('selective-memory-tank', scene_selective_memory_tank)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
