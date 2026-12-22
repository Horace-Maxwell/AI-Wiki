import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('question-answering')
index = ns['index']
answer = ns['answer']

docs = [
    dict(id='river-no-answer', text=('River Hall ' * 20) + 'has historical notes but no current location.'),
    dict(id='river-current', text='River Hall is in Cedar.'),
    dict(id='museum-current', text='Cedar Museum is in Aspen.'),
    dict(id='river-past', text='River Hall was in Birch.'),
]
store = index(docs)
q = 'Where is River Hall?'
res_k1 = answer(store, q, k=1)
res_k2 = answer(store, q, k=2)

# Conflict test: add a second present-tense location for River Hall
docs_conflict = docs[:2] + [dict(id='river-conflict', text='River Hall is in Pine.')]
store_c = index(docs_conflict)
res_conflict = answer(store_c, q, k=3)

sc_d0 = res_k2['retrieved'][0]['score']
sc_d1 = res_k2['retrieved'][1]['score']

OUT = R / 'public' / 'anim' / 'question-answering'
dims = {}


def scene_retrieve_read_abstain():
    sc = Scene(bi('When a matching page is not yet an answer',
                  '搜到相关页面，还不等于有答案'), h=298)

    # Top question bar
    sc.rect('qbox', 24, 14, 352, 28, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('qtxt', 200, 33, bi('Q: Where is River Hall?', '问：River Hall 在哪里？'),
            size=13, color=BLUE, weight=700, o=0)

    # Left: 3 ranked candidate cards (y = 58, 108, 158)
    cx, cw, ch_h = 24, 212, 40
    ys = [58, 108, 158]
    cards = [
        (bi(f'1. Distractor ({sc_d0:.2f})', f'1. 干扰页 ({sc_d0:.2f})'),
         bi('No location stated', '未写当前位置')),
        (bi(f'2. Current fact ({sc_d1:.2f})', f'2. 现行事实 ({sc_d1:.2f})'),
         bi('...is in Cedar.', '……在 Cedar。')),
        (bi('Added page', '新增页面'),
         bi('...is in Pine.', '……在 Pine。')),
    ]
    for i in range(3):
        sc.rect(f'c-{i}', cx, ys[i], cw, ch_h, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
        sc.text(f'ct-{i}', cx + 10, ys[i] + 17, cards[i][0], size=13, color=WHITE, anchor='start', weight=700, o=0)
        sc.text(f'cs-{i}', cx + 10, ys[i] + 34, cards[i][1], size=13, color=GREY, anchor='start', o=0)

    # Expanding retrieval-depth bracket around top k cards
    sc.rect('win', cx - 4, ys[0] - 4, cw + 8, ch_h + 8, fill='none', stroke=YELLOW, sw=2.2, rx=8, o=0)

    # Right: Reader verdict box
    rx, ry, rw, rh = 252, 58, 126, 140
    sc.rect('rbox', rx, ry, rw, rh, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('rhdr', rx + rw / 2, ry + 24, bi('Reader output', '读者输出'), size=13, color=GREY, weight=700, o=0)
    sc.text('rk', rx + rw / 2, ry + 54, bi('pages read: 1', '读取页数：1'), size=14, color=YELLOW, weight=700, o=0)
    sc.text('rans', rx + rw / 2, ry + 90, bi('None', '无答案'), size=16, color=RED, weight=700, o=0)
    sc.text('rst', rx + rw / 2, ry + 118, bi('no support', '未找到支持'), size=13, color=RED, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 246 + 19 + 5,
            bi('Return an answer only when retrieved evidence agrees',
               '仅在检索证据支持且不冲突时作答，否则拒答'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: k = 1 retrieves only distractor (score 0.99) -> no_supported_answer
    s1 = {
        'qbox': {'o': 1}, 'qtxt': {'o': 1},
        'c-0': {'o': 1, 'stroke': YELLOW}, 'ct-0': {'o': 1, 'fill': YELLOW}, 'cs-0': {'o': 1},
        'c-1': {'o': 1}, 'ct-1': {'o': 1}, 'cs-1': {'o': 1},
        'win': {'o': 1, 'height': ch_h + 8, 'stroke': YELLOW},
        'rbox': {'o': 1, 'stroke': RED}, 'rhdr': {'o': 1}, 'rk': {'o': 1, 'text': bi('pages read: 1', '读取页数：1'), 'fill': YELLOW},
        'rans': {'o': 1, 'text': bi('Abstain', '拒答'), 'fill': RED},
        'rst': {'o': 1, 'text': bi('no support', '无支持证据'), 'fill': RED},
    }
    sc.change(bi(f'Made-up example: only the top page is read. It scores highest ({sc_d0:.2f}) but gives no location, so no answer.',
                 f'虚构例子：只读排第一的页面。它匹配分最高（{sc_d0:.2f}），却没写地点，所以没有答案。'), s1)

    # Step 2: Expand window to k = 2 -> river-current enters -> answered: Cedar!
    sc.change(bi(f'Read the top two pages. The second ({sc_d1:.2f}) says Cedar, so the system answers and can point to that sentence.',
                 f'改读前两页。第二页（{sc_d1:.2f}）写着在 Cedar，系统给出答案，并能指出原句。'), {
        'c-0': {'stroke': DIM}, 'ct-0': {'fill': WHITE},
        'c-1': {'stroke': YELLOW}, 'ct-1': {'fill': YELLOW}, 'cs-1': {'fill': TEAL},
        'win': {'height': 2 * ch_h + 18, 'stroke': YELLOW},
        'rbox': {'stroke': TEAL},
        'rk': {'text': bi('pages read: 2', '读取页数：2'), 'fill': YELLOW},
        'rans': {'text': 'Cedar', 'fill': TEAL},
        'rst': {'text': bi('answered ✓', '已回答 ✓'), 'fill': TEAL},
    })

    # Step 3: Conflict record enters (Pine vs Cedar) -> conflicting_evidence -> Abstain!
    sc.change(bi('Now add a page that says Pine and read three. Cedar or Pine? The system will not guess and reports a conflict.',
                 '再加一页写着 Pine 的记录，读三页。Cedar 还是 Pine？系统不猜，改为报告冲突。'), {
        'c-1': {'stroke': TEAL}, 'ct-1': {'fill': TEAL},
        'c-2': {'o': 1, 'stroke': YELLOW}, 'ct-2': {'o': 1, 'fill': YELLOW}, 'cs-2': {'o': 1, 'fill': RED},
        'win': {'height': 3 * ch_h + 28, 'stroke': YELLOW},
        'rbox': {'stroke': YELLOW},
        'rk': {'text': bi('pages read: 3', '读取页数：3'), 'fill': YELLOW},
        'rans': {'text': bi('Abstain', '拒答'), 'fill': YELLOW},
        'rst': {'text': bi('conflict ✕', '证据冲突 ✕'), 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('A page that matches the words is not yet an answer: the pages read must give a location, and they must agree.',
                 '页面字面上匹配，还不算有答案：读到的页面要写出地点，而且说法一致。'), {
        'c-2': {'stroke': RED}, 'ct-2': {'fill': RED},
        'win': {'stroke': BLUE},
        'rbox': {'stroke': RED},
        'rk': {'fill': WHITE},
        'rans': {'fill': RED},
        'rst': {'fill': RED},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['retrieve-read-abstain'] = scene_retrieve_read_abstain().write(OUT, 'retrieve-read-abstain')
print(json.dumps(dims))
