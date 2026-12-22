import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('semantic-parsing')
d = ns['demo']()
execute = ns['execute']
A, B, forms = d['world_a'], d['world_b'], d['forms']
ansA, ansB = [execute(f, A) for f in forms], [execute(f, B) for f in forms]
weight = next(i for i, f in enumerate(forms) if f[0] == 'count' and f[1][1] == 'weight')
pale = next(i for i, f in enumerate(forms) if f[0] == 'count' and f[1][1] == 'color')
lit = next(i for i, f in enumerate(forms) if f[0] == 'literal')
assert ansA == [2, 2, 2] and (ansB[weight], ansB[pale], ansB[lit]) == (1, 2, 2)

OUT = R / 'public' / 'anim' / 'semantic-parsing'
XS = [30, 152, 274]
FILL = {'pale': '#c8d4ea', 'red': '#c2463f'}
RULES = [(weight, bi('count the low-weight ones', '数重量轻的')), (pale, bi('count the pale-coloured ones', '数颜色浅的')),
         (lit, bi('always say “2”', '永远回答“2”'))]


def scene():
    sc = Scene(bi('A right answer from the wrong rule', '答案对了，规则却可能是错的'), h=304)
    sc.text('q', 200, 24, bi('“How many light objects?”', '“有几个 light 的物体？”'), size=15, weight=700, o=0)
    for i, obj in enumerate(A):
        x = XS[i]
        col = FILL[obj['color']]
        if obj['shape'] == 'circle':
            sc.circle(f'o{i}', x + 48, 70, 30, fill=col, stroke=BG, sw=4, o=0)
        else:
            sc.rect(f'o{i}', x + 18, 40, 60, 60, fill=col, stroke=BG, sw=4, rx=6, o=0)
        sc.text(f'w{i}', x + 48, 122, bi('low weight' if obj['weight'] == 'light' else 'heavy', '轻' if obj['weight'] == 'light' else '重'), size=14, o=0)
        sc.text(f'c{i}', x + 48, 142, bi('pale colour' if obj['color'] == 'pale' else 'red', '浅色' if obj['color'] == 'pale' else '红色'), size=13, fill=GREY, o=0)
    for k, (_, label) in enumerate(RULES):
        y = 184 + k * 34
        sc.text(f'r{k}', 262, y, label, size=14, anchor='end', o=0)
        sc.text(f'a{k}', 284, y, '', size=16, weight=700, anchor='start', o=0)
    sc.text('foot', 200, 290, '', size=14, fill=YELLOW, weight=700, o=0)

    base = {'q': {'o': 1}, **{f'{k}{i}': {'o': 1} for k in 'owc' for i in range(3)}}

    def answers(vals, truth=None):
        out = {}
        for k, (i, _) in enumerate(RULES):
            v = vals[i]
            mark = '' if truth is None else (' ✓' if v == truth else ' ✗')
            col = WHITE if truth is None else TEAL if v == truth else RED
            out[f'r{k}'] = {'o': 1, 'fill': WHITE}
            out[f'a{k}'] = {'o': 1, 'text': f'→ {v}{mark}', 'fill': col}
        return out

    first = dict(base)
    first['q'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('A made-up list of three objects. In this question, “light” is meant to be about weight, not colour.',
                 '虚构的三个物体。题目里的 light 本意是“重量轻”，不是“颜色浅”。'), first)
    r = {**{f'r{k}': {'o': 1, 'fill': YELLOW} for k in range(3)}, 'q': {'fill': WHITE}}
    sc.change(bi('A program turns the question into a rule it can run. Here are three possible rules.',
                 '程序要把问题变成一条能执行的规则。这里有三条候选规则。'), r)
    sc.change(bi('Run all three on these objects. Every rule answers 2, so the right answer cannot tell them apart.',
                 '三条规则都在这组物体上运行，答案全是 2。只看答案对不对，分不出哪条对。'),
              {**answers(ansA, 2), 'foot': {'o': 1, 'text': bi('all three pass the test', '三条都“考试通过”')},
               **{f'a{k}': {'o': 1, 'text': f'→ 2 ✓', 'fill': YELLOW} for k in range(3)}})
    sc.change(bi('Now change one thing: the pale square becomes heavy. Its colour stays the same.',
                 '现在只改一处：浅色方块变重了，颜色不变。'),
              {'w1': {'text': bi('heavy', '重'), 'fill': YELLOW}, 'o1': {'stroke': YELLOW},
               **{f'a{k}': {'text': '?', 'fill': WHITE} for k in range(3)}, 'foot': {'text': bi('right answer is now 1', '现在正确答案是 1')}})
    sc.change(bi('Run the rules again. Only “count the low-weight ones” answers 1. The other two are caught.',
                 '再运行一遍。只有“数重量轻的”答 1，另外两条露馅了。'),
              {**answers(ansB, 1), 'r0': {'fill': YELLOW}, 'w1': {'fill': WHITE}, 'o1': {'stroke': BG}})
    sc.change(bi('So a correct answer alone may not show what was understood. Test on cases where the rules disagree.',
                 '所以只凭答对，未必说明理解对了。要拿能让规则分出高下的例子来考。'),
              {'r0': {'fill': TEAL}, 'foot': {'text': bi('choose tests that disagree', '挑能分出高下的考题'), 'fill': TEAL}})
    return sc


print(json.dumps({'program-vs-marginal-vote': scene().write(OUT, 'program-vs-marginal-vote')}))
