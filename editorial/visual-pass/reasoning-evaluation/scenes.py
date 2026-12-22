import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('reasoning-evaluation')
make = ns['make']
grammar_solver = ns['grammar_solver']
lookup = ns['lookup']
sweeper = ns['sweeper']

variants = [
    ('base', make('multiply', 4, 3)),
    ('rename', make('multiply', 4, 3, name='Sol')),
    ('numbers', make('multiply', 5, 3)),
    ('irrelevant', make('multiply', 4, 3, extra=7)),
]
results = []
for vname, item in variants:
    t = item['text']
    ans = item['answer']
    results.append((vname, ans, grammar_solver(t), lookup(t), sweeper(t)))

OUT = R / 'public' / 'anim' / 'reasoning-evaluation'
dims = {}


def scene_metamorphic_probe():
    sc = Scene(bi('Same score, different weaknesses',
                  '分数一样，弱点不同'), h=298)

    # Top: question card that updates on each step
    sc.rect('qbox', 20, 14, 360, 56, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('qtag', 32, 34, '', size=13, color=YELLOW, anchor='start', weight=700, o=0)
    sc.text('qans', 368, 34, '', size=13, color=TEAL, anchor='end', weight=700, o=0)
    sc.text('qtxt', 200, 58, '', size=13, color=WHITE, o=0)

    # Three solver cards side by side (y=90..208)
    cw, ch = 108, 114
    xs = [24, 146, 268]
    names = [bi('Grammar', '语法规则'), bi('Memorized', '记忆查表'), bi('Adds extras', '见数就加')]
    for i in range(3):
        sc.rect(f's-{i}', xs[i], 90, cw, ch, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
        sc.text(f'sn-{i}', xs[i] + cw / 2, 114, names[i], size=13, color=GREY, weight=700, o=0)
        sc.text(f'sv-{i}', xs[i] + cw / 2, 156, '12', size=22, color=WHITE, weight=700, o=0)
        sc.text(f'ok-{i}', xs[i] + cw / 2, 188, bi('right ✓', '正确 ✓'), size=13, color=TEAL, weight=700, o=0)

    # Overall score reminder below cards
    sc.text('tot', 200, 226, bi('All 12 questions: 12/12, 9/12, 9/12',
                                '全部 12 题：12/12、9/12、9/12'),
            size=13, color=GREY, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 244, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 244 + 19 + 5,
            bi('Same 9/12 total, different mistakes',
               '总分都是 9/12，错的题却不一样'),
            size=13, color=YELLOW, weight=700, o=0)

    q_short = [
        (bi('Base', '原题'), bi('Rin packs 4 boxes × 3 tiles', 'Rin 装 4 盒，每盒 3 片')),
        (bi('Rename', '换人名'), bi('Sol packs 4 boxes × 3 tiles', 'Sol 装 4 盒，每盒 3 片')),
        (bi('New numbers', '改数量'), bi('Rin packs 5 boxes × 3 tiles', 'Rin 装 5 盒，每盒 3 片')),
        (bi('Extra number', '加无关数'), bi('4 boxes × 3 tiles. Shelf label 7.', '4 盒 × 3 片。货架编号 7。')),
    ]

    def frame(idx, hl_fail=None, final=False):
        _, ans, g_v, m_v, s_v = results[idx]
        vals = [g_v, m_v, s_v]
        ch_d = {
            'qbox': {'o': 1, 'stroke': TEAL if final else YELLOW},
            'qtag': {'o': 1, 'text': q_short[idx][0], 'fill': WHITE if final else YELLOW},
            'qans': {'o': 1, 'text': bi(f'answer = {ans}', f'答案 = {ans}'), 'fill': TEAL},
            'qtxt': {'o': 1, 'text': q_short[idx][1]},
        }
        for i, v in enumerate(vals):
            good = (v == ans)
            col = YELLOW if (not final and i == hl_fail) else (TEAL if good else RED)
            ch_d[f's-{i}'] = {'o': 1, 'stroke': col}
            ch_d[f'sn-{i}'] = {'o': 1, 'fill': WHITE if good else col}
            ch_d[f'sv-{i}'] = {'o': 1, 'text': str(v), 'fill': col}
            ch_d[f'ok-{i}'] = {'o': 1,
                               'text': bi('right ✓', '正确 ✓') if good else bi('wrong ✕', '错误 ✕'),
                               'fill': col}
        return ch_d

    # Step 1: Base
    s1 = frame(0)
    # Highlight all 3 cards in yellow on step 1
    for i in range(3):
        s1[f's-{i}']['stroke'] = YELLOW
    sc.change(bi(f'Made-up question: 4 boxes of 3 tiles. Three small hand-written programs, not AI models, all answer {results[0][1]}.',
                 f'虚构题目：4 盒瓷片，每盒 3 片。三个手写小程序（不是 AI 模型）都答 {results[0][1]}。'), s1)

    # Step 2: Rename
    s2 = frame(1)
    s2['qbox']['stroke'] = YELLOW
    sc.change(bi(f'Change the name Rin to Sol. The answer is still {results[1][1]}, and all three programs still get it.',
                 f'把人名 Rin 换成 Sol，答案仍是 {results[1][1]}，三个程序依旧全部答对。'), s2)

    # Step 3: Numbers change (4 -> 5, answer 15; Memorized fails at 12!)
    sc.change(bi(f'Change 4 boxes to 5: the answer is now {results[2][1]}. The one that memorized the old answer still says {results[2][3]}.',
                 f'4 盒改成 5 盒，答案变为 {results[2][1]}。背答案的程序仍答 {results[2][3]}。'),
              frame(2, hl_fail=1))

    # Step 4: Irrelevant shelf label 7 (answer 12; Sweeper adds 7 -> 19!)
    sc.change(bi(f'Add an unrelated “shelf label 7”. The answer stays {results[3][1]}, but the third program adds 7 and says {results[3][4]}.',
                 f'加上无关的“货架编号 7”，答案仍为 {results[3][1]}，第三个程序却把 7 加进去，答 {results[3][4]}。'),
              frame(3, hl_fail=2))

    # Step 5: Takeaway
    s5 = frame(3, final=True)
    s5.update({'tot': {'o': 1}, 'tbar': {'o': 1}, 'ttxt': {'o': 1}})
    sc.change(bi('Over all 12 questions of this small test, two programs both score 9/12, yet they fail on different changes.',
                 '在这个小测试的全部 12 题里，两个程序同得 9/12，却栽在不同的改法上。'), s5)

    return sc


dims['metamorphic-probe'] = scene_metamorphic_probe().write(OUT, 'metamorphic-probe')
print(json.dumps(dims))
