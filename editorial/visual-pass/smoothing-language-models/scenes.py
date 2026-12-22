import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
ns = article_ns('smoothing-language-models')
train = ns['demo']()['training']
model = ns['fit'](train)
p = lambda m: ns['probabilities'](model, 'old', m)
mle, kn = p('mle'), p('kneser-ney')
words = ['route', 'bridge', 'quay']
assert mle['quay'] == 0 and mle['route'] == mle['bridge'] == ns['Fraction'](1, 2)
cut = {w: max(mle[w] * 2 - ns['Fraction'](1, 2), 0) / 2 for w in words}   # half a count off each seen pair
pot = 1 - sum(cut.values())
assert pot == ns['Fraction'](1, 2) and kn['route'] > cut['route'] and kn['quay'] > 0
rest = 1 - sum(kn[w] for w in words)
times = model['unigram']['quay']
kinds = model['predecessor_types']
assert times == 8 and kinds['quay'] == 1 and kinds['route'] == 3
OUT = R / 'public' / 'anim' / 'smoothing-language-models'
pct = lambda v: f'{float(v):.0%}'
W0, L = 190, 96

sc = Scene(bi('Which word comes after “old”?', '“old”后面会接哪个词？'), h=312)
sc.text('head', 200, 24, bi('share of the chance, after “old”', '“old”后面各词分到的机会'), size=13, fill=GREY, o=0)
for k, w in enumerate(words + ['other']):
    y = 40 + k * 44
    name = bi('all other words', '其他所有词') if w == 'other' else bi(w, ['route（路线）', 'bridge（桥）', 'quay（码头）'][k] if k < 3 else w)
    sc.text(f'n{k}', 12, y + 19, name, size=13, anchor='start', o=0)
    sc.rect(f't{k}', L + 20, y, W0, 28, fill=CARD, stroke=DIM, sw=1.1, rx=5, o=0)
    sc.rect(f'b{k}', L + 20, y, 1, 28, fill=BLUE, stroke=None, rx=5, o=0)
    sc.text(f'v{k}', L + 28 + W0, y + 19, '0%', size=14, anchor='start', weight=700, o=0)
sc.rect('pot', 116, 222, 190, 30, fill=CARD, stroke=YELLOW, sw=1.6, rx=15, o=0)
sc.text('pott', 211, 242, '', size=14, fill=YELLOW, weight=700, o=0)
sc.text('why', 200, 278, '', size=13, o=0)
sc.text('why2', 200, 298, '', size=13, o=0)
bar = lambda k, v, c=BLUE: {f'b{k}': {'o': 1, 'width': max(1, W0 * float(v)), 'fill': c}, f'v{k}': {'o': 1, 'text': pct(v), 'fill': c if c != BLUE else WHITE}}

s = {'head': {'o': 1}}
for k in range(3):
    s.update({f'n{k}': {'o': 1}, f't{k}': {'o': 1}, **bar(k, mle[words[k]])})
s.update(bar(0, mle['route'], YELLOW)); s.update(bar(1, mle['bridge'], YELLOW))
sc.change(bi('In a tiny made-up text, “old” was followed once by “route” and once by “bridge”. So each gets half.',
             '一小段虚构文本里，“old”后面接过一次 route、一次 bridge，于是两者各得一半。'), s)
sc.change(bi('“old quay” never appeared, so “quay” gets nothing: the model calls that phrase impossible.',
             '“old quay”从没出现过，quay 一点机会都分不到：模型认定这个说法不可能。'),
          {**bar(0, mle['route']), **bar(1, mle['bridge']), 'n2': {'fill': YELLOW}, 't2': {'stroke': YELLOW}, **bar(2, 0, YELLOW)})
sc.change(bi('Fix: shave half a count off each pair that was seen, and put what was shaved into a shared pot.',
             '办法：从每个见过的搭配上削掉半次，削下来的机会放进一个公共的罐子。'),
          {**bar(0, cut['route'], YELLOW), **bar(1, cut['bridge'], YELLOW), 'n2': {'fill': WHITE}, 't2': {'stroke': DIM}, **bar(2, 0),
           'pot': {'o': 1}, 'pott': {'o': 1, 'text': bi(f'pot: {pct(pot)}', f'罐子：{pct(pot)}')}})
s = {**bar(0, kn['route'], YELLOW), **bar(1, kn['bridge']), **bar(2, kn['quay'], YELLOW), 'n3': {'o': 1}, 't3': {'o': 1}, **bar(3, rest),
     'pot': {'stroke': DIM}, 'pott': {'text': bi('pot: handed out', '罐子：分完了'), 'fill': GREY},
     'why': {'o': 1, 'text': bi(f'“route” has followed {kinds["route"]} different words', f'route 接在 {kinds["route"]} 个不同的词后面过')},
     'why2': {'o': 1, 'text': bi(f'“quay” has followed just {kinds["quay"]}', f'quay 只接在 {kinds["quay"]} 个词后面过')}}
sc.change(bi('Share the pot out. A word that has followed many different words gets a bigger part of it.',
             '再把罐子分出去。接在越多种词后面过的词，分到的越多。'), s)
sc.change(bi(f'“quay” was seen {times} times, but only after “harbor”, so it gets a small share. Still, no longer zero.',
             f'quay 虽出现过 {times} 次，却只跟在 harbor 后面，所以只分到一点，但不再是零。'),
          {**bar(0, kn['route']), **bar(2, kn['quay'], YELLOW), 'why': {'fill': GREY}, 'why2': {'fill': YELLOW}})
sc.change(bi('That is smoothing: take a little from what was seen and save it for what has not been seen yet.',
             '这就是平滑：从见过的搭配里匀出一点，留给还没见过的。'),
          {**bar(2, kn['quay'], TEAL), 'why2': {'fill': WHITE}})
print(json.dumps({'sharing-chance-with-unseen-words': sc.write(OUT, 'sharing-chance-with-unseen-words')}))
