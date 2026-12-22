import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
import tempfile

OUT = R / 'public' / 'anim' / 'vector-databases'
ns = article_ns('vector-databases')
with tempfile.TemporaryDirectory() as folder:
    s = ns['Store'](str(Path(folder) / 'a.db'))
    s.put('private', 'staff', [0, 0], 'Staff inventory')
    s.put('orion', 'public', [1, 0], 'Orion exhibit')
    s.put('lyra', 'public', [2, 0], 'Lyra exhibit')
    pub = s.search([0, 0], 'public')
    staff = s.search([0, 0], 'staff')
    s.close()
assert [i for _, i in pub] == ['orion', 'lyra'] and staff[0][0] < pub[0][0]
CARDS = [('private', bi('Staff stock list', '员工库存表'), bi('staff only', '仅限员工'), staff[0][0]),
         ('orion', bi('Orion exhibit', '猎户座展品'), bi('for visitors', '访客可看'), pub[0][0]),
         ('lyra', bi('Lyra exhibit', '天琴座展品'), bi('for visitors', '访客可看'), pub[1][0])]


def scene():
    sc = Scene(bi('Hide private items first, then pick', '先挡住内部资料，再挑最近的'), h=290)
    sc.text('h1', 24, 20, bi('Records', '记录'), size=13, fill=GREY, anchor='start')
    sc.text('h2', 372, 20, bi('distance to your question', '和问题的距离'), size=13, fill=GREY, anchor='end')
    for k, (key, name, who, d) in enumerate(CARDS):
        y = 32 + k * 46
        sc.rect(f'c-{key}', 14, y, 372, 36, fill='#172136', stroke=DIM, sw=1.3, rx=7)
        sc.text(f'n-{key}', 24, y + 23, name, size=14, anchor='start', weight=700)
        sc.text(f'w-{key}', 190, y + 23, who, size=13, fill=GREY)
        sc.text(f'd-{key}', 360, y + 23, f'{d:g}', size=16, weight=700)
    sc.text('a-h', 24, 200, bi('Pick first, hide after:', '先挑，后挡：'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('a-v', 376, 200, bi('staff stock list', '员工库存表'), size=14, anchor='end', weight=700, o=0)
    sc.text('b-h', 24, 232, bi('Hide first, pick after:', '先挡，后挑：'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('b-v', 376, 232, bi('Orion exhibit', '猎户座展品'), size=14, anchor='end', weight=700, o=0)
    sc.text('end', 200, 270, bi('Decide who may see what, then search.', '先定谁能看什么，再去找。'),
            size=13, fill=YELLOW, weight=700, o=0)

    sc.change(bi('A made-up museum search. Each record has a distance to your question: smaller means closer in meaning.',
                 '虚构的博物馆搜索。每条记录和你的问题有个距离：越小，意思越近。'),
              {f'd-{k}': {'fill': YELLOW} for k, *_ in CARDS})
    sc.change(bi('A visitor asks for one result. First try: pick the closest of all. That is the staff list.',
                 '访客只要一个结果。办法一：从全部里挑最近的，挑到了员工库存表。'),
              {**{f'd-{k}': {'fill': WHITE} for k, *_ in CARDS}, 'c-private': {'stroke': YELLOW},
               'a-h': {'o': 1}, 'a-v': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Visitors may not see it, so it is removed. The answer is empty, though two visitor records exist.',
                 '访客不能看它，只好删掉。结果是空的，可明明有两条能看的记录。'),
              {'c-private': {'stroke': RED}, 'a-v': {'text': bi('nothing left', '什么也没有'), 'fill': YELLOW},
               'w-private': {'text': bi('removed ✗', '删掉 ✗'), 'fill': RED}})
    sc.change(bi('Second try: hide the staff record before looking. Only the two visitor records compete.',
                 '办法二：找之前就把员工记录挡住。只有两条访客记录参加比较。'),
              {'a-v': {'fill': WHITE}, 'b-h': {'o': 1}, 'n-private': {'fill': DIM}, 'w-private': {'text': bi('hidden first', '先挡住'), 'fill': GREY},
               'c-private': {'stroke': DIM},
               'd-private': {'fill': DIM}, 'c-orion': {'stroke': YELLOW}, 'c-lyra': {'stroke': YELLOW}})
    sc.change(bi(f'Now pick the closest: the Orion exhibit, at distance {pub[0][0]:g}. The visitor gets a real answer.',
                 f'再挑最近的：猎户座展品，距离 {pub[0][0]:g}。访客拿到了真正的结果。'),
              {'c-lyra': {'stroke': DIM}, 'b-v': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('A vector database finds records by closeness. Rules on who may see them belong before the pick.',
                 '向量数据库按远近找记录。谁能看的规则，要放在挑选之前。'),
              {'end': {'o': 1}, 'b-v': {'fill': WHITE}, 'c-orion': {'stroke': TEAL}})
    return sc


print(json.dumps({'hide-first-then-pick': scene().write(OUT, 'hide-first-then-pick')}))
