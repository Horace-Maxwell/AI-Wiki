import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'knowledge-graphs'
answer = article_ns('knowledge-graphs')['answer']
FACT = ('person:1', 'livesIn', 'city:1')
known = {('person:1', 'worksAt', 'lab:1'): {'roster-A'}, ('lab:1', 'locatedIn', 'city:1'): {'directory'}}
assert answer(known, FACT) == 'unknown'
assert answer(known, FACT, {FACT}) == 'refuted' and answer({**known, FACT: {'s'}}, FACT) == 'supported'
try:
    answer({**known, FACT: {'s'}}, FACT, {FACT})
    raise AssertionError('expected a conflict')
except ValueError:
    pass


def scene():
    sc = Scene(bi('Not written down does not mean false', '没写下来，不等于是假的'), h=320)
    for i, (x, t) in enumerate(((56, bi('Lin', '小林')), (200, bi('a lab', '实验室')), (344, bi('a city', '城市')))):
        sc.rect(f'n{i}', x - 44, 24, 88, 34, fill='#172136', stroke=BLUE, sw=1.5, rx=8)
        sc.text(f't{i}', x, 46, t, size=14, weight=700)
    sc.arrow('a1', 101, 41, 154, 41)
    sc.arrow('a2', 245, 41, 298, 41)
    sc.text('l1', 128, 80, bi('works at', '工作于'), size=13)
    sc.text('l2', 272, 80, bi('is in', '位于'), size=13)
    sc.text('q', 200, 122, bi('Question: does Lin live in that city?', '问：小林住在这座城市吗？'), size=14, weight=700, o=0)
    for k, x, t in (('y', 16, bi('records saying “yes”', '说“是”的记录')), ('n', 208, bi('records saying “no”', '说“不是”的记录'))):
        sc.rect(f'box{k}', x, 138, 176, 74, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
        sc.text(f'h{k}', x + 88, 160, t, size=13, fill=GREY, o=0)
        sc.text(f'r{k}', x + 88, 192, bi('none', '没有'), size=14, o=0)
    sc.text('al', 200, 244, bi('the answer', '回答'), size=13, fill=GREY, o=0)
    sc.text('ans', 200, 270, bi('unknown', '不知道'), size=20, weight=700, o=0)
    sc.text('end', 200, 306, bi('Silence is not a “no”.', '没说，不等于说了“不是”。'), size=13, fill=YELLOW, o=0)

    sc.change(bi('A made-up store of facts as arrows: Lin works at a lab, and the lab is in a city.',
                 '虚构的事实库，用箭头记事：小林在某实验室工作，实验室在某城市。'),
              {'a1': {'stroke': YELLOW}, 'a2': {'stroke': YELLOW}, 'l1': {'fill': YELLOW}, 'l2': {'fill': YELLOW}})
    sc.change(bi('Now ask something the arrows do not say: does Lin live there? Working there is not living there.',
                 '现在问一件箭头没说的事：小林住在那里吗？在那里上班不等于住在那里。'),
              {'a1': {'stroke': GREY}, 'a2': {'stroke': GREY}, 'l1': {'fill': WHITE}, 'l2': {'fill': WHITE}, 'q': {'o': 1, 'fill': YELLOW}})
    s = {'q': {'fill': WHITE}, 'al': {'o': 1}, 'ans': {'o': 1, 'fill': YELLOW}}
    for k in 'yn':
        s.update({f'box{k}': {'o': 1}, f'h{k}': {'o': 1}, f'r{k}': {'o': 1}})
    sc.change(bi('There is no record for “yes” and none for “no”. The honest answer is “unknown”, not “no”.',
                 '“是”和“不是”都没有记录。老实的回答是“不知道”，而不是“不是”。'), s)
    sc.change(bi('Suppose someone records “Lin does not live there”. Only now can the answer be “no”.',
                 '假如有人记下“小林不住那里”，这时回答才能是“不是”。'),
              {'boxn': {'stroke': YELLOW}, 'rn': {'text': bi('one record', '一条记录'), 'fill': YELLOW},
               'ans': {'text': bi('no', '不是'), 'fill': YELLOW}})
    sc.change(bi('If another record says “yes”, the two clash. The program reports a conflict instead of picking one.',
                 '如果又有一条记录说“是”，两边打架。程序会报告冲突，不偷偷挑一个。'),
              {'boxy': {'stroke': YELLOW}, 'ry': {'text': bi('one record', '一条记录'), 'fill': YELLOW}, 'rn': {'fill': WHITE},
               'boxn': {'stroke': DIM}, 'ans': {'text': bi('conflict!', '冲突！'), 'fill': YELLOW}})
    sc.change(bi('So keep “yes” records and “no” records apart. Then missing, false and disputed stay different.',
                 '所以“是”和“不是”分开记，缺记录、确认为假、有争议才不会混在一起。'),
              {'end': {'o': 1}, 'boxy': {'stroke': DIM}, 'ry': {'fill': WHITE}, 'ans': {'fill': WHITE}})
    return sc


print(json.dumps({'yes-no-unknown': scene().write(OUT, 'yes-no-unknown')}))
