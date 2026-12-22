import json, sys

sys.path.insert(0, __file__.rsplit("/", 4)[0] + "/scripts")
from animkit import *

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'part-of-speech'
ns = article_ns('part-of-speech')
d = ns['demo']()
rows = d['training']
fish = [t for r in rows for w, t in r if w == 'fish']
nouns, verbs = fish.count('NOUN'), fish.count('VERB')


def after(prev):
    got = [r[i + 1][1] for r in rows for i in range(len(r) - 1) if r[i][0] == prev]
    return got


assert (nouns, verbs) == (3, 2) and after('they') == ['VERB'] * 3 and after('a') == ['NOUN'] * 2
model = ns['fit'](rows)
assert ns['decode'](model, ['they', 'fish'])['tags'] == ['PRON', 'VERB']
assert ns['decode'](model, ['a', 'fish'])['tags'] == ['DET', 'NOUN']


def scene():
    sc = Scene(bi('The word before changes the label', '前一个词，改变标签'), h=300)
    sc.rect('count', 40, 14, 320, 76, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('c-h', 200, 36, bi('“fish” in the example sentences', '例句里的 “fish”'), size=13, fill=GREY, o=0)
    sc.text('c-n', 120, 68, bi(f'thing: {nouns} times', f'名词：{nouns} 次'), size=15, weight=700, o=0)
    sc.text('c-v', 280, 68, bi(f'action: {verbs} times', f'动词：{verbs} 次'), size=15, weight=700, o=0)
    for k, y, first, zh in (('a', 122, 'they', '他们'), ('b', 206, 'a', '一条')):
        sc.rect(f'{k}1', 40, y, 120, 40, fill='#172136', stroke=DIM, sw=1.5, rx=8, o=0)
        sc.rect(f'{k}2', 240, y, 120, 40, fill='#172136', stroke=DIM, sw=1.5, rx=8, o=0)
        sc.text(f'{k}1-w', 100, y + 26, bi(first, zh), size=16, weight=700, o=0)
        sc.text(f'{k}2-w', 300, y + 26, bi('fish', '鱼 / 捕鱼'), size=16, weight=700, o=0)
        sc.arrow(f'{k}-r', 164, y + 20, 236, y + 20, o=0)
        sc.text(f'{k}1-t', 100, y + 60, ' ', size=13, weight=700, o=0)
        sc.text(f'{k}2-t', 300, y + 60, ' ', size=13, weight=700, o=0)

    def line(k, c=DIM):
        return {f'{k}1': {'o': 1, 'stroke': c}, f'{k}2': {'o': 1, 'stroke': c}, f'{k}1-w': {'o': 1}, f'{k}2-w': {'o': 1}}

    tag = lambda i, t, c=YELLOW: {i: {'o': 1, 'text': t, 'fill': c}}
    sc.change(bi('A few made-up sentences teach the computer. “fish” is mostly a thing there, sometimes an action.',
                 '电脑从几个虚构的句子里学习。里面的“fish”多半指东西（鱼），有时指动作（捕鱼）。'),
              {'count': {'o': 1, 'stroke': YELLOW}, 'c-h': {'o': 1}, 'c-n': {'o': 1, 'fill': YELLOW}, 'c-v': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('The simplest rule always picks the more common label. In “they fish” it says thing. That is wrong.',
                 '最简单的办法是总选常见的那个。在“他们捕鱼”里，它说是名词，这就错了。'),
              {'count': {'stroke': DIM}, 'c-v': {'fill': WHITE}, **line('a', YELLOW), 'a-r': {'o': 1},
               **tag('a2-t', bi('thing?  ✕', '名词？✕'), RED)})
    sc.change(bi('Look at the word before. “they” points to a person, and after “they” the examples always had an action.',
                 '看看前一个词。“他们”指人，例句里“他们”后面跟的总是动作。'),
              {'c-n': {'fill': WHITE}, 'a2': {'stroke': DIM}, **tag('a1-t', bi('stands for people', '代词'))})
    sc.change(bi('So the model weighs both clues, the word and what came before, and now labels “fish” an action.',
                 '模型把两条线索一起掂量：词本身，还有前面是什么。这次把“fish”标成了动作。'),
              {'a1': {'stroke': DIM}, 'a1-t': {'fill': WHITE}, 'a2': {'stroke': TEAL}, **tag('a2-t', bi('action  ✓', '动词 ✓'))})
    sc.change(bi('Same word after “a”: in the examples a thing followed, so here “fish” is labelled a thing.',
                 '同一个词放在“一条”后面：例句里跟的是东西，所以这里标成名词。'),
              {'a2-t': {'fill': TEAL}, **line('b', YELLOW), 'b-r': {'o': 1},
               **tag('b1-t', bi('word like “a”', '限定词'), WHITE), **tag('b2-t', bi('thing  ✓', '名词 ✓'))})
    sc.change(bi('A word’s label depends on its sentence. The model’s answer is still a guess, learned from its examples.',
                 '一个词贴什么标签，要看它在哪句话里。模型给的仍是猜测，是从例句学来的。'),
              {'b1': {'stroke': DIM}, 'b2': {'stroke': TEAL}, 'b2-t': {'fill': TEAL}})
    return sc


print(json.dumps({'the-word-before': scene().write(OUT, 'the-word-before')}))
