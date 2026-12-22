import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('scaling-laws')
d = ns['demo']()
fit = d['fit']
floor = fit['floor']
sizes = [1, 4, 16, 64]
val = [float(v) for v in ns['predict'](np.array(sizes, float), fit)]
above = [v - floor for v in val]
assert all(0.45 < b / a < 0.55 for a, b in zip(above, above[1:]))
real64 = d['synthetic_loss'][6]
assert d['size_millions'][6] == 64 and abs(real64 - val[3]) < 0.02

OUT = R / 'public' / 'anim' / 'scaling-laws'
XS, BASE, U = [36, 128, 220, 312], 234, 44


def scene():
    sc = Scene(bi('Bigger model, smaller gain each time', '模型越大，每次进步越小'), h=322)
    sc.text('axis', 20, 24, bi('error score (lower is better)', '错误分（越低越好）'), size=13, fill=GREY, anchor='start')
    for i, (n, v) in enumerate(zip(sizes, val)):
        x = XS[i]
        sc.rect(f'f-{i}', x, BASE - floor * U, 52, floor * U, fill=DIM, rx=2, o=0)
        sc.rect(f'g-{i}', x, BASE - floor * U, 52, 0, fill=BLUE, rx=2, o=0)
        sc.text(f'v-{i}', x + 26, BASE - v * U - 8, f'{v:.2f}', size=15, weight=700, o=0)
        sc.text(f'n-{i}', x + 26, BASE + 22, bi(f'size {n}', f'规模 {n}'), size=13, weight=700, o=0)
    sc.line('base', 24, BASE, 376, BASE, stroke=DIM, width=1.5)
    sc.text('gain', 200, 284, bi('', ''), size=14, weight=700, o=0)
    sc.text('flo', 200, 310, bi(f'grey: a floor of about {floor:.1f} that stays', f'灰色：约 {floor:.1f} 的底线，一直都在'),
            size=13, fill=GREY, o=0)

    def show(i, color=YELLOW):
        h = above[i] * U
        return {f'f-{i}': {'o': 1}, f'g-{i}': {'o': 1, 'y': BASE - floor * U - h, 'height': h, 'fill': color},
                f'v-{i}': {'o': 1, 'fill': color}, f'n-{i}': {'o': 1}}

    def calm(i):
        return {f'g-{i}': {'fill': BLUE}, f'v-{i}': {'fill': WHITE}}

    drop = [val[i] - val[i + 1] for i in range(3)]
    sc.change(bi(f'A curve fitted to made-up test results says the smallest model has an error score of {val[0]:.2f}.',
                 f'按虚构测试数据拟合的曲线：最小的模型，错误分是 {val[0]:.2f}。'), show(0))
    sc.change(bi(f'Make it 4 times bigger: the score falls to {val[1]:.2f}. That is a large gain.',
                 f'规模放大到 4 倍：错误分降到 {val[1]:.2f}，进步很大。'),
              {**calm(0), **show(1), 'flo': {'o': 1}, 'gain': {'o': 1, 'text': bi(f'gain: {drop[0]:.2f}', f'进步：{drop[0]:.2f}'), 'fill': YELLOW}})
    sc.change(bi(f'4 times bigger again: {val[2]:.2f}. The same jump in size now buys about half as much.',
                 f'再放大 4 倍：{val[2]:.2f}。同样的放大，这次只换来约一半的进步。'),
              {**calm(1), **show(2), 'gain': {'text': bi(f'gain: {drop[1]:.2f}', f'进步：{drop[1]:.2f}')}})
    s = {**calm(2), **show(3, PURPLE), 'gain': {'text': bi(f'forecast for size 64: {val[3]:.2f}', f'规模 64 的预测值：{val[3]:.2f}'), 'fill': PURPLE}}
    s['g-3'] = {**s['g-3'], 'fill': YELLOW}
    s['v-3'] = {**s['v-3'], 'fill': YELLOW}
    sc.change(bi('This steady pattern is a “scaling law”. A curve fitted to smaller sizes can forecast size 64.',
                 '这种稳定的规律叫“扩展定律”。用小规模拟合出的曲线，可以预测规模 64。'), s)
    sc.change(bi(f'Size 64 was kept out of the fit. Its measured score, {real64:.2f}, matches the forecast closely.',
                 f'规模 64 没有参与拟合。它测出来是 {real64:.2f}，和预测很接近。'),
              {'gain': {'text': bi(f'measured at size 64: {real64:.2f}', f'规模 64 实测：{real64:.2f}'), 'fill': TEAL},
               'g-3': {'fill': TEAL}, 'v-3': {'fill': YELLOW}})
    sc.change(bi('In this example more size keeps helping, less each time. Far beyond the tests, it is only a guess.',
                 '这个例子里，加大规模一直有用，但越来越少。远超测过的范围，就只是猜测。'),
              {'v-3': {'fill': WHITE}, 'gain': {'text': bi('a summary of tests, not a promise', '是对测试的总结，不是保证'), 'fill': YELLOW}})
    return sc


name = json.loads((Path(__file__).parent / 'placement.json').read_text())[0]['name']
print(json.dumps({name: scene().write(OUT, name)}))
