import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'segment-anything'
SKIN, SHIRT, ARM, PANTS = '#d9b08c', '#7b5fc0', '#8d72d1', '#4a5a7a'
SLEEVE_PT = (164, 116)


def scene():
    sc = Scene(bi('One click: which thing do you mean?', '点一下：你指的是哪一个？'), h=304)
    sc.circle('head', 200, 56, 24, fill=SKIN, o=0)
    sc.rect('shirt', 180, 86, 40, 82, fill=SHIRT, rx=6, o=0)
    sc.path('larm', 'M 186 94 L 158 126 L 146 162', stroke=ARM, width=17, o=0)
    sc.path('rarm', 'M 214 94 L 242 126 L 254 162', stroke=ARM, width=17, o=0)
    sc.path('legs', 'M 191 174 L 184 236 M 209 174 L 216 236', stroke=PANTS, width=18, o=0)
    sc.circle('click', SLEEVE_PT[0], SLEEVE_PT[1], 8, fill=WHITE, stroke=BG, sw=3, o=0)
    sc.circle('click2', 200, 214, 0, fill=WHITE, o=0)
    names = [bi('1. the sleeve', '1. 袖子'), bi('2. the shirt', '2. 上衣'), bi('3. whole person', '3. 整个人')]
    for i, n in enumerate(names):
        sc.text(f'n{i}', 264, 66 + i * 30, n, size=14, anchor='start', o=0)
    sc.text('h', 20, 30, '', size=14, anchor='start', fill=GREY, o=0)
    sc.text('f', 200, 282, '', size=15, weight=700, o=0)

    def paint(part):
        """Highlight the sleeve (0), the shirt (1) or the whole person (2)."""
        return {'head': {'o': 1, 'fill': YELLOW if part == 2 else SKIN},
                'shirt': {'o': 1, 'fill': YELLOW if part in (1, 2) else SHIRT},
                'larm': {'o': 1, 'stroke': YELLOW if part is not None else ARM},
                'rarm': {'o': 1, 'stroke': YELLOW if part in (1, 2) else ARM},
                'legs': {'o': 1, 'stroke': YELLOW if part == 2 else PANTS}}

    def names_(hot):
        return {f'n{i}': {'o': 1, 'fill': YELLOW if i == hot else GREY} for i in range(3)}

    sc.change(bi('A made-up drawing of a person. You click once on one sleeve to say “cut this out”.',
                 '一张虚构的人物图。你在一只袖子上点一下，意思是“把它抠出来”。'),
              {**paint(None), 'click': {'o': 1, 'fill': YELLOW}, 'h': {'o': 1, 'text': bi('one click', '点一下')}})
    sc.change(bi('Maybe you meant only that sleeve. The yellow area is one possible answer.',
                 '你也许只要那只袖子。黄色区域是一种可能的答案。'),
              {**paint(0), 'click': {'fill': WHITE}, **names_(0)})
    sc.change(bi('Or you meant the whole shirt. The click is on the shirt too.', '也可能要整件上衣，这一下同样点在上衣上。'),
              {**paint(1), **names_(1)})
    sc.change(bi('Or the whole person. One click says where, but not how much.', '还可能要整个人。点一下说清了位置，没说清范围。'),
              {**paint(2), **names_(2)})
    sc.change(bi('So Segment Anything can offer several outlines for one click, instead of pretending there is only one.',
                 '所以 Segment Anything 可以为一次点击给出几个范围，而不是假装只有一个答案。'),
              {**paint(None), **names_(-1), 'f': {'o': 1, 'text': bi('several answers, side by side', '几个候选答案并列'), 'fill': YELLOW}})
    sc.change(bi('A second click on the legs adds what you mean: now the whole person fits both clicks.',
                 '在腿上再点一下，意思就清楚了：整个人才能同时包含这两点。'),
              {**paint(2), **names_(2), 'click2': {'o': 1, 'r': 8}, 'h': {'text': bi('two clicks', '点两下')},
               'f': {'text': bi('more clicks, less doubt', '点得越多，越不含糊'), 'fill': TEAL}})
    return sc


print(json.dumps({'stability-threshold-band': scene().write(OUT, 'stability-threshold-band')}))
