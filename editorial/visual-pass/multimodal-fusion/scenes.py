import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('multimodal-fusion')
np = ns['np']
cases = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
a = np.array([c[0] for c in cases], float)
b = np.array([c[1] for c in cases], float)
y = a * b
only_a = a * float(np.mean(a * y))                  # best straight-line guess from one sensor
both_add, _ = ns['fit'](a, b, y, 'concat')
add_guess = ns['design'](a, b, 'concat') @ both_add
both_mul, _ = ns['fit'](a, b, y)
mul_guess = ns['design'](a, b) @ both_mul
assert np.allclose(only_a, 0) and np.allclose(add_guess, 0) and np.allclose(mul_guess, y)

OUT = R / 'public' / 'anim' / 'multimodal-fusion'
NAME = 'clue-is-in-the-pair'
COLS = [40, 108, 188, 300]


def sign(v):
    return '+1' if v > .5 else '−1' if v < -.5 else '0'


def scene():
    sc = Scene(bi('When the clue is in the two together', '线索藏在两个读数的搭配里'), h=300)
    heads = [bi('left', '左'), bi('right', '右'), bi('answer', '答案'), bi('guess', '猜测')]
    for k, h in enumerate(heads):
        sc.text(f'h{k}', COLS[k], 30, h, size=14, fill=GREY, weight=700, o=0)
    for r, (u, v) in enumerate(cases):
        yy = 46 + r * 44
        sc.rect(f'row{r}', 10, yy, 380, 36, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
        for k, val in enumerate((u, v, int(y[r]))):
            sc.text(f'v{r}{k}', COLS[k], yy + 24, sign(val), size=16, fill=WHITE, weight=700, o=0)
        sc.text(f'v{r}3', COLS[3], yy + 24, '0', size=16, fill=WHITE, weight=700, o=0)
        sc.text(f'm{r}', 362, yy + 24, '✗', size=18, fill=RED, weight=700, o=0)
    sc.text('how', 200, 250, '', size=14, fill=YELLOW, weight=700, o=0)
    sc.text('tot', 200, 280, '', size=13, fill=WHITE, o=0)

    def guesses(g, en, zh):
        out = {'how': {'o': 1, 'text': bi(en, zh), 'fill': YELLOW}, 'h3': {'o': 1}}
        n = 0
        for r in range(4):
            ok = abs(float(g[r]) - y[r]) < 1e-9
            n += ok
            out[f'v{r}3'] = {'o': 1, 'text': bi(sign(g[r]), sign(g[r])), 'fill': YELLOW}
            out[f'm{r}'] = {'o': 1, 'text': '✓' if ok else '✗', 'fill': TEAL if ok else RED}
        out['tot'] = {'o': 1, 'text': bi(f'right: {n} of 4', f'猜对：4 次中 {n} 次')}
        return out

    table = {f'h{k}': {'o': 1} for k in range(3)}
    table.update({f'row{r}': {'o': 1} for r in range(4)})
    table.update({f'v{r}{k}': {'o': 1} for r in range(4) for k in range(3)})
    sc.change(bi('A made-up puzzle with two sensors. The answer is +1 when they agree and −1 when they differ.',
                 '虚构谜题：两个传感器。读数相同答案是 +1，不同则是 −1。'),
              {**table, **{f'v{r}2': {'o': 1, 'fill': YELLOW} for r in range(4)}})
    sc.change(bi('Look only at the left one. Each of its readings goes with both answers, so the best guess is 0.',
                 '只看左边。它的每种读数都对应过两种答案，最好只能猜 0。'),
              {**{f'v{r}{k}': {'fill': WHITE} for r in range(4) for k in (1, 2)},
               **{f'v{r}1': {'o': 0.25} for r in range(4)}, **guesses(only_a, 'left sensor only', '只用左传感器')})
    sc.change(bi('Use both, but just add them up with a weight each. The best such sum still guesses 0.',
                 '两个都用，但只是各乘一个权重再相加。最好的加法仍然只会猜 0。'),
              {**{f'v{r}1': {'o': 1} for r in range(4)}, **guesses(add_guess, 'left and right, added', '两个读数相加')})
    sc.change(bi('Now add one new clue: the two readings multiplied. It is +1 when they agree, −1 when not.',
                 '加一条新线索：两个读数相乘。相同得 +1，不同得 −1。'),
              guesses(mul_guess, 'clue: left × right', '线索：左 × 右'))
    blank = guesses(only_a, 'right sensor is broken', '右传感器坏了')
    blank.update({f'v{r}1': {'o': 0.25} for r in range(4)})
    sc.change(bi('If one sensor goes missing, the pairing is lost and the guess falls back to 0.',
                 '一旦缺了一个传感器，搭配就看不到了，猜测又退回 0。'), blank)
    end = guesses(mul_guess, 'the clue is in the pair', '线索在搭配里')
    end.update({f'v{r}1': {'o': 1} for r in range(4)})
    sc.change(bi('So in this puzzle, combining sources helps only when the way they relate is used.',
                 '所以在这个谜题里，合并信息要用上两者的关系才有用。'), end)
    return sc


print(json.dumps({NAME: scene().write(OUT, NAME)}))
