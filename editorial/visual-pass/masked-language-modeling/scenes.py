import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('masked-language-modeling')
scores = ns['scores']

p = np.array([[.45, .05], [.1, .4]])
s = scores(p)

p00 = float(p[0, 0])
c1 = float(s['conditional_first'][0, 0])
c2 = float(s['conditional_second'][0, 0])
prod_pll = float(np.exp(s['pll'][0, 0]))
prod_whole = float(np.exp(s['whole'][0, 0]))

OUT = R / 'public' / 'anim' / 'masked-language-modeling'
dims = {}


def scene_masking_changes_score():
    sc = Scene(bi('How visible word pieces change the score',
                  '留下的可见词片如何改变得分'), h=264)

    # Top two-piece word tiles [0] [0]
    sc.rect('tile-a', 128, 20, 62, 38, fill='#182338', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('tile-b', 210, 20, 62, 38, fill='#182338', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.text('txt-a', 159, 45, '0', size=16, color=WHITE, weight=700, o=0)
    sc.text('txt-b', 241, 45, '0', size=16, color=WHITE, weight=700, o=0)

    # Three horizontal bars comparing true joint, single-piece product, whole-word product
    bx, max_w = 166, 210

    def W_bar(v):
        return v * max_w

    sc.line('ref-line', bx + W_bar(p00), 84, bx + W_bar(p00), 204,
            stroke=GREY, width=1.4, dash='3 3', o=0)

    sc.text('lbl-true', 156, 108,
            bi(f'true: {p00:.2f}', f'真实概率：{p00:.2f}'),
            size=13, color=BLUE, anchor='end', weight=700, o=0)
    sc.rect('bar-true', bx, 92, W_bar(p00), 22, fill=BLUE, rx=3, o=0)

    sc.text('lbl-one', 156, 150,
            bi(f'1st guess: {c1:.2f}', f'猜第 1 片：{c1:.2f}'),
            size=13, color=PURPLE, anchor='end', weight=700, o=0)
    sc.rect('bar-one', bx, 134, 0, 22, fill=PURPLE, rx=3, o=0)

    sc.text('lbl-two', 156, 192,
            bi(f'hide 2: {prod_whole:.3f}', f'双遮乘积：{prod_whole:.3f}'),
            size=13, color=RED, anchor='end', weight=700, o=0)
    sc.rect('bar-two', bx, 176, 0, 22, fill=RED, rx=3, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 218, 364, 34, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('bt', 200, 240,
            bi('Leaving a partner piece visible makes guessing easier',
               '保留搭档词片可见会让猜测更容易、得分更高'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Unmasked word 00 with true probability 0.45
    sc.change(bi(f'In this artificial table, the two-piece word 00 has a true probability of {p00:.2f}.',
                 f'在这个人工概率表里，双词片单词 00 的真实出现概率是 {p00:.2f}。'), {
        'tile-a': {'o': 1, 'stroke': YELLOW},
        'tile-b': {'o': 1, 'stroke': YELLOW},
        'txt-a': {'o': 1, 'fill': YELLOW},
        'txt-b': {'o': 1, 'fill': YELLOW},
        'lbl-true': {'o': 1, 'fill': YELLOW},
        'bar-true': {'o': 1, 'fill': YELLOW},
        'ref-line': {'o': 1},
    })

    # Step 2: Mask piece 1 only [?] [0] -> 9/11 ≈ 0.82
    sc.change(bi(f'Hide only the first piece: seeing the second 0 gives a big clue, lifting the guess to 9/11 (about {c1:.2f}).',
                 f'只遮住第一片：看见后一片 0 提供了强线索，猜对概率升到 9/11（约 {c1:.2f}）。'), {
        'tile-b': {'stroke': BLUE}, 'txt-b': {'fill': WHITE},
        'lbl-true': {'fill': BLUE}, 'bar-true': {'fill': BLUE},
        'tile-a': {'fill': '#262038', 'stroke': YELLOW},
        'txt-a': {'text': '?', 'fill': YELLOW},
        'lbl-one': {'o': 1, 'fill': YELLOW},
        'bar-one': {'o': 1, 'width': W_bar(c1), 'fill': YELLOW},
    })

    # Step 3: Mask piece 2 only [0] [?] -> product 0.82 * 0.90 = 0.74 > 0.45
    sc.change(bi(f'Now hide only the second piece (score {fmt(c2)}): multiplying both guesses gives {prod_pll:.2f}, well above the true {p00:.2f}.',
                 f'再单遮第二片（得 {fmt(c2)}）：两次猜测相乘得 {prod_pll:.2f}，远高于真实的 {p00:.2f}。'), {
        'tile-a': {'fill': '#182338', 'stroke': BLUE},
        'txt-a': {'text': '0', 'fill': WHITE},
        'tile-b': {'fill': '#262038', 'stroke': YELLOW},
        'txt-b': {'text': '?', 'fill': YELLOW},
        'lbl-one': {'text': bi(f'hide 1: {prod_pll:.2f}', f'单遮乘积：{prod_pll:.2f}'), 'fill': YELLOW},
        'bar-one': {'width': W_bar(prod_pll), 'fill': YELLOW},
    })

    # Step 4: Mask both pieces [?] [?] -> independent product 0.275 < 0.45
    sc.change(bi(f'Hide both pieces at once: with no partner clue left, independent guesses drop the score to {prod_whole:.3f}, below {p00:.2f}.',
                 f'把两片同时遮住：没了搭档线索，独立猜测的乘积降到 {prod_whole:.3f}，低于 {p00:.2f}。'), {
        'lbl-one': {'fill': PURPLE}, 'bar-one': {'fill': PURPLE},
        'tile-a': {'fill': '#262038', 'stroke': YELLOW},
        'txt-a': {'text': '?', 'fill': YELLOW},
        'tile-b': {'stroke': YELLOW},
        'txt-b': {'fill': YELLOW},
        'lbl-two': {'o': 1, 'fill': YELLOW},
        'bar-two': {'o': 1, 'width': W_bar(prod_whole), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small artificial table (not a trained model), what remains visible changes the score—never mix masking rules.',
                 '在这个人工小表里（非训练模型），留下多少可见线索会直接改变分数，比较时不能混用遮法。'), {
        'tile-a': {'stroke': RED}, 'tile-b': {'stroke': RED},
        'txt-a': {'fill': RED}, 'txt-b': {'fill': RED},
        'lbl-two': {'fill': RED}, 'bar-two': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('masking-changes-score', scene_masking_changes_score)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
