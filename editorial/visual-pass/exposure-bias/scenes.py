import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

ns = article_ns('exposure-bias')
d = ns['demo']()

sched = {s['model_prefix_probability']: s for s in d['schedules']}
s0 = sched[0]
s5 = sched[0.5]
s1 = sched[1]

p00_0, p01_0 = s0['q2'][0][0], s0['q2'][0][1]
p00_5, p01_5 = s5['q2'][0][0], s5['q2'][0][1]
p00_1, p01_1 = s1['q2'][0][0], s1['q2'][0][1]

nll_0 = abs(s0['gold_second_token_nll']) + 0.0
nll_5 = abs(s5['gold_second_token_nll']) + 0.0
nll_1 = abs(s1['gold_second_token_nll']) + 0.0

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'exposure-bias'
dims = {}


def scene_scheduled_sampling_shift():
    sc = Scene(bi('When swapped inputs erase a real pattern',
                  '输入被换掉后，规律为何消失'), h=290)

    # Top banner
    sc.rect('hdr', 18, 10, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 29, bi('true rule: after 0, next is always 0 (r = 0)',
                                '真实规律：前缀为 0 时下一词必为 0（r = 0）'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Left: two vertical bars for fitted P(next=0 | 0) and P(next=1 | 0)
    base_y = 192.0
    max_h = 116.0
    bw = 54.0
    x0, x1 = 56.0, 146.0

    sc.line('base', 34, base_y, 224, base_y, stroke=GREY, width=1.4, o=0)
    sc.line('half', 34, base_y - 0.5 * max_h, 224, base_y - 0.5 * max_h,
            stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.text('hlbl', 36, base_y - 0.5 * max_h - 4, '0.5', size=13, fill=GREY, anchor='start', o=0)

    sc.rect('b-0', x0, base_y - p00_0 * max_h, bw, p00_0 * max_h, fill=TEAL, rx=4, o=0)
    sc.text('v-0', x0 + bw / 2, base_y - p00_0 * max_h - 8, f'{p00_0:.2f}', size=14, fill=TEAL, weight=700, o=0)
    sc.text('l-0', x0 + bw / 2, base_y + 18, bi('0 after 0', '0 后接 0'), size=13, fill=WHITE, weight=700, o=0)

    sc.rect('b-1', x1, base_y - 3, bw, 3, fill=RED, rx=4, o=0)
    sc.text('v-1', x1 + bw / 2, base_y - 10, f'{p01_0:.2f}', size=14, fill=GREY, weight=700, o=0)
    sc.text('l-1', x1 + bw / 2, base_y + 18, bi('1 after 0', '0 后接 1'), size=13, fill=WHITE, weight=700, o=0)

    # Right readout card (x=240..384)
    sc.rect('card', 240, 56, 144, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c-r', 312, 86, 'r = 0.00', size=14, fill=YELLOW, weight=700, o=0)
    sc.text('c-nll', 312, 124, bi(f'true-data loss {nll_0:.2f}', f'真实数据损失 {nll_0:.2f}'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('c-st', 312, 162, bi('exact link ✓', '精确匹配 ✓'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('c-sub', 312, 192, bi('2nd = 1st', '第二个 = 第一个'), size=13, fill=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 240, 364, 34, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 262, bi('New input + old answer = a different lesson',
                                 '输入换了、答案照旧：学到的东西变了'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: r = 0 -> pure teacher forcing learns [1.00, 0.00], NLL 0.00
    st1 = {'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1},
           'base': {'o': 1}, 'half': {'o': 1}, 'hlbl': {'o': 1},
           'b-0': {'o': 1, 'fill': YELLOW}, 'v-0': {'o': 1, 'fill': YELLOW}, 'l-0': {'o': 1},
           'b-1': {'o': 1}, 'v-1': {'o': 1}, 'l-1': {'o': 1},
           'card': {'o': 1, 'stroke': YELLOW}, 'c-r': {'o': 1}, 'c-nll': {'o': 1}, 'c-st': {'o': 1}, 'c-sub': {'o': 1}}
    sc.change(bi('In this toy task the second symbol copies the first. Shown the true first symbol, the model learns 0 follows 0 with chance 1.00.',
                 '在这个小任务里，第二个符号照抄第一个。输入始终是真实的首符号时，模型学到：0 后面接 0 的概率是 1.00。'), st1)

    # Step 2: r = 0.5 -> fitted conditional shifts to [0.75, 0.25], gold NLL rises to 0.29
    h0_5, h1_5 = p00_5 * max_h, p01_5 * max_h
    sc.change(bi(f'With chance r = 0.5, swap the first symbol for a random model guess but keep the old answer. 0 after 0 falls to {p00_5:.2f}.',
                 f'以 r = 0.5 的概率把首符号换成模型随机猜的，答案仍用原来的。0 后接 0 的概率降到 {p00_5:.2f}。'), {
        'htxt': {'text': bi('r = 0.50: mismatched pairs pull it down', 'r = 0.50：错配样本把它拉低'), 'fill': YELLOW},
        'b-0': {'y': base_y - h0_5, 'height': h0_5, 'fill': YELLOW},
        'v-0': {'y': base_y - h0_5 - 8, 'text': f'{p00_5:.2f}', 'fill': YELLOW},
        'b-1': {'y': base_y - h1_5, 'height': h1_5, 'fill': YELLOW},
        'v-1': {'y': base_y - h1_5 - 8, 'text': f'{p01_5:.2f}', 'fill': YELLOW},
        'c-r': {'text': 'r = 0.50', 'fill': YELLOW},
        'c-nll': {'text': bi(f'true-data loss {nll_5:.2f}', f'真实数据损失 {nll_5:.2f}'), 'fill': YELLOW},
        'c-st': {'text': bi('fit is off', '学偏了'), 'fill': RED},
    })

    # Step 3: r = 1.0 -> fitted conditional collapses to [0.50, 0.50] (pure coin flip!), NLL = 0.69
    h0_1, h1_1 = p00_1 * max_h, p01_1 * max_h
    sc.change(bi('Now always swap (r = 1.0). After a 0, the model gives each next symbol chance 0.50, and so it does after a one: the link is gone.',
                 '现在总是替换（r = 1.0）。看到首符号后，下一个符号无论是哪种，概率都是 0.50：两者的联系消失了。'), {
        'htxt': {'text': bi('r = 1.00: dependence lost ([0.50, 0.50])', 'r = 1.00：依赖完全丢失（[0.50, 0.50]）'), 'fill': YELLOW},
        'b-0': {'y': base_y - h0_1, 'height': h0_1, 'fill': YELLOW},
        'v-0': {'y': base_y - h0_1 - 8, 'text': f'{p00_1:.2f}', 'fill': YELLOW},
        'b-1': {'y': base_y - h1_1, 'height': h1_1, 'fill': YELLOW},
        'v-1': {'y': base_y - h1_1 - 8, 'text': f'{p01_1:.2f}', 'fill': YELLOW},
        'card': {'stroke': RED},
        'c-r': {'text': 'r = 1.00', 'fill': YELLOW},
        'c-nll': {'text': bi(f'true-data loss {nll_1:.2f}', f'真实数据损失 {nll_1:.2f}'), 'fill': YELLOW},
        'c-st': {'text': bi('link lost ✗', '依赖丢失 ✗'), 'fill': RED},
    })

    # Step 4: Takeaway
    sc.change(bi('In this example, swapping in model guesses while keeping the old answers changes what the best model learns.',
                 '在这个例子里，输入换成模型的猜测、答案却不改，最优模型学到的东西就变了。'), {
        'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE},
        'b-0': {'fill': RED}, 'v-0': {'fill': RED},
        'b-1': {'fill': RED}, 'v-1': {'fill': RED},
        'c-r': {'fill': WHITE}, 'c-nll': {'fill': RED},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['scheduled-sampling-shift'] = scene_scheduled_sampling_shift().write(OUT, 'scheduled-sampling-shift')
print(json.dumps(dims))
