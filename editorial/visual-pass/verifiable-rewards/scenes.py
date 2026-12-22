import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'verifiable-rewards'
ns = article_ns('verifiable-rewards')
d = ns['demo']()
weak, strict = d['runs']
ex = d['expressions']
assert ex == ['6/(1-3/4)', '24', '6*4', '(6+4)*(3-1)', '6/(3-3)']
assert weak['rewards'] == [1, 1, 1, 0, 0] and strict['rewards'] == [1, 0, 0, 0, 0]
NAMES = ['6÷(1−3÷4)', '24', '6×4', '(6+4)×(3−1)', '6÷(3−3)']
start = 100 / len(ex)
BX, BW = 210, 120
pct = lambda p: f'{p:.0f}%' if p >= 0.5 else '0%'


def scene():
    sc = Scene(bi('The model learns whatever earns a point', '什么能得分，模型就学什么'), h=306)
    sc.text('task', 14, 20, bi('Cards 1, 3, 4, 6: make 24', '牌 1、3、4、6：凑出 24'), size=14, anchor='start', weight=700)
    sc.text('chk', 14, 44, bi('No checker yet', '还没有裁判程序'), size=13, fill=GREY, anchor='start')
    sc.text('h-p', 168, 68, bi('point', '得分'), size=13, fill=GREY)
    sc.text('h-b', BX, 68, bi('how often picked', '被选中的比例'), size=13, fill=GREY, anchor='start')
    for i, n in enumerate(NAMES):
        y = 78 + i * 38
        sc.text(f'e{i}', 14, y + 17, n, size=14, anchor='start', weight=700)
        sc.text(f'p{i}', 168, y + 17, '?', size=15, weight=700)
        sc.rect(f'bg{i}', BX, y + 4, BW, 17, fill='#172136', rx=3)
        sc.rect(f'b{i}', BX, y + 4, BW * start / 100, 17, fill=BLUE, rx=3)
        sc.text(f'v{i}', 386, y + 17, pct(start), size=13, anchor='end')
    sc.text('end', 200, 288, bi('The checker sets what gets learned.', '裁判查什么，模型就学什么。'),
            size=13, fill=YELLOW, weight=700, o=0)

    def bars(run):
        out = {}
        for i, p in enumerate(run['policy']):
            out[f'b{i}'] = {'width': round(BW * p, 2)}
            out[f'v{i}'] = {'text': pct(100 * p)}
        return out

    sc.change(bi('The task: use each of four number cards once to make 24. At first all five answers are picked equally.',
                 '任务：四张数字牌各用一次，凑出 24。起初五个答案被选的机会一样。'),
              {'task': {'fill': YELLOW}})
    sc.change(bi('A lazy checker only asks “is it 24?”. So “24” and “6×4” get a point too, without using the cards.',
                 '偷懒的裁判只问“等于 24 吗”。没用那些牌的“24”和“6×4”也得分。'),
              {'task': {'fill': WHITE}, 'chk': {'text': bi('Checker: is the value 24?', '裁判：结果是 24 吗？'), 'fill': YELLOW},
               **{f'p{i}': {'text': str(int(r)), 'fill': YELLOW if i in (1, 2) else WHITE} for i, r in enumerate(weak['rewards'])}})
    s = bars(weak)
    s.update({'chk': {'fill': WHITE}, 'p1': {'fill': WHITE}, 'p2': {'fill': WHITE},
              'b1': {**s['b1'], 'fill': YELLOW}, 'b2': {**s['b2'], 'fill': YELLOW}})
    sc.change(bi('After 3,000 practice rounds, the three point-winners are picked equally. Two of them are cheats.',
                 '练习 3000 轮后，三个得分答案被选得一样多，其中两个在耍赖。'), s)
    sc.change(bi('Fix the checker: each card must also be used exactly once. Now the two cheats get no point.',
                 '改裁判：还要求每张牌正好用一次。两个耍赖答案不再得分。'),
              {'chk': {'text': bi('Checker: value 24 AND the right cards?', '裁判：等于 24，并且牌用对了吗？'), 'fill': YELLOW},
               'p1': {'text': '0', 'fill': YELLOW}, 'p2': {'text': '0', 'fill': YELLOW},
               'b1': {'fill': BLUE}, 'b2': {'fill': BLUE}})
    s = bars(strict)
    s.update({'chk': {'fill': WHITE}, 'p1': {'fill': WHITE}, 'p2': {'fill': WHITE},
              'b0': {**s['b0'], 'fill': YELLOW}, 'v0': {**s['v0'], 'fill': YELLOW}})
    sc.change(bi(f'Practise again from the start: now the honest answer is picked about {100 * strict["policy"][0]:.0f} times in 100.',
                 f'从头再练一次：现在 100 次里约有 {100 * strict["policy"][0]:.0f} 次选那个老实的答案。'), s)
    sc.change(bi('A model learns what earns points, not what you had in mind. So check the whole task.',
                 '模型学的是“怎样得分”，不是你心里想的。裁判要把任务查全。'),
              {'end': {'o': 1}, 'b0': {'fill': TEAL}, 'v0': {'fill': WHITE}})
    return sc


print(json.dumps({'what-earns-a-point': scene().write(OUT, 'what-earns-a-point')}))
