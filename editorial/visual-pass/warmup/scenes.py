import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'warmup'
ns = article_ns('warmup')
F = ns['F']
cold = [1.0] + [float(r[1]) for r in ns['fit'](mode='none')]
warm = [1.0] + [float(r[1]) for r in ns['fit']()]
big = [1.0] + [float(r[1]) for r in ns['fit'](F(3, 5))]
rates = [float(r[0]) for r in ns['fit']()]
assert abs(cold[1] + 0.6) < 1e-9 and abs(warm[1] - 0.6) < 1e-9 and rates[:4] == [0.1, 0.2, 0.3, 0.4] and abs(big[12]) > 1.3
CX = {'l': 102, 'r': 298}
BASE = 232


def pos(side, th):
    return round(CX[side] + 62 * th, 2), round(BASE - 74 * th * th, 2)


def bowl(side):
    return pts_str([pos(side, -1.4 + 2.8 * i / 60) for i in range(61)])


def scene():
    sc = Scene(bi('Warmup: take small steps at first', '预热：开头先迈小步'), h=300)
    sc.text('goal', 200, 20, bi('Goal: get the ball to the bottom', '目标：让球停到碗底'), size=13, fill=GREY)
    for side, name in (('l', bi('full step at once', '一上来就大步')), ('r', bi('small steps first', '先迈小步'))):
        sc.text(f'h-{side}', CX[side], 50, name, size=14, weight=700)
        sc.polyline(f'bowl-{side}', [pos(side, -1.4 + 2.8 * i / 60) for i in range(61)], stroke=DIM, width=2.5)
        sc.circle(f'start-{side}', *pos(side, 1.0), 4, fill=GREY)
        sc.circle(f'ball-{side}', *pos(side, 1.0), 9, fill=BLUE)
    sc.line('hop', *pos('l', 1.0), *pos('l', 1.0), stroke=YELLOW, width=2, dash='5 4', o=0)
    sc.text('size', CX['r'], 262, bi('step size: 0.1', '步长：0.1'), size=13, weight=700, o=0)
    sc.text('end', 200, 290, bi('Gentle start, but the later step still counts.', '开头轻一点，后面的步长照样要选对。'),
            size=13, fill=YELLOW, weight=700, o=0)

    def move(side, th, color=YELLOW):
        x, y = pos(side, th)
        return {'cx': x, 'cy': y, 'fill': color}

    sc.change(bi('Training is like rolling a ball to the bottom of a bowl, one step at a time. Both balls start high.',
                 '训练好比让球一步步滚到碗底。两个球从同样高的地方出发。'),
              {'ball-l': {'fill': YELLOW}, 'ball-r': {'fill': YELLOW}})
    x0, y0 = pos('l', 1.0)
    x1, y1 = pos('l', cold[1])
    sc.change(bi('A full-size first step overshoots: the left ball jumps past the bottom to the other side.',
                 '第一步就用大步长会冲过头：左边的球越过碗底，跳到了对面。'),
              {'ball-l': move('l', cold[1]), 'ball-r': {'fill': BLUE}, 'hop': {'o': 1, 'x2': x1, 'y2': y1}})
    sc.change(bi('Warmup starts with a small step and grows it. The right ball goes down the same side, gently.',
                 '预热是先迈小步，再逐渐加大。右边的球顺着同一侧平稳下行。'),
              {'ball-l': {'fill': BLUE}, 'hop': {'o': 0}, 'ball-r': move('r', warm[1]), 'size': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'By step 4 the right ball has full step size, {rates[3]:g}. It sits nearer the bottom than the left one.',
                 f'到第 4 步，右球的步长到了正常值 {rates[3]:g}。它比左球更靠近碗底。'),
              {'ball-l': move('l', cold[4], BLUE), 'ball-r': move('r', warm[4]), 'size': {'text': bi(f'step size: {rates[3]:g}', f'步长：{rates[3]:g}')}})
    sc.change(bi('But if the full size is too big, say 0.6, the small start only delays trouble: the ball climbs out.',
                 '可如果正常步长太大（比如 0.6），小步开头只能拖延：球还是越荡越高。'),
              {'ball-r': move('r', big[12], RED), 'size': {'text': bi('full size 0.6: too big', '正常步长 0.6：太大'), 'fill': YELLOW}})
    sc.change(bi('In this toy bowl, warmup makes the start gentle. It does not rescue a step size that is too big.',
                 '在这个玩具碗里，预热让开头平稳，但救不了过大的步长。'),
              {'end': {'o': 1}, 'ball-r': {'fill': RED}})
    return sc


print(json.dumps({'small-steps-first': scene().write(OUT, 'small-steps-first')}))
