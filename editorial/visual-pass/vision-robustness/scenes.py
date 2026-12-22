import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
import contextlib, io
import numpy as np

OUT = R / 'public' / 'anim' / 'vision-robustness'
ns = article_ns('vision-robustness')
d = ns['demo']()
A, B = d['results']['center_trained'], d['results']['shift_trained']
pct = lambda v: f'{100 * v:.0f}'
TESTS = [
    ('mv', bi('moved', '挪了位置'), A['clean_shifted_distribution']['accuracy'], B['clean_shifted_distribution']['accuracy']),
    ('co', bi('speckled, faded, blurred', '噪点、变淡、模糊'), 1 - A['reference_normalized']['raw_mean_error'], 1 - B['reference_normalized']['raw_mean_error']),
    ('n1', bi('nudged once to fool it', '故意微调一次'), A['attack']['fgsm_accuracy'], B['attack']['fgsm_accuracy']),
    ('nm', bi('many tries at nudging', '反复试着微调'), A['attack']['candidate_pool_robust_accuracy'], B['attack']['candidate_pool_robust_accuracy'])]
assert [pct(t[2]) for t in TESTS] == ['54', '55', '0', '0'] and [pct(t[3]) for t in TESTS] == ['100', '88', '40', '0']

x, labels = ns['dataset'](80, 29, spread=2)
i = 0
p, _ = ns['train'](shift=True)
_, g = ns['per_image_loss_and_gradient'](x[i:i + 1], labels[i:i + 1], p)[:2]
moved = x[i, :, :, 0]
noisy = ns['corruption'](x[i:i + 1], 'noise', 2, np.random.default_rng(37))[0, :, :, 0]
nudged = np.clip(x[i] + d['epsilon_in_pixel_units'] * np.sign(g[0]), 0, 1)[:, :, 0]
middle = ns['dataset'](2, 11)[0][i, :, :, 0]
PICS = {'mv': moved, 'co': noisy, 'n1': nudged, 'nm': nudged}


def grey(v):
    c = int(round(20 + 225 * float(v)))
    return f'#{c:02x}{c:02x}{c:02x}'


def picture(sc, key, img, x0, y0, s):
    for r in range(8):
        for c in range(8):
            sc.rect(f'{key}-{r}-{c}', x0 + c * s, y0 + r * s, s, s, fill=grey(img[r, c]), rx=0, o=0)
    return {f'{key}-{r}-{c}': {'o': 1} for r in range(8) for c in range(8)}


def scene():
    sc = Scene(bi('Passing one test is not enough', '只过一种考试还不够'), h=330)
    sc.text('ha', 270, 22, bi('Model A', '模型甲'), size=14, weight=700)
    sc.text('hb', 356, 22, bi('Model B', '模型乙'), size=14, weight=700)
    sc.text('na', 14, 52, bi('A practised: bars in the middle only', '甲的练习题：条纹只在正中间'), size=13, fill=GREY, anchor='start')
    sc.text('nb', 14, 72, bi('B practised: bars moved around too', '乙的练习题：条纹还会换位置'), size=13, fill=GREY, anchor='start')
    pics = {}
    for k, (key, name, a, b) in enumerate(TESTS):
        y = 92 + k * 52
        pics[key] = picture(sc, f'g{key}', PICS[key], 16, y, 5)
        sc.text(f'n-{key}', 66, y + 25, name, size=13, anchor='start', o=0)
        sc.text(f'a-{key}', 270, y + 25, pct(a), size=17, weight=700, o=0)
        sc.text(f'b-{key}', 356, y + 25, pct(b), size=17, weight=700, o=0)
    sc.text('unit', 200, 314, bi('Numbers: right answers out of 100', '数字：每 100 张答对几张'), size=13, fill=GREY, o=0)

    def show(key):
        return {**pics[key], f'n-{key}': {'o': 1, 'fill': YELLOW}, f'a-{key}': {'o': 1, 'fill': YELLOW},
                f'b-{key}': {'o': 1, 'fill': YELLOW}, 'unit': {'o': 1}}

    def calm(key):
        return {f'n-{key}': {'fill': WHITE}, f'a-{key}': {'fill': WHITE}, f'b-{key}': {'fill': WHITE}}

    sc.change(bi('Two small models learn to tell upright bars from flat ones. Model B also practised on moved bars.',
                 '两个小模型学着分辨竖条和横条。模型乙练习时还见过挪了位置的条纹。'),
              {'nb': {'fill': YELLOW}})
    sc.change(bi('Test 1, bars in new places. Model A gets 54 in 100 right. Model B gets all of them.',
                 '考试一：条纹换了位置。甲 100 张对 54 张，乙全对。'),
              {'nb': {'fill': GREY}, **show('mv')})
    sc.change(bi('Test 2, spoiled pictures: speckled, faded or blurred. B still does better, but is no longer perfect.',
                 '考试二：图片有噪点、变淡或模糊。乙仍然更好，但不再全对。'),
              {**calm('mv'), **show('co')})
    sc.change(bi('Test 3, every dot is changed a little, on purpose, to fool the model. B drops to 40; A gets none.',
                 '考试三：故意把每个像素点改一点来骗模型。乙掉到 40，甲一张不对。'),
              {**calm('co'), **show('n1')})
    sc.change(bi('Test 4, try many such small changes and keep any that fools it. Now both fail on every picture.',
                 '考试四：多试几种小改动，只要有一种骗过就算错。两个模型全军覆没。'),
              {**calm('n1'), **show('nm')})
    sc.change(bi('Passing one kind of test tells you little about another. Test each kind of trouble you care about.',
                 '过了一种考试，说明不了另一种。在意哪种麻烦，就专门考哪种。'),
              {**calm('nm'), 'a-nm': {'fill': RED}, 'b-nm': {'fill': RED}})
    return sc


print(json.dumps({'one-test-is-not-enough': scene().write(OUT, 'one-test-is-not-enough')}))
