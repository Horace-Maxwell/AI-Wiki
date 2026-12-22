import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('model-based-rl')
SEED = 2
TRIES = (1, 5, 20, 200)
data = {}
for n in TRIES:
    model, counts = ns['fit_model'](n, SEED)
    res = ns['plan'](model)
    q = ns['backup'](model, res['values'], ns['GAMMA'])[0]
    data[n] = dict(through=[counts[0][a][1] for a in (0, 1)], q=q, pick=res['policy'][0])
assert [data[n]['pick'] for n in TRIES] == [0, 0, 1, 1]
true_pick = ns['plan'](ns['TRUE_MODEL'])['policy'][0]
assert true_pick == 1

OUT = R / 'public' / 'anim' / 'model-based-rl'
NAME = 'too-few-tries-wrong-door'
XS = [24, 212]


def scene():
    sc = Scene(bi('A robot plans with a map it estimated', '机器人按自己估出来的地图做计划'), h=306)
    for a, (name, info) in enumerate(((bi('door A', '甲门'), bi('pays a little', '顺手得一点分')),
                                      (bi('door B', '乙门'), bi('costs a little', '要花一点分')))):
        x = XS[a]
        sc.rect(f'd{a}', x, 8, 164, 232, fill='#172136', stroke=DIM, sw=1.4, rx=9, o=0)
        sc.text(f'dn{a}', x + 82, 32, name, size=16, fill=WHITE, weight=700, o=0)
        sc.text(f'di{a}', x + 82, 54, info, size=13, fill=GREY, o=0)
        sc.text(f'tl{a}', x + 82, 88, bi('got through', '穿过门的次数'), size=13, fill=GREY, o=0)
        sc.text(f'tv{a}', x + 82, 112, '', size=15, fill=WHITE, weight=700, o=0)
        sc.rect(f'bg{a}', x + 16, 124, 132, 16, fill='#26324d', rx=3, o=0)
        sc.rect(f'br{a}', x + 16, 124, 1, 16, fill=BLUE, rx=3, o=0)
        sc.text(f'sl{a}', x + 82, 176, bi('planned score', '按地图算的分'), size=13, fill=GREY, o=0)
        sc.text(f'sv{a}', x + 82, 204, '', size=20, fill=WHITE, weight=700, o=0)
        sc.text(f'pk{a}', x + 82, 230, bi('chosen', '选它'), size=14, fill=YELLOW, weight=700, o=0)
    sc.text('goal', 200, 266, bi('behind the doors: a prize room, also tried out', '门后：奖励房间，里面也要试着摸清'), size=13, fill=WHITE, o=0)
    sc.text('tot', 200, 294, '', size=14, fill=YELLOW, weight=700, o=0)

    cards = {f'{k}{a}': {'o': 1} for a in (0, 1) for k in ('d', 'dn', 'di')}
    sc.change(bi('A made-up robot can try door A or door B to reach a prize room. It does not know how often each works.',
                 '虚构机器人想进有奖励的房间，可走甲门或乙门。它不知道每扇门多久能走通一次。'),
              {**cards, 'd0': {'o': 1, 'stroke': YELLOW}, 'd1': {'o': 1, 'stroke': YELLOW}, 'goal': {'o': 1}})

    def state(n):
        d = data[n]
        out = {'tot': {'o': 1, 'text': bi(f'tries per door: {n}', f'每扇门试 {n} 次')}}
        for a in (0, 1):
            k = d['through'][a]
            out[f'd{a}'] = {'stroke': YELLOW if d['pick'] == a else DIM}
            for key in ('tl', 'sl', 'bg'):
                out[f'{key}{a}'] = {'o': 1}
            out[f'tv{a}'] = {'o': 1, 'text': bi(f'{k} of {n}', f'{n} 次中 {k} 次'), 'fill': YELLOW}
            out[f'br{a}'] = {'o': 1 if k else 0, 'width': max(1, 132 * k / n)}
            out[f'sv{a}'] = {'o': 1, 'text': bi(f'{d["q"][a]:.2f}', f'{d["q"][a]:.2f}')}
            out[f'pk{a}'] = {'o': 1 if d['pick'] == a else 0}
        return out

    sc.change(bi('One try each. By luck A worked, so the map says A always works: it picks A, with far too high scores.',
                 '各试一次。甲门碰巧走通，地图记成“甲门必通”，于是选甲，分数也高得离谱。'), state(1))
    sc.change(bi('Five tries each: A still looks better than it is, so the plan is still A.',
                 '各试五次：甲门看起来仍比实际好，计划还是走甲门。'), state(5))
    sc.change(bi('Twenty tries each: A now looks poor and B good. The same planning rule switches to B.',
                 '各试二十次：甲门露了底，乙门显出优势。同样的算法改选乙门。'), state(20))
    sc.change(bi('More tries bring the map closer to the real doors. The choice stays B, which is the truly better door here.',
                 '试得更多，地图更接近真实情况。仍选乙门，它在这里确实更好。'), state(200))
    sc.change(bi('Planning can only be as good as the map. In this run, a map from too few tries sent the robot wrong.',
                 '计划再好也好不过地图。这一次，试得太少画出的地图把机器人带错了路。'),
              {'tot': {'fill': WHITE, 'text': bi('few tries, shaky map', '试得少，地图不可靠')}, 'tv0': {'fill': WHITE}, 'tv1': {'fill': WHITE},
               'd1': {'stroke': TEAL}, 'pk1': {'fill': TEAL}})
    return sc


print(json.dumps({NAME: scene().write(OUT, NAME)}))
