import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('word2vec')
# The article's seven-sentence text and its skip-gram training.
text = [['blue', 'bird', 'flies'], ['red', 'bird', 'flies'], ['blue', 'fish', 'swims'], ['red', 'fish', 'swims']] + [['blue', 'bird', 'flies']] * 3
vocab = ns['vocabulary'](text)
rows = ns['examples'](vocab)
start = ns['initialize'](len(vocab['words']))
W_ = vocab['words']
OTHERS = ['red', 'fish', 'bird']


def alike(model):
    v = model['input']
    v = v / np.linalg.norm(v, axis=1)[:, None]
    return [float(v[W_.index('blue')] @ v[W_.index(o)]) for o in OTHERS]


s0 = alike(start)
s1 = alike(ns['train'](start, rows, steps=20)[0])
s2 = alike(ns['train'](start, rows, steps=60)[0])
assert s2[0] > 0.9 and s2[1] < 0 and s2[2] < -0.9

OUT = R / 'public' / 'anim' / 'word2vec'
ZH = {'red': '红', 'fish': '鱼', 'bird': '鸟'}


def X(v):
    return 210 + 140 * v


def scene():
    sc = Scene(bi('Words learn from the company they keep', '词从它的“邻居”里学到意思'), h=324)
    sc.text('s1', 200, 26, bi('“blue bird flies”  “red bird flies”', '“蓝 鸟 飞”  “红 鸟 飞”'), size=15, weight=700, o=0)
    sc.text('s2', 200, 52, bi('“blue fish swims”  “red fish swims”', '“蓝 鱼 游”  “红 鱼 游”'), size=15, weight=700, o=0)
    sc.text('h', 200, 94, bi('how alike is each word to “blue”?', '各个词和“蓝”有多相似？'), size=13, fill=GREY, o=0)
    sc.text('lo', X(-1), 120, bi('opposite', '相反'), size=13, fill=GREY, o=0)
    sc.text('hi', X(1), 120, bi('alike', '相似'), size=13, fill=GREY, o=0)
    for k, o in enumerate(OTHERS):
        y = 154 + k * 56
        sc.line(f'ln-{k}', X(-1), y, X(1), y, stroke=DIM, width=3, o=0)
        sc.text(f'w-{k}', 34, y + 5, bi(o, ZH[o]), size=15, weight=700, o=0)
        sc.circle(f'd-{k}', X(s0[k]), y, 9, fill=BLUE, o=0)
        sc.text(f'v-{k}', X(s0[k]), y - 16, f'{s0[k]:+.2f}', size=13, weight=700, o=0)
    sc.text('steps', 200, 310, bi('', ''), size=14, weight=700, o=0)

    def place(vals, label, hot=(0, 1, 2)):
        u = {}
        for k, v in enumerate(vals):
            u[f'd-{k}'] = {'o': 1, 'cx': X(v), 'fill': YELLOW if k in hot else BLUE}
            u[f'v-{k}'] = {'o': 1, 'x': X(v), 'text': f'{v:+.2f}', 'fill': YELLOW if k in hot else WHITE}
        u['steps'] = {'o': 1, 'text': label}
        return u

    sc.change(bi('A tiny made-up text. “blue” and “red” show up next to the same words: bird and fish.',
                 '一段虚构的小文本。“蓝”和“红”旁边出现的是同样的词：鸟和鱼。'),
              {'s1': {'o': 1, 'fill': YELLOW}, 's2': {'o': 1, 'fill': YELLOW}})
    s = place(s0, bi('before training: random', '训练前：随机'), ())
    s.update({'s1': {'fill': WHITE}, 's2': {'fill': WHITE}, 'h': {'o': 1, 'fill': YELLOW}, 'lo': {'o': 1}, 'hi': {'o': 1}})
    s.update({f'ln-{k}': {'o': 1} for k in range(3)})
    s.update({f'w-{k}': {'o': 1, 'fill': YELLOW} for k in range(3)})
    sc.change(bi('Word2vec gives every word a list of numbers. At first they are random, so likeness means nothing.',
                 'Word2vec 给每个词一串数。起初是随机的，相似度毫无意义。'), s)
    s = place(s1, bi('after 20 rounds of guessing neighbours', '练习猜邻居 20 轮后'))
    s.update({'h': {'fill': GREY}, **{f'w-{k}': {'fill': WHITE} for k in range(3)}})
    sc.change(bi('It practises guessing which words stand next to each word, and nudges the numbers after each round.',
                 '它练习猜每个词旁边会出现什么词，每轮都把那串数微调一下。'), s)
    sc.change(bi(f'After 60 rounds, “red” has moved close to “blue”: {s2[0]:.2f} on a scale where 1 is a perfect match.',
                 f'练 60 轮后，“红”靠近了“蓝”：{s2[0]:.2f}，满分 1 表示方向一样。'),
              place(s2, bi('after 60 rounds', '练 60 轮后'), (0,)))
    sc.change(bi('“bird” went the other way. It sits next to “blue” in sentences, but it plays a different role.',
                 '“鸟”则去了另一头。它在句子里挨着“蓝”，但扮演的角色不同。'), place(s2, bi('after 60 rounds', '练 60 轮后'), (2,)))
    s = place(s2, bi('same neighbours → similar numbers', '邻居相同 → 数字相近'), (0,))
    s['steps']['fill'] = TEAL
    s['d-0']['fill'] = TEAL
    s['v-0']['fill'] = YELLOW
    sc.change(bi('In this tiny text, words used in the same surroundings end up with similar numbers.',
                 '在这个小文本里，用在相同上下文的词，得到了相近的数。'), s)
    return sc


name = json.loads((Path(__file__).parent / 'placement.json').read_text())[0]['name']
print(json.dumps({name: scene().write(OUT, name)}))
