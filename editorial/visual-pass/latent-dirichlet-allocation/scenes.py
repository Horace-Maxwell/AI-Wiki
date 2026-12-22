import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'latent-dirichlet-allocation'
import numpy as np

ns = article_ns('latent-dirichlet-allocation')
d = ns['demo']()
docs, vocab = d['documents'], d['vocabulary']
assert docs == [[0, 0, 1], [2, 2, 3], [0, 2]] and vocab == ['apple', 'pear', 'orbit', 'rocket']
words = [w for doc in docs for w in doc]
start = np.random.default_rng(9).integers(2, size=len(words)).tolist()


def state(sweeps):
    return ns['sample'](docs, 2, 4, eta=.25, sweeps=sweeps, burn=0, thin=1)['last_assignment']


one, later = list(state(1)), list(state(24))
assert later == [0, 0, 0, 1, 1, 1, 0, 1]
ZH = {'apple': '苹果', 'pear': '梨', 'orbit': '轨道', 'rocket': '火箭'}
COL = [BLUE, PURPLE]
TAG = ['1', '2']
PAGE_Y = [54, 122, 190]
XS = [116, 204, 292]


def scene():
    sc = Scene(bi('Finding topics nobody labelled', '没人标注，也能分出话题'), h=300)
    slots = []
    for p, doc in enumerate(docs):
        y = PAGE_Y[p]
        sc.text(f'h{p}', 14, y + 6, bi(f'page {p + 1}', f'文章{p + 1}'), size=13, fill=GREY, anchor='start')
        for j, w in enumerate(doc):
            k = len(slots)
            slots.append((p, w))
            x = XS[j]
            sc.rect(f'c{k}', x - 40, y - 16, 80, 46, fill='#172136', stroke=DIM, sw=2, rx=8)
            sc.text(f'w{k}', x, y + 3, bi(vocab[w], ZH[vocab[w]]), size=14, weight=700)
            sc.text(f't{k}', x, y + 23, '', size=13, o=0)
    sc.text('cur', 200, 250, bi('topic guesses', '话题猜测'), size=14, fill=GREY, o=0)
    sc.text('end', 200, 284, bi('The method is called LDA.', '这种方法叫 LDA。'), size=13, fill=YELLOW, o=0)

    def tag(z, hot=()):
        out = {}
        for k in range(len(slots)):
            out[f't{k}'] = {'o': 1, 'text': bi(f'topic {TAG[z[k]]}', f'话题{TAG[z[k]]}'), 'fill': COL[z[k]]}
            out[f'c{k}'] = {'stroke': YELLOW if k in hot else COL[z[k]]}
        return out

    sc.change(bi('Three tiny made-up pages. Nobody has said what any of them is about.',
                 '三篇虚构的小文章，没人告诉程序它们在讲什么。'),
              {f'c{k}': {'stroke': YELLOW} for k in range(8)})
    sc.change(bi('We ask for two topics. First, every word gets topic 1 or 2 purely at random.',
                 '我们要求分成两个话题。先给每个词随便抽一个：话题1或话题2。'),
              {**tag(start), 'cur': {'o': 1, 'text': bi('start: random', '开始：随机'), 'fill': YELLOW}})
    sc.change(bi('Now redraw one word’s topic at a time, favouring topics common on its page and common for that word.',
                 '然后一次重抽一个词：本页里多的话题、常配这个词的话题，更容易被抽中。'),
              {**tag(one, [k for k in range(8) if one[k] != start[k]]), 'cur': {'text': bi('after 1 round (changed: yellow)', '重抽 1 轮后（黄框为改动）'), 'fill': YELLOW}})
    sc.change(bi('After many rounds in this run, fruit words mostly share one topic and space words the other.',
                 '重抽很多轮后，这次运行里水果词归到一个话题，太空词归到另一个。'),
              {**tag(later, range(8)), 'cur': {'text': bi('after 24 rounds', '重抽 24 轮后'), 'fill': YELLOW}})
    sc.change(bi('Page 3 mentions both an apple and an orbit, so here it is a mix of the two topics.',
                 '文章3既提到苹果又提到轨道，所以在这里它是两个话题的混合。'),
              {**tag(later, [6, 7]), 'cur': {'fill': GREY}, 'h2': {'fill': YELLOW}})
    sc.change(bi('A page mixes topics, and a topic favours certain words. The names “fruit” and “space” are ours.',
                 '一篇文章可以混合几个话题，一个话题偏爱某些词。“水果”“太空”是人起的名字。'),
              {**tag(later), 'h2': {'fill': GREY}, 'end': {'o': 1}})
    return sc


print(json.dumps({'sorting-words-into-topics': scene().write(OUT, 'sorting-words-into-topics')}))
