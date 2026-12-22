import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('maximum-entropy-rl')
ALPHAS = (0.01, 0.1, 1.0)
sol = {a: ns['solve'](a) for a in ALPHAS}
stay = {a: round(100 * sol[a]['policy'][0][0]) for a in ALPHAS}
soft = {a: sol[a]['value'][0] for a in ALPHAS}


def game_points(p):
    """Discounted points the game itself pays when the first state stays with chance p (no bonus)."""
    return (0.2 * p + (1 - p) * 0.9 * 0.4) / (1 - 0.9 * p - 0.81 * (1 - p))


pts = {a: game_points(sol[a]['policy'][0][0]) for a in ALPHAS}
best_stay, best_go = game_points(1.0), 0.9 * (0.4 + 0.9 * game_points(1.0))
assert abs(best_stay - 2) < 1e-9 and abs(best_go - 1.98) < 1e-9

OUT = R / 'public' / 'anim' / 'maximum-entropy-rl'
NAME = 'bonus-keeps-both-choices'
GX, GY, S = [34, 234], 92, 13


def spot(side, k):
    return GX[side] + (k % 10) * S, GY + (k // 10) * S


def scene():
    sc = Scene(bi('A bonus for keeping both choices', '给“两条路都试试”发奖励'), h=306)
    for side, (name, pay) in enumerate(((bi('stay', '留下'), bi('0.2 now', '马上得 0.2')),
                                        (bi('leave', '离开'), bi('0 now, 0.4 next', '先得 0，下一步 0.4')))):
        cx = GX[side] + 65
        sc.rect(f'box{side}', GX[side] - 12, 10, 154, 52, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
        sc.text(f'name{side}', cx, 31, name, size=15, fill=WHITE, weight=700, o=0)
        sc.text(f'pay{side}', cx, 53, pay, size=13, fill=GREY, o=0)
        sc.text(f'n{side}', cx, 82, '', size=14, fill=YELLOW, weight=700, o=0)
    for k in range(100):
        x, y = spot(0, k)
        sc.circle(f'd{k}', x + 5, y + 5, 4.5, fill=BLUE, o=0)
    sc.text('soft', 200, 250, '', size=14, fill=TEAL, weight=700, o=0)
    sc.text('game', 200, 278, '', size=14, fill=WHITE, weight=700, o=0)

    def dots(n):
        out = {}
        for k in range(100):
            side, j = (0, k) if k < n else (1, k - n)
            x, y = spot(side, j)
            out[f'd{k}'] = {'o': 1, 'cx': x + 5, 'cy': y + 5, 'fill': BLUE if side == 0 else PURPLE}
        for side, m in ((0, n), (1, 100 - n)):
            out[f'n{side}'] = {'o': 1, 'text': bi(f'{m} of 100 times', f'100 次里 {m} 次'), 'fill': YELLOW}
        return out

    def scores(a):
        return {'soft': {'o': 1, 'text': bi(f'score with bonus: {soft[a]:.2f}', f'含奖励的分数：{soft[a]:.2f}'), 'fill': YELLOW},
                'game': {'o': 1, 'text': bi(f'points the game pays: {pts[a]:.2f}', f'游戏真正给的分：{pts[a]:.2f}')}}

    cards = {f'{k}{s}': {'o': 1} for s in (0, 1) for k in ('box', 'name', 'pay')}
    sc.change(bi('A made-up game with two moves at the start: stay and get paid now, or leave and get paid next step.',
                 '虚构小游戏：起点有两个走法，留下马上有分，离开则下一步才有分。'),
              {**cards, 'box0': {'o': 1, 'stroke': YELLOW}, 'box1': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi(f'Over the long run, staying is worth {best_stay:.0f} and leaving {best_go:.2f}. Chasing points alone means always staying.',
                 f'长远算下来，留下值 {best_stay:.0f}，离开值 {best_go:.2f}。只看分数，就永远选留下。'),
              {'box0': {'stroke': YELLOW}, 'box1': {'stroke': DIM}, **dots(100),
               'game': {'o': 1, 'text': bi(f'points the game pays: {best_stay:.2f}', f'游戏真正给的分：{best_stay:.2f}'), 'fill': YELLOW}})
    sc.change(bi(f'Now add a small bonus for not always doing the same thing. Leaving gets tried too: {100 - stay[0.01]} times in 100.',
                 f'现在加一点小奖励：别老做同一件事。于是 100 次里有 {100 - stay[0.01]} 次选离开。'),
              {'box0': {'stroke': DIM}, **dots(stay[0.01]), **scores(0.01), 'game': {**scores(0.01)['game'], 'fill': WHITE}})
    sc.change(bi(f'Make the bonus ten times bigger. The two moves are now picked almost equally: {stay[0.1]} and {100 - stay[0.1]}.',
                 f'把奖励调大十倍，两种走法几乎一样常选：{stay[0.1]} 比 {100 - stay[0.1]}。'),
              {**dots(stay[0.1]), **scores(0.1)})
    sc.change(bi(f'Ten times bigger again: close to a coin flip. The score with bonus jumps to {soft[1.0]:.2f}.',
                 f'再调大十倍，就几乎像抛硬币了。含奖励的分数跳到 {soft[1.0]:.2f}。'),
              {**dots(stay[1.0]), **scores(1.0)})
    sc.change(bi('But the game did not get richer: it pays a little less. In this game the bonus buys variety, not points.',
                 '可游戏给的分并没变多，反而少了一点。在这个游戏里，奖励换来的是多样，不是分数。'),
              {'soft': {'fill': TEAL}, 'game': {'fill': YELLOW}, 'n0': {'fill': WHITE}, 'n1': {'fill': WHITE}})
    return sc


print(json.dumps({NAME: scene().write(OUT, NAME)}))
