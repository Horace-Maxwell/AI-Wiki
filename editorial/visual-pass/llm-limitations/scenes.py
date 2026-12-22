import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'llm-limitations'
ns = article_ns('llm-limitations')
demo = ns['demo']()
shift = demo['distribution_shift']
_, rule = ns['optimal'](['a'], ns['prior'](.9))
assert rule == {(0,): 0, (1,): 1}   # the learned shortcut is "answer = a"
assert abs(shift['training'] - .9) < 1e-9 and abs(shift['shifted'] - .5) < 1e-9 and shift['reversed'] == 0
# ten cases: a alternates; b is 1 in the chosen number of them, spread over both values of a
N = 10


def cases(n_b1):
    on = [4, 7, 0, 3, 8, 1, 2, 5, 6, 9][:n_b1]
    return [(i % 2, 1 if i in on else 0) for i in range(N)]


def right(cs):
    return [(a == (a ^ b)) for a, b in cs]


sets = [cases(1), cases(5), cases(10)]
for cs, want in zip(sets, (shift['training'], shift['shifted'], shift['reversed'])):
    assert abs(sum(right(cs)) / N - want) < 1e-9
X = [62 + i * 33 for i in range(N)]


def onoff(v):
    return bi('on', '开') if v else bi('off', '关')


def scene():
    sc = Scene(bi('A shortcut that works until things change', '一条捷径：情况一变就失灵'), h=318)
    sc.text('rule', 200, 26, bi('true rule: lamp lights when switches differ', '真规律：两个开关不一样，灯才亮'), size=14, weight=700)
    sc.text('h-a', 14, 79, bi('A', '甲'), size=15, weight=700, anchor='start', o=0)
    sc.text('h-b', 14, 119, bi('B', '乙'), size=15, weight=700, anchor='start', o=0)
    sc.text('h-l', 14, 159, bi('lamp', '灯'), size=13, anchor='start', o=0)
    sc.text('h-m', 14, 199, bi('guess', '猜对'), size=13, anchor='start', o=0)
    sc.text('leg', 200, 50, bi('filled circle = on, hollow = off', '实心圆表示开，空心表示关'), size=13, fill=GREY, o=0)
    first = sets[0]
    for i, (a, b) in enumerate(first):
        for k, y, v in (('a', 74, a), ('b', 114, b), ('l', 154, a ^ b)):
            sc.circle(f'{k}{i}', X[i], y, 10, fill=WHITE if v else BG, stroke=GREY, sw=2, o=0)
        sc.text(f'm{i}', X[i], 200, '✓' if right(first)[i] else '✗', size=17, weight=700,
                fill=TEAL if right(first)[i] else RED, o=0)
    sc.text('sc', 200, 244, '', size=17, weight=700, o=0)
    sc.text('end', 200, 298, bi('Good practice scores can hide a shortcut.', '练习分数高，可能只是走了捷径。'), size=13, fill=YELLOW, o=0)

    def show(cs, color=None):
        out = {}
        for i, (a, b) in enumerate(cs):
            for k, v in (('a', a), ('b', b), ('l', a ^ b)):
                out[f'{k}{i}'] = {'o': 1, 'fill': WHITE if v else BG, 'stroke': GREY}
            ok = right(cs)[i]
            out[f'm{i}'] = {'text': '✓' if ok else '✗', 'fill': TEAL if ok else RED}
        return out

    def score(cs, cap_en, cap_zh):
        n = sum(right(cs))
        return {'o': 1, 'text': bi(f'{cap_en}: {n} of {N} right', f'{cap_zh}：{N} 题对 {n} 题'), 'fill': YELLOW}

    s = show(sets[0])
    s.update({k: {'o': 1} for k in ('h-a', 'h-b', 'h-l', 'leg')})
    for i in range(N):
        s[f'b{i}']['stroke'] = YELLOW
    sc.change(bi('Ten made-up practice cases. In nine of them switch B happens to be off.',
                 '十道虚构的练习题。其中九道里，开关乙恰好是关着的。'), s)
    s = {f'b{i}': {'stroke': GREY} for i in range(N)}
    s.update({f'a{i}': {'stroke': YELLOW} for i in range(N)})
    s.update({f'm{i}': {'o': 1} for i in range(N)})
    s['h-m'] = {'o': 1}
    s['sc'] = score(sets[0], 'copy A', '照抄甲')
    sc.change(bi('So a lazy rule, “the lamp just copies switch A”, gets nine right and looks like it has learned.',
                 '于是偷懒的规则“灯照抄开关甲”能对九题，看上去像是学会了。'), s)
    s = show(sets[1])
    for i in range(N):
        if sets[1][i][1]:
            s[f'b{i}']['stroke'] = YELLOW
    s['sc'] = score(sets[1], 'B on half the time', '乙开一半时')
    sc.change(bi('Now test where B is on half the time. The same lazy rule is right only half the time.',
                 '换个考场：开关乙一半时间开着。同一条偷懒规则只能对一半。'), s)
    s = show(sets[2])
    for i in range(N):
        s[f'b{i}']['stroke'] = YELLOW
    s['sc'] = score(sets[2], 'B always on', '乙全开时')
    sc.change(bi('And where B is always on, it gets every single case wrong.',
                 '如果开关乙一直开着，它就每一题都错。'), s)
    sc.change(bi('In this toy world, the failure was hidden until the cases changed. So test beyond the practice data.',
                 '在这个玩具世界里，题目一变毛病才露出来。所以要用练习题以外的情况来测。'),
              {**{f'b{i}': {'stroke': GREY} for i in range(N)}, **{f'a{i}': {'stroke': GREY} for i in range(N)},
               'sc': {'fill': WHITE}, 'end': {'o': 1}})
    return sc


print(json.dumps({'shortcut-breaks': scene().write(OUT, 'shortcut-breaks')}))
