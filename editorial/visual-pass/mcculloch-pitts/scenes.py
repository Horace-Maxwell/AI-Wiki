import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Worked a AND NOT b rule from the article: threshold k = 1, 1 excitatory input a, 1 inhibitory input b
k_thresh = 1


def mp_step(a_in, b_veto, k=k_thresh):
    return int(a_in >= k and b_veto == 0)


y_00 = mp_step(0, 0)
y_10 = mp_step(1, 0)
y_11 = mp_step(1, 1)
assert (y_00, y_10, y_11) == (0, 1, 0)

OUT = R / 'public' / 'anim' / 'mcculloch-pitts'
dims = {}


def scene_threshold_veto_delay():
    sc = Scene(bi('Threshold, veto, and a one-step delay',
                  '阈值、抑制否决与一拍延迟'), h=256)

    # Left input boxes: excitatory a(t) and inhibitory b(t)
    sc.rect('a-box', 24, 34, 96, 36, fill='#172136', stroke=BLUE, sw=1.7, rx=7, o=0)
    sc.text('a-txt', 72, 34 + 18 + 5, bi('support a: 0', '兴奋 a：0'), size=13, color=BLUE, weight=700, o=0)

    sc.rect('b-box', 24, 114, 96, 36, fill='#172136', stroke=GREY, sw=1.7, rx=7, o=0)
    sc.text('b-txt', 72, 114 + 18 + 5, bi('veto b: 0', '抑制 b：0'), size=13, color=GREY, weight=700, o=0)

    # Central neuron rounded capsule (threshold k = 1)
    cx, cy, nw, nh = 200, 92, 68, 44
    sc.arrow('arr-a', 122, 54, cx - nw / 2 - 3, cy - 8, color=BLUE, width=2.2, o=0)
    sc.line('ln-b', 122, 130, cx - nw / 2 - 9, cy + 10, stroke=GREY, width=2.2, o=0)
    sc.circle('veto-dot', cx - nw / 2 - 4, cy + 11, 4.0, fill='#172136', stroke=GREY, sw=2.0, o=0)

    sc.rect('neuron', cx - nw / 2, cy - nh / 2, nw, nh, fill='#172136', stroke=WHITE, sw=2.0, rx=20, o=0)
    sc.text('n-txt', cx, cy + 5, f'k = {k_thresh}', size=14, color=WHITE, weight=700, o=0)

    # Delayed output arrow (+1 step) and output box y(t+1)
    sc.arrow('arr-y', cx + nw / 2 + 3, cy, 282, cy, color=GREY, width=2.2, o=0)
    sc.text('del-txt', 257, cy - 12, bi('+1 step', '晚 1 拍'), size=13, color=GREY, weight=600, o=0)

    sc.rect('y-box', 286, 74, 90, 36, fill='#172136', stroke=GREY, sw=1.8, rx=7, o=0)
    sc.text('y-txt', 331, 74 + 18 + 5, bi(f'output: {y_00}', f'输出：{y_00}'), size=13, color=GREY, weight=700, o=0)

    # Three bottom record chips matching the article's table cases
    cw, ch, cy_bar = 108, 32, 196
    xs = [22, 146, 270]
    for idx, (x, lbl, col) in enumerate([
        (xs[0], f'(0, 0) → {y_00}', GREY),
        (xs[1], f'(1, 0) → {y_10} ✓', TEAL),
        (xs[2], f'(1, 1) → {y_11} ✗', RED),
    ]):
        sc.rect(f'c{idx}-box', x, cy_bar, cw, ch, fill='#172136', stroke=DIM, sw=1.4, rx=6, o=0)
        sc.text(f'c{idx}-txt', x + cw / 2, cy_bar + ch / 2 + 5, lbl, size=13, color=col, weight=700, o=0)

    # Step 1: (0, 0) -> 0 (quiet veto does not supply excitation)
    sc.step(bi(f'Invented teaching neuron: it fires only if a support input is on and no veto input is on. With both off, its output stays {y_00}.',
               f'虚构的教学用神经元：只有“兴奋”输入亮着、而“否决”输入没亮时，它才会发放。两个输入都是 0，输出就保持 {y_00}。'),
            a__box={'o': 1}, a__txt={'o': 1},
            b__box={'o': 1}, b__txt={'o': 1},
            arr__a={'o': 1}, ln__b={'o': 1}, veto__dot={'o': 1},
            neuron={'o': 1}, n__txt={'o': 1},
            arr__y={'o': 1}, del__txt={'o': 1},
            y__box={'o': 1, 'stroke': YELLOW}, y__txt={'o': 1, 'fill': YELLOW},
            c0__box={'o': 1, 'stroke': YELLOW}, c0__txt={'o': 1, 'fill': YELLOW})

    # Step 2: (1, 0) -> 1 (excitation reaches k = 1 with no veto)
    sc.step(bi(f'Support a turns on (1) while veto b stays 0. The neuron fires, so its output is {y_10} one step later.',
               f'兴奋 a 变为 1，否决 b 仍是 0。神经元发放，下一拍输出为 {y_10}。'),
            c0__box={'stroke': DIM}, c0__txt={'fill': GREY},
            a__box={'stroke': YELLOW},
            a__txt={'text': bi('support a: 1', '兴奋 a：1'), 'fill': YELLOW},
            arr__a={'stroke': YELLOW},
            neuron={'stroke': YELLOW},
            y__box={'stroke': YELLOW},
            y__txt={'text': bi(f'output: {y_10} ✓', f'输出：{y_10} ✓'), 'fill': YELLOW},
            c1__box={'o': 1, 'stroke': YELLOW}, c1__txt={'o': 1, 'fill': YELLOW})

    # Step 3: (1, 1) -> 0 (active veto blocks firing even though support is 1)
    sc.step(bi(f'Now veto b is on too. Even with support, one active veto stops the neuron, so the output goes back to {y_11}.',
               f'现在否决 b 也亮了。即使有兴奋输入，只要有一个否决输入亮着，神经元就不发放，输出又回到 {y_11}。'),
            a__box={'stroke': BLUE}, a__txt={'fill': BLUE}, arr__a={'stroke': BLUE},
            c1__box={'stroke': TEAL}, c1__txt={'fill': TEAL},
            b__box={'stroke': YELLOW},
            b__txt={'text': bi('veto b: 1', '抑制 b：1'), 'fill': YELLOW},
            ln__b={'stroke': YELLOW}, veto__dot={'stroke': YELLOW, 'fill': YELLOW},
            neuron={'stroke': RED},
            y__box={'stroke': YELLOW},
            y__txt={'text': bi(f'output: {y_11} ✗', f'输出：{y_11} ✗'), 'fill': YELLOW},
            c2__box={'o': 1, 'stroke': YELLOW}, c2__txt={'o': 1, 'fill': YELLOW})

    # Step 4: Highlight discrete 1-step synaptic delay
    sc.step(bi('The output always shows up one time step after the inputs. This model counts time in such steps.',
               '输出总是比输入晚一个时间步出现。这个模型就是用这样的时间步来计时的。'),
            b__box={'stroke': RED}, b__txt={'fill': RED},
            ln__b={'stroke': RED}, veto__dot={'stroke': RED, 'fill': RED},
            y__box={'stroke': RED}, y__txt={'fill': RED},
            c2__box={'stroke': RED}, c2__txt={'fill': RED},
            arr__y={'stroke': YELLOW}, del__txt={'fill': YELLOW})

    # Step 5: Final takeaway frame
    sc.step(bi('In this model a neuron either fires or not, a veto always wins, and the delay is fixed. It is simple logic, with no learned weights.',
               '在这个模型里，神经元要么发放要么不发放，否决总是优先，延迟固定。这是简单的逻辑，没有学出来的权重。'),
            arr__y={'stroke': WHITE}, del__txt={'fill': WHITE},
            neuron={'stroke': WHITE})

    return sc


dims['threshold-veto-delay'] = scene_threshold_veto_delay().write(OUT, 'threshold-veto-delay')
print(json.dumps(dims))
