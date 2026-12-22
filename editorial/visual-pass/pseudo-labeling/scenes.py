import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *
import numpy as np

R = Path(__file__).resolve().parents[3]
ns = article_ns('pseudo-labeling')
WEAK = ns['WEAK']
sigmoid = ns['sigmoid']
w0 = ns['initial']()

# Isolated wrong-pseudo-label reinforcement on WEAK[4] (true class 0, pseudo-label 1)
x = WEAK[4]
ws = [w0.copy()]
ps = [float(sigmoid(x @ w0))]
w = w0.copy()
for _ in range(10):
    p = float(sigmoid(x @ w))
    w = w - 0.1 * (p - 1.0) * x
    ws.append(w.copy())
    ps.append(float(sigmoid(x @ w)))

p0, p1, p5, p10 = ps[0], ps[1], ps[5], ps[10]

OUT = R / 'public' / 'anim' / 'pseudo-labeling'
dims = {}


def scene_confirmation_bias():
    q0, q1, q5, q10 = 1 - p0, 1 - p1, 1 - p5, 1 - p10
    sc = Scene(bi('How a wrong pseudo-label reinforces itself',
                  '错误伪标签如何越学越自信'), h=296)

    # Top: status + true class audit badge
    sc.text('st-lbl', 24, 24, bi('Step 0 (before update)', '第 0 步（更新前）'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)
    sc.text('tr-lbl', 376, 24, bi('Hidden truth: class 0', '隐藏真值：类别 0'),
            size=13, color=BLUE, anchor='end', weight=700, o=0)

    # Horizontal probability bars: Wrong class 1 vs True class 0
    bx, bw, bh = 124, 214, 28
    y_w, y_t = 68, 126
    th_x = bx + 0.80 * bw   # threshold 0.80 line

    sc.text('lw', bx - 10, y_w + 19, bi('Wrong class 1', '错误类别 1'), size=13, color=RED, anchor='end', weight=700, o=0)
    sc.text('lt', bx - 10, y_t + 19, bi('True class 0', '真实类别 0'), size=13, color=BLUE, anchor='end', weight=700, o=0)

    sc.rect('bg-w', bx, y_w, bw, bh, fill='#172136', stroke=DIM, sw=1.1, rx=5, o=0)
    sc.rect('bg-t', bx, y_t, bw, bh, fill='#172136', stroke=DIM, sw=1.1, rx=5, o=0)

    sc.rect('bar-w', bx, y_w, bw * p0, bh, fill=RED, rx=5, o=0)
    sc.rect('bar-t', bx, y_t, bw * (1 - p0), bh, fill=BLUE, rx=5, o=0)

    sc.text('vw', bx + bw + 8, y_w + 19, f'{p0:.3f}', size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('vt', bx + bw + 8, y_t + 19, f'{q0:.3f}', size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Threshold 0.80 dashed vertical line
    sc.line('th-ln', th_x, 50, th_x, 166, color=YELLOW, sw=1.6, dash='4 3', o=0)
    sc.text('th-txt', th_x, 184, bi('pass mark 0.80', '门槛 0.80'), size=13, color=YELLOW, weight=700, o=0)

    # Gate verdict pill
    sc.rect('pill', 112, 198, 176, 28, fill='#2a1618', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('ptxt', 200, 217, bi('Accepted as class 1!', '被接受为类别 1！'), size=13, color=RED, weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 244, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 244 + 19 + 5,
            bi('Here, a wrong label makes the error deeper',
               '这个例子里，用错标签训练让错误加深'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial prediction 0.839 for wrong class 1
    s1 = {
        'st-lbl': {'o': 1, 'fill': YELLOW}, 'tr-lbl': {'o': 1},
        'lw': {'o': 1}, 'lt': {'o': 1}, 'bg-w': {'o': 1}, 'bg-t': {'o': 1},
        'bar-w': {'o': 1, 'width': bw * p0, 'fill': YELLOW},
        'bar-t': {'o': 1, 'width': bw * (1 - p0), 'fill': BLUE},
        'vw': {'o': 1, 'text': f'{p0:.3f}', 'fill': YELLOW},
        'vt': {'o': 1, 'text': f'{q0:.3f}', 'fill': BLUE},
    }
    sc.change(bi(f'A teaching example: the model gives class 1 a chance of {p0:.3f} for a point that is really class 0. No person has labeled it.',
                 f'教学例子：有个点实际属于类别 0，模型却给类别 1 打出 {p0:.3f} 的概率。没有人给这个点标过答案。'), s1)

    # Step 2: Confidence gate 0.80 accepts it!
    sc.change(bi(f'{p0:.3f} is over the 0.80 bar, so the guess “class 1” is kept and used as if it were the answer: a pseudo-label.',
                 f'{p0:.3f} 超过 0.80 的门槛，于是“类别 1”这个猜测被留下，当作正确答案来用，这就叫伪标签。'), {
        'bar-w': {'fill': RED}, 'vw': {'fill': RED},
        'th-ln': {'o': 1, 'stroke': YELLOW}, 'th-txt': {'o': 1, 'fill': YELLOW},
        'pill': {'o': 1, 'stroke': YELLOW}, 'ptxt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 1 gradient step -> 0.850
    sc.change(bi(f'Train one step on that wrong label and the chance of class 1 rises from {p0:.3f} to {p1:.3f}.',
                 f'拿这个错误标签训练一步，类别 1 的概率从 {p0:.3f} 升到 {p1:.3f}。'), {
        'st-lbl': {'text': bi('After 1 step', '更新 1 步后'), 'fill': YELLOW},
        'th-ln': {'stroke': GREY}, 'th-txt': {'fill': GREY},
        'pill': {'stroke': RED}, 'ptxt': {'fill': RED},
        'bar-w': {'width': bw * p1, 'fill': YELLOW},
        'bar-t': {'width': bw * (1 - p1), 'fill': BLUE},
        'vw': {'text': f'{p1:.3f}', 'fill': YELLOW},
        'vt': {'text': f'{q1:.3f}', 'fill': BLUE},
    })

    # Step 4: 5 more steps -> p5
    sc.change(bi(f'After 5 such steps on this one point it is {p5:.3f}, and the true class 0 has dropped to {q5:.3f}.',
                 f'只对这一个点这样训练到第 5 步，概率为 {p5:.3f}，真实类别 0 降到 {q5:.3f}。'), {
        'st-lbl': {'text': bi('After 5 steps', '更新 5 步后'), 'fill': YELLOW},
        'bar-w': {'width': bw * p5, 'fill': YELLOW},
        'bar-t': {'width': bw * q5, 'fill': BLUE},
        'vw': {'text': f'{p5:.3f}', 'fill': YELLOW},
        'vt': {'text': f'{q5:.3f}', 'fill': BLUE},
    })

    # Step 5: 10 steps + Takeaway
    sc.change(bi(f'After 10 steps it is {p10:.3f}. In this example training did its job, but the answer it was given was wrong.',
                 f'第 10 步到达 {p10:.3f}。在这个例子里，训练照章办事，只是给它的答案是错的。'), {
        'st-lbl': {'text': bi('After 10 steps', '更新 10 步后'), 'fill': RED},
        'bar-w': {'width': bw * p10, 'fill': RED},
        'bar-t': {'width': bw * q10, 'fill': BLUE},
        'vw': {'text': f'{p10:.3f}', 'fill': RED},
        'vt': {'text': f'{q10:.3f}', 'fill': BLUE},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['confirmation-bias'] = scene_confirmation_bias().write(OUT, 'confirmation-bias')
print(json.dumps(dims))
