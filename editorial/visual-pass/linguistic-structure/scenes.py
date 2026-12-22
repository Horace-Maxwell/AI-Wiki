import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'linguistic-structure'
ns = article_ns('linguistic-structure')
words, trees = ns['examples']()
assert words == ['Maya', 'photographed', 'the', 'scientist', 'with', 'the', 'drone']
spans = {k: {(a, b) for _, a, b in ns['tree_info'](t, words)['spans_half_open']} for k, t in trees.items()}
assert (2, 4) in spans['verb_attachment'] and (4, 7) in spans['verb_attachment'] and (2, 7) not in spans['verb_attachment']
assert (2, 7) in spans['noun_attachment']
ZH = ['玛雅', '拍摄了', '那位', '科学家', '带着', '那架', '无人机']
CX = [30, 100, 160, 207, 259, 297, 342]
HALF = [20, 45, 13, 29, 17, 13, 22]


def bracket(a, b, y):
    x0, x1 = CX[a] - HALF[a], CX[b - 1] + HALF[b - 1]
    return f'M{x0} {y - 8} L{x0} {y} L{x1} {y} L{x1} {y - 8}'


def scene():
    sc = Scene(bi('Which words stick together?', '哪些词抱成一团？'), h=292)
    for i, w in enumerate(words):
        sc.text(f'w{i}', CX[i], 40, bi(w, ZH[i]), size=13, weight=700)
    sc.path('g1', bracket(2, 4, 62), stroke=GREY, o=0)
    sc.path('g2', bracket(4, 7, 62), stroke=GREY, o=0)
    sc.path('big', bracket(2, 4, 62), stroke=YELLOW, width=3, o=0)
    sc.text('say', 200, 136, '', size=15, weight=700, o=0)
    sc.text('who', 200, 170, '', size=14, o=0)
    sc.rect('drone', 0, 184, 76, 22, fill=YELLOW, rx=7, o=0)
    sc.text('dl', 200, 200, bi('drone', '无人机'), size=13, fill=BG, weight=700, o=0)
    sc.rect('n1', 24, 214, 130, 36, fill='#172136', stroke=BLUE, sw=1.4, rx=8, o=0)
    sc.text('n1t', 89, 237, bi('Maya', '玛雅'), size=14, o=0)
    sc.rect('n2', 246, 214, 130, 36, fill='#172136', stroke=BLUE, sw=1.4, rx=8, o=0)
    sc.text('n2t', 311, 237, bi('the scientist', '科学家'), size=14, o=0)
    sc.els[[e['id'] for e in sc.els].index('drone')]['a'].update(x=162)
    sc.text('end', 200, 280, bi('Same words, two groupings, two meanings.', '词一样，分组不同，意思就不同。'), size=13, fill=YELLOW, o=0)

    sc.change(bi('Read this sentence. It sounds simple, but who has the drone?',
                 '读一读这句话，看着简单：无人机到底在谁手里？'),
              {**{f'w{i}': {'fill': YELLOW} for i in (4, 5, 6)}, 'drone': {'o': 1}, 'dl': {'o': 1}, 'n1': {'o': 1}, 'n1t': {'o': 1},
               'n2': {'o': 1}, 'n2t': {'o': 1}})
    sc.change(bi('Some words clearly form small groups: “the scientist” and “with the drone”.',
                 '有些词明显抱成小团：“那位科学家”，还有“带着那架无人机”。'),
              {**{f'w{i}': {'fill': WHITE} for i in (4, 5, 6)}, 'g1': {'o': 1, 'stroke': YELLOW}, 'g2': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi('Reading 1: “with the drone” stays separate and tells how she took the photo. Maya holds the drone.',
                 '读法一：“带着那架无人机”单独成团，说明怎么拍的。无人机在玛雅手里。'),
              {'g1': {'stroke': GREY}, 'w1': {'fill': YELLOW}, 'say': {'o': 1, 'text': bi('photographed … using the drone', '用无人机来拍摄')},
               'drone': {'x': 51, 'o': 1}, 'dl': {'x': 89}, 'n1': {'stroke': YELLOW}})
    sc.change(bi('Reading 2: it joins “the scientist” in one bigger group. Now the scientist has the drone.',
                 '读法二：它和“那位科学家”并成一个大团。无人机就到了科学家身边。'),
              {'w1': {'fill': WHITE}, 'g2': {'stroke': GREY}, 'big': {'o': 1, 'd': bracket(2, 7, 92)},
               'say': {'text': bi('the scientist who has the drone', '带着无人机的那位科学家')},
               'drone': {'x': 273}, 'dl': {'x': 311}, 'n1': {'stroke': BLUE}, 'n2': {'stroke': YELLOW}})
    sc.change(bi('A diagram of the groups records which reading is meant. The words alone do not settle it.',
                 '把分组画出来，才能写明是哪种读法。光看词语本身定不下来。'),
              {'big': {'stroke': GREY}, 'n2': {'stroke': BLUE}, 'end': {'o': 1}})
    return sc


print(json.dumps({'two-groupings': scene().write(OUT, 'two-groupings')}))
