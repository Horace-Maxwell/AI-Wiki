import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'knowledge-graph-embeddings'
ns = article_ns('knowledge-graph-embeddings')
runs = {}
for steps in (0, 30, 1200):
    E, Rm, q, y, _ = ns['train_model'](True, steps=steps)
    runs[steps] = (E.reshape(3, -1), ns['scores'](E, Rm, q, True), q, y)
names = 'ABC'
q, y = runs[0][2], runs[0][3]
assert all(s * t > 0 for s, t in zip(runs[1200][1], y)) and max(abs(runs[0][1])) < 0.1
order = [i for i in range(6) if y[i] > 0] + [i for i in range(6) if y[i] < 0]
MID, K = 244, 27
TX = [122, 224, 326]


def nums(v):
    return [f'{round(float(a), 1) + 0.0:.1f}' for a in v]


def scene():
    sc = Scene(bi('Giving each thing numbers, then scoring', '给每个事物配数字，再打分'), h=338)
    for j, n in enumerate(names):
        sc.rect(f'x{j}', TX[j] - 46, 26, 92, 52, fill='#172136', stroke=DIM, sw=1.3, rx=7)
        sc.text(f'xn{j}', TX[j], 18, n, size=15, weight=700)
        v = nums(runs[0][0][j])
        sc.text(f'xa{j}', TX[j], 47, f'{v[0]}  {v[1]}', size=13, o=0)
        sc.text(f'xb{j}', TX[j], 68, f'{v[2]}  {v[3]}', size=13, o=0)
    sc.text('xl', 14, 56, bi('numbers', '数字'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('hf', 14, 106, bi('statement', '说法'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('hn', MID - 10, 106, bi('looks false ←', '像假的 ←'), size=13, fill=GREY, anchor='end', o=0)
    sc.text('hp', MID + 10, 106, bi('→ looks true', '→ 像真的'), size=13, fill=GREY, anchor='start', o=0)
    sc.line('mid', MID, 114, MID, 288, stroke=GREY, width=1.5, o=0)
    for row, i in enumerate(order):
        h, _, t = q[i]
        yy = 120 + row * 28
        true = y[i] > 0
        sc.text(f'f{row}', 14, yy + 13, f'{names[h]} → {names[t]}', size=14, anchor='start', o=0)
        sc.text(f'fm{row}', 68, yy + 13, bi('true', '真') if true else bi('false', '假'), size=13, fill=TEAL if true else RED, anchor='start', o=0)
        sc.rect(f'b{row}', MID, yy + 2, 1, 14, fill=TEAL if true else RED, rx=2, o=0)
    sc.text('end', 200, 324, bi('Such lists of numbers are called embeddings.', '这样的一串数字叫“嵌入”。'), size=13, fill=YELLOW, o=0)

    def bars(steps):
        out = {}
        for row, i in enumerate(order):
            s = float(runs[steps][1][i])
            w = max(1.5, K * abs(s))
            out[f'b{row}'] = {'o': 1, 'x': MID if s >= 0 else MID - w, 'width': w}
        return out

    def numbers(steps, color):
        out = {}
        for j in range(3):
            v = nums(runs[steps][0][j])
            out[f'xa{j}'] = {'o': 1, 'text': f'{v[0]}  {v[1]}', 'fill': color}
            out[f'xb{j}'] = {'o': 1, 'text': f'{v[2]}  {v[3]}', 'fill': color}
        return out

    s = {'hf': {'o': 1}}
    for row in range(6):
        s[f'f{row}'] = {'o': 1, 'fill': YELLOW}
        s[f'fm{row}'] = {'o': 1}
    sc.change(bi('Made-up facts about three things: arrows that go forward in A, B, C order are true, backward ones false.',
                 '虚构的三个事物：按 A、B、C 顺序往后指的箭头是真的，往回指的是假的。'), s)
    sc.change(bi('Each thing starts with four random numbers. The arrow itself has numbers too.',
                 '每个事物先随机配四个数字，箭头这个关系也有自己的数字。'),
              {**{f'f{row}': {'fill': WHITE} for row in range(6)}, **numbers(0, YELLOW), 'xl': {'o': 1}})
    s = {**numbers(0, WHITE), **bars(0), 'hn': {'o': 1}, 'hp': {'o': 1}, 'mid': {'o': 1, 'stroke': YELLOW}}
    sc.change(bi('A formula turns the numbers into one score per statement. At first every score is close to zero.',
                 '一个公式把这些数字算成每句话的得分。一开始分数都接近零，分不清真假。'), s)
    sc.change(bi('Training changes the numbers a little, again and again. True statements move right, false ones left.',
                 '训练就是一次次微调数字。真话的分数往右走，假话的往左走。'),
              {**numbers(30, YELLOW), **bars(30), 'mid': {'stroke': GREY}})
    sc.change(bi('After more training all six are clearly apart, including both directions of each pair.',
                 '继续训练后，六句话分得清清楚楚，连同一对事物的两个方向也分开了。'),
              {**numbers(1200, YELLOW), **bars(1200)})
    sc.change(bi('So in this small example, the numbers are learned so that one formula can tell true arrows from false.',
                 '在这个小例子里，数字是学出来的，让同一个公式能分清箭头的真假。'),
              {**numbers(1200, WHITE), 'end': {'o': 1}})
    return sc


print(json.dumps({'numbers-learn-direction': scene().write(OUT, 'numbers-learn-direction')}))
