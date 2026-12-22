import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
import math
ns = article_ns('tokenizer-unigram')
P = ns['demo']()['probabilities']
Q = {'a': .45, 'b': .45, 'ab': .10}                 # the article's second set of chances
WAYS = [('ab', 'ab'), ('ab', 'a', 'b'), ('a', 'b', 'ab'), ('a', 'b', 'a', 'b')]
found = {tuple(w) for w in WAYS}
assert all(''.join(w) == 'abab' for w in found) and len(found) == 4
score = lambda p, w: math.prod(p[x] for x in w)
assert math.isclose(sum(score(P, w) for w in WAYS), ns['forward_backward']('abab', P)[1][-1])
assert ns['viterbi']('abab', P)[1] == WAYS[0] and ns['viterbi']('abab', Q)[1] == WAYS[3]
OUT = R / 'public' / 'anim' / 'tokenizer-unigram'
now = [score(P, w) for w in WAYS]
then = [score(Q, w) for w in WAYS]
f = lambda v: f'{v:.3f}'.rstrip('0')

sc = Scene(bi('Choosing where to cut a word', '一个词该从哪里切开'), h=318)
sc.text('wl', 70, 30, bi('word:', '词：'), size=14, fill=GREY, o=0)
sc.text('w', 140, 31, bi('“abab”', '「abab」'), size=20, weight=700, o=0)
sc.text('pl', 16, 66, bi('pieces and their chances', '小块和它们的概率'), size=13, fill=GREY, anchor='start', o=0)
for k, piece in enumerate(['a', 'b', 'ab']):
    x = 16 + k * 124
    sc.rect(f'pc{k}', x, 74, 112, 34, fill=CARD, stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text(f'pn{k}', x + 30, 96, piece, size=16, weight=700, o=0)
    sc.text(f'pv{k}', x + 80, 96, f(P[piece]), size=15, fill=BLUE, weight=700, o=0)
for i, way in enumerate(WAYS):
    y = 124 + i * 46
    sc.rect(f'r{i}', 10, y, 380, 40, fill=CARD, stroke=DIM, sw=1.2, rx=8, o=0)
    x = 18
    for j, piece in enumerate(way):
        wd = 26 * len(piece)
        sc.rect(f'b{i}-{j}', x, y + 7, wd, 26, fill='#2a3756', stroke=None, rx=5, o=0)
        sc.text(f't{i}-{j}', x + wd / 2, y + 25, piece, size=15, weight=700, o=0)
        x += wd + 6
    sc.text(f'm{i}', 380, y + 26, '', size=13, anchor='end', o=0)
prod = lambda p, w: ' × '.join(f(p[x]) for x in w) + ' = ' + f'{score(p, w):.3f}'
pieces = {f'{k}{i}': {'o': 1} for k in ('pc', 'pn', 'pv') for i in range(3)}
sc.change(bi('A made-up list of just three pieces, each with a chance. How should “abab” be cut into pieces?',
             '虚构的清单里只有三个小块，各带一个概率。“abab”该怎么切？'),
          {**pieces, 'wl': {'o': 1}, 'w': {'o': 1, 'fill': YELLOW}, 'pl': {'o': 1}})
s = {'w': {'fill': WHITE}}
for i, way in enumerate(WAYS):
    s[f'r{i}'] = {'o': 1}
    for j in range(len(way)):
        s[f'b{i}-{j}'] = {'o': 1, 'fill': YELLOW}
        s[f't{i}-{j}'] = {'o': 1, 'fill': '#0f1626'}
sc.change(bi('There are four ways to build the word from these pieces.', '用这些小块拼出这个词，一共有四种切法。'), s)
s = {}
for i, way in enumerate(WAYS):
    s[f'm{i}'] = {'o': 1, 'text': prod(P, way), 'fill': YELLOW}
    for j in range(len(way)):
        s[f'b{i}-{j}'] = {'fill': '#2a3756'}
        s[f't{i}-{j}'] = {'fill': WHITE}
sc.change(bi('Score each way by multiplying the chances of its pieces.', '把每种切法里各块的概率乘起来，就是它的得分。'), s)
s = {f'm{i}': {'fill': WHITE} for i in range(4)}
s.update({'r0': {'stroke': YELLOW}, 'm0': {'fill': YELLOW}})
sc.change(bi('The highest score wins: two copies of “ab”. Multiplying more numbers below one tends to give less.',
             '得分最高的胜出：切成两个“ab”。小于一的数乘得越多，往往越小。'), s)
s = {f'pv{k}': {'text': f(Q[p]), 'fill': YELLOW} for k, p in enumerate(['a', 'b', 'ab'])}
for i, way in enumerate(WAYS):
    s[f'm{i}'] = {'text': prod(Q, way), 'fill': WHITE}
s.update({'r0': {'stroke': DIM}, 'r3': {'stroke': YELLOW}, 'm3': {'text': prod(Q, WAYS[3]), 'fill': YELLOW}})
sc.change(bi('Now change the chances so single letters are common. The winner becomes four single letters.',
             '把概率改成单个字母很常见，赢家就变成了四个单字母。'), s)
s = {f'pv{k}': {'fill': BLUE} for k in range(3)}
s.update({'r3': {'stroke': TEAL}, 'm3': {'fill': TEAL}})
sc.change(bi('So the longest piece does not automatically win. The learned chances decide where to cut.',
             '所以并不是块越长就一定赢。从哪里切，由学到的概率决定。'), s)
print(json.dumps({'four-ways-to-cut-a-word': sc.write(OUT, 'four-ways-to-cut-a-word')}))
