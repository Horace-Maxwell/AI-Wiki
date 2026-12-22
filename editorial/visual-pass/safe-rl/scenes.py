import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('safe-rl')
truth = ns['exact_table']()
careful, mix, fast = (ns['solve'](truth, b) for b in (0.0, 0.5, 1.0))
chance = ns['incident_probability']
rc, rf, rm = careful['reward'], fast['reward'], mix['reward']
pf, pm = chance(fast['weights']), chance(mix['weights'])
assert (round(rc, 6), round(rf, 6), round(rm, 6), round(pf, 6), round(pm, 6)) == (2, 5, 3.5, .1, .05)
COST = 10

OUT = R / 'public' / 'anim' / 'safe-rl'


def scene():
    sc = Scene(bi('“Safe on average” can still crash', '“平均安全”也可能出事故'), h=300)
    sc.text('head', 200, 24, bi('20 trips of a pretend robot', '虚构机器人跑的 20 趟'), size=14, fill=GREY, o=0)
    for i in range(20):
        x, y = 30 + (i % 10) * 34, 40 + (i // 10) * 40
        sc.rect(f't{i}', x, y, 30, 32, fill=BLUE, rx=5, o=0)
    sc.text('x', 30 + 9 * 34 + 15, 40 + 40 + 22, '✕', size=18, fill=BG, weight=700, o=0)
    sc.text('x2', 30 + 8 * 34 + 15, 40 + 40 + 22, '✕', size=18, fill=BG, weight=700, o=0)
    sc.text('k1', 30, 134, '', size=14, anchor='start', fill=BLUE, weight=700, o=0)
    sc.text('k2', 30, 158, '', size=14, anchor='start', fill=PURPLE, weight=700, o=0)
    for k, lab in enumerate([bi('points per trip', '每趟平均得分'), bi('average damage', '平均损失'), bi('chance of a crash', '出事故的概率')]):
        y = 204 + k * 30
        sc.text(f'l{k}', 226, y, lab, size=14, anchor='end', o=0)
        sc.text(f'v{k}', 244, y, '', size=16, weight=700, anchor='start', o=0)

    def tiles(n_fast, crashes=0):
        out = {f't{i}': {'o': 1, 'fill': PURPLE if i >= 20 - n_fast else BLUE} for i in range(20)}
        for i in range(crashes):
            out[f't{19 - i}'] = {'o': 1, 'fill': RED}
        out['x'] = {'o': 1 if crashes else 0}
        out['x2'] = {'o': 1 if crashes == 2 else 0}
        return out

    def stats(r, cost, p, hot):
        vals = [f'{r:g}', f'{cost:g}', f'{p:.0%}']
        return {**{f'l{k}': {'o': 1, 'fill': YELLOW if k in hot else WHITE} for k in range(3)},
                **{f'v{k}': {'o': 1, 'text': vals[k], 'fill': YELLOW if k in hot else WHITE} for k in range(3)}}

    sc.change(bi(f'A made-up robot. The careful way earns {rc:g} points a trip and never causes damage.',
                 f'虚构的机器人。小心的走法每趟得 {rc:g} 分，从不造成损失。'),
              {'head': {'o': 1}, **tiles(0), 'k1': {'o': 1, 'fill': YELLOW, 'text': bi('■ careful trip', '■ 小心走')}, **stats(rc, 0, 0, (0,))})
    sc.change(bi(f'The fast way earns {rf:g}, but 1 trip in 10 crashes, with damage {COST}.',
                 f'快的走法得 {rf:g} 分，但 10 趟里有 1 趟出事，损失 {COST}。'),
              {**tiles(20, 2), 'k1': {'fill': BLUE}, 'k2': {'o': 1, 'fill': YELLOW, 'text': bi('■ fast trip · ✕ crash', '■ 快走 · ✕ 事故')}, **stats(rf, pf * COST, pf, (1, 2))})
    sc.change(bi(f'Our rule: average damage at most {pm * COST:g}. So use each way for half of the trips.',
                 f'规定：平均损失最多 {pm * COST:g}。那就两种走法各用一半的趟数。'),
              {**tiles(10, 1), 'k1': {'fill': YELLOW}, **stats(rm, pm * COST, pm, (1,))})
    sc.change(bi(f'The points rise to {rm:g} and the rule is met. Yet on average 1 trip in 20 still crashes.',
                 f'得分升到 {rm:g}，规定也达标了。可是平均每 20 趟仍有 1 趟出事故。'),
              {'t19': {'fill': YELLOW}, 'k1': {'fill': BLUE}, 'k2': {'fill': PURPLE}, **stats(rm, pm * COST, pm, (0, 2))})
    sc.change(bi('So in this example a limit on the average is met, while some trips still end badly.',
                 '所以在这个例子里，平均值达标了，个别行程照样会出事。'),
              {'t19': {'fill': RED}, **stats(rm, pm * COST, pm, ())})
    return sc


print(json.dumps({'budget-mixture-frontier': scene().write(OUT, 'budget-mixture-frontier')}))
