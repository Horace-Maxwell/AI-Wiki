import json, sys

sys.path.insert(0, __file__.rsplit("/", 4)[0] + "/scripts")
from animkit import *

from collections import Counter

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'nlp-overview'
A, B = 'the room is good but bad'.split(), 'the room is bad but good'.split()
assert Counter(A) == Counter(B) and A != B
X = [52 + i * 58 for i in range(6)]
VOCAB = ['the', 'room', 'is', 'but', 'good', 'bad']


def scene():
    sc = Scene(bi('Same words, opposite meaning', '词一样，意思相反'), h=300)
    for r, (words, y, verdict) in enumerate(((A, 16, bi('bad review', '差评')), (B, 70, bi('good review', '好评')))):
        for i, w in enumerate(words):
            sc.rect(f'w{r}{i}', X[i] - 26, y, 52, 32, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
            sc.text(f't{r}{i}', X[i], y + 21, bi(w, {'the': '这', 'room': '房间', 'is': '是', 'but': '但是', 'good': '很好', 'bad': '很差'}[w]),
                    size=13, weight=700, o=0)
        sc.text(f'v{r}', 388, y + 46, verdict, size=13, fill=TEAL, anchor='end', weight=700, o=0)
    sc.text('h', 14, 140, bi('counts of each word', '每个词出现几次'), size=13, fill=GREY, anchor='start', o=0)
    zh = ['这', '房间', '是', '但是', '很好', '很差']
    for i, w in enumerate(VOCAB):
        sc.text(f'h{i}', X[i], 166, bi(w, zh[i]), size=13, fill=GREY, o=0)
        for r, y in enumerate((190, 216)):
            sc.text(f'c{r}{i}', X[i], y, str(Counter((A, B)[r])[w]), size=15, weight=700, o=0)
    sc.rect('same', 30, 246, 340, 36, fill='#172136', stroke=RED, sw=1.6, rx=7, o=0)
    sc.text('same-t', 200, 269, bi('the two rows of counts are identical', '两行次数完全一样'), size=14, fill=RED, weight=700, o=0)

    def row(r, c=None):
        out = {}
        for i in range(6):
            out[f'w{r}{i}'] = {'o': 1, **({'stroke': c} if c else {})}
            out[f't{r}{i}'] = {'o': 1}
        return out

    sc.change(bi('Two made-up hotel reviews. Our rule: the part after “but” decides. So one is bad and one is good.',
                 '两条虚构的房间评价。我们定的规则：“但是”后面的话说了算。所以一差一好。'),
              {**row(0, YELLOW), **row(1, YELLOW), 'v0': {'o': 1}, 'v1': {'o': 1}})
    counts = {**{f'h{i}': {'o': 1} for i in range(6)}, 'h': {'o': 1}}
    sc.change(bi('A simple program only counts words. It throws the order away. Here are the counts for the first review.',
                 '一个简单的程序只数词，把顺序丢掉了。这是第一条评价的次数。'),
              {**row(0, DIM), **row(1, DIM), **counts, **{f'c0{i}': {'o': 1, 'fill': YELLOW} for i in range(6)}})
    sc.change(bi('The second review gives exactly the same counts. To this program the two are one and the same.',
                 '第二条评价数出来一模一样。在这个程序眼里，它们就是同一条。'),
              {**{f'c0{i}': {'fill': WHITE} for i in range(6)}, **{f'c1{i}': {'o': 1, 'fill': YELLOW} for i in range(6)},
               'same': {'o': 1, 'stroke': YELLOW}, 'same-t': {'o': 1, 'fill': YELLOW}})
    fix = {**{f'c{r}{i}': {'fill': GREY} for r in (0, 1) for i in range(6)}, 'same': {'o': 0}, 'same-t': {'o': 0}}
    for r in (0, 1):
        fix.update({f'w{r}{i}': {'stroke': YELLOW if i == 5 else DIM} for i in range(6)})
    sc.change(bi('Now let the program look only at what follows “but”: “bad” in one, “good” in the other. They differ.',
                 '换个办法：只看“但是”后面的词。一条是“很差”，一条是“很好”，这下分得开了。'), fix)
    sc.change(bi('First check that what the computer sees still holds the answer. A bigger model cannot get back lost order.',
                 '先检查：给电脑看的东西里还有没有答案。顺序丢了，再大的模型也找不回来。'),
              {**{f'w{r}5': {'stroke': TEAL} for r in (0, 1)}})
    return sc


print(json.dumps({'counts-lose-the-order': scene().write(OUT, 'counts-lose-the-order')}))
