import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('machine-translation')
# the article's invented training pairs (source 1 = apple, 2 = pear; target 0 = 苹果, 1 = 梨)
pairs = [([1], [0]), ([1, 1], [0, 0]), ([2], [1]), ([2, 2], [1, 1]), ([1, 2], [0, 1])]
initial = ns['np'].full((3, 2), .5)
tables = {k: ns['fit'](pairs, initial, k)[0] for k in (0, 1, 3, 40)}
pct = {k: (round(100 * float(t[1][0])), round(100 * float(t[2][1]))) for k, t in tables.items()}
# who gets the credit for 苹果 in the mixed sentence, after 40 rounds: nothing, apple, pear
share = [round(100 * float(x)) for x in ns['posterior']([1, 2], [0, 1], tables[40])[0][0]]
assert pct[0] == (50, 50) and pct[1][0] > 50 and pct[40][0] > 95

OUT = R / 'public' / 'anim' / 'machine-translation'
NAME = 'learning-which-word'
BX, BW = 92, 232


def scene():
    sc = Scene(bi('How a program learns what a word means', '程序怎样学会哪个词对哪个词'), h=300)
    chips = [('apple', '苹果'), ('apple apple', '苹果 苹果'), ('pear', '梨'), ('pear pear', '梨 梨'), ('apple pear', '苹果 梨')]
    spots = [(14, 8), (138, 8), (262, 8), (76, 66), (200, 66)]
    for i, ((e, z), (x, y)) in enumerate(zip(chips, spots)):
        sc.rect(f'c{i}', x, y, 118, 46, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)
        sc.text(f'ce{i}', x + 59, y + 19, bi(e, f'“{e}”'), size=13, fill=WHITE, weight=700, o=0)
        sc.text(f'cz{i}', x + 59, y + 38, z, size=13, fill=GREY, o=0)
    sc.text('hz', BX, 140, '苹果', size=14, fill=TEAL, weight=700, anchor='start', o=0)
    sc.text('hl', BX + BW, 140, '梨', size=14, fill=BLUE, weight=700, anchor='end', o=0)
    for k, (word, y) in enumerate((('apple', 150), ('pear', 196))):
        sc.text(f'w{k}', 18, y + 19, bi(word, f'“{word}”'), size=14, fill=WHITE, weight=700, anchor='start', o=0)
        sc.rect(f'l{k}', BX, y, BW / 2, 28, fill=TEAL, rx=0, o=0)
        sc.rect(f'r{k}', BX + BW / 2, y, BW / 2, 28, fill=BLUE, rx=0, o=0)
        sc.text(f'p{k}', 384, y + 19, '50%', size=14, fill=WHITE, weight=700, anchor='end', o=0)
    sc.text('note', 200, 258, bi('bar: how likely each translation is', '长条：两种译法各有多大可能'),
            size=13, fill=GREY, o=0)
    sc.text('credit', 200, 284, bi(f'苹果 came from: apple {share[1]}%, pear {share[2]}%, blank word {share[0]}%',
                                   f'苹果来自：apple {share[1]}%，pear {share[2]}%，占位空词 {share[0]}%'),
            size=13, fill=YELLOW, weight=700, o=0)

    def bars(k):
        a, p = pct[k]
        return {'l0': {'width': BW * a / 100}, 'r0': {'x': BX + BW * a / 100, 'width': BW * (100 - a) / 100},
                'l1': {'width': BW * (100 - p) / 100}, 'r1': {'x': BX + BW * (100 - p) / 100, 'width': BW * p / 100},
                'p0': {'text': f'{a}%', 'fill': YELLOW}, 'p1': {'text': f'{p}%', 'fill': YELLOW}}

    allchips = {f'{k}{i}': {'o': 1} for i in range(5) for k in ('c', 'ce', 'cz')}
    sc.change(bi('A made-up lesson: five English phrases with Chinese ones. Nobody says which word goes with which.',
                 '虚构例子：五组英文和中文短语。没有人告诉程序哪个词对应哪个词。'),
              {**allchips, **{f'c{i}': {'o': 1, 'stroke': YELLOW} for i in range(5)}})
    start = {f'c{i}': {'stroke': DIM} for i in range(5)}
    start.update({k: {'o': 1} for k in ('hz', 'hl', 'w0', 'w1', 'l0', 'l1', 'r0', 'r1', 'note')})
    start.update({f'p{k}': {'o': 1, 'fill': YELLOW} for k in (0, 1)})
    sc.change(bi('At first the program knows nothing: for “apple”, 苹果 and 梨 are equally likely. Same for “pear”.',
                 '开始时程序一无所知：apple 译成苹果还是梨，可能性一样大。pear 也是。'), start)
    lit = {f'c{i}': {'stroke': YELLOW} for i in (0, 1, 4)}
    sc.change(bi(f'It counts which words share a phrase. “apple” mostly meets 苹果, so that share grows to {pct[1][0]}%.',
                 f'它数哪些词出现在同一组里。apple 多半和苹果在一起，苹果这份涨到 {pct[1][0]}%。'), {**lit, **bars(1)})
    sc.change(bi(f'It counts again, trusting its new guesses more than before. After 3 rounds: {pct[3][0]}%.',
                 f'它再数一遍，这次参考上一轮的猜测。三轮之后：{pct[3][0]}%。'),
              {**{f'c{i}': {'stroke': DIM} for i in (0, 1, 4)}, **bars(3)})
    sc.change(bi(f'After 40 rounds, look at the mixed phrase: its 苹果 is mostly put down to “apple”, the rest to a blank filler word.',
                 f'四十轮后再看混合的那一组：其中的苹果大多记给 apple，其余记给占位空词。'),
              {**bars(40), 'c4': {'stroke': YELLOW}, 'credit': {'o': 1}})
    sc.change(bi('So in this small example, words that keep turning up together get matched. No dictionary was given.',
                 '所以在这个小例子里，总是一起出现的词被配成一对，全程没给过词典。'),
              {'c4': {'stroke': DIM}, 'credit': {'fill': WHITE}, 'p0': {'fill': TEAL}, 'p1': {'fill': BLUE}})
    return sc


print(json.dumps({NAME: scene().write(OUT, NAME)}))
