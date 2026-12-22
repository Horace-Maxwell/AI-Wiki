import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
step = article_ns('sarsa')['step']
q = [[2., 5.], [4., 1.], [0., 0.]]            # the article's one-update table; action 0 leaves, 1 goes on / spins
scores, targets = [5.0], []
for nxt in (1, 0, 0):                          # spin, then the door twice; the room's two scores stay fixed
    table, row = step(q, 0, 1, 0, 1, nxt, False)
    q[0][1] = table[0][1]
    scores.append(q[0][1]); targets.append(row['target'])
assert round(scores[1], 3) == 2.95 and round(targets[0], 3) == .9 and round(targets[1], 3) == 3.6

OUT = R / 'public' / 'anim' / 'sarsa'
X0, U = 40, 62


def X(v):
    return X0 + U * v


def scene():
    sc = Scene(bi('Learning from the move you really make', '按自己真正走的那一步来学'), h=300)
    sc.text('h', 20, 22, bi('a game: a hallway, then a room', '一个小游戏：先过走廊，再进房间'), size=14, fill=GREY, anchor='start', o=0)
    sc.rect('door', 40, 36, 150, 44, fill='#172136', stroke=DIM, sw=1.6, rx=8, o=0)
    sc.text('door-t', 115, 63, bi('door: worth 4', '出门：值 4 分'), size=14, o=0)
    sc.rect('wheel', 210, 36, 150, 44, fill='#172136', stroke=DIM, sw=1.6, rx=8, o=0)
    sc.text('wheel-t', 285, 63, bi('wheel: worth 1', '转盘：值 1 分'), size=14, o=0)
    sc.text('note', 200, 112, '', size=15, fill=YELLOW, weight=700, o=0)
    sc.text('s', 20, 154, bi('score for “walk down the hallway”', '“走进走廊”这一步的分数'), size=14, anchor='start', o=0)
    sc.line('axis', X(0), 222, X(5.3), 222, color=GREY, sw=1.4, o=0)
    for v in range(6):
        sc.line(f'tk{v}', X(v), 218, X(v), 226, color=GREY, sw=1.2, o=0)
        sc.text(f'tl{v}', X(v), 244, str(v), size=13, fill=GREY, o=0)
    sc.circle('aim', X(scores[0]), 222, 9, fill=BG, stroke=PURPLE, sw=3, o=0)
    sc.circle('me', X(scores[0]), 196, 11, fill=BLUE, o=0)
    sc.text('val', X(scores[0]), 178, f'{scores[0]:g}', size=16, weight=700, o=0)
    sc.text('aim-t', 200, 276, '', size=14, fill=PURPLE, o=0)

    def me(v, col):
        return {'me': {'o': 1, 'cx': X(v), 'fill': col}, 'val': {'o': 1, 'x': X(v), 'text': f'{v:.2f}', 'fill': col}}

    def aim(t, en, zh):
        return {'aim': {'o': 1, 'cx': X(t)}, 'aim-t': {'o': 1, 'text': bi(f'ring: {en} × 0.9 = {t:g}', f'圆环：{zh} × 0.9 = {t:g}')}}

    def room(pick):
        return {'door': {'o': 1, 'stroke': YELLOW if pick == 0 else DIM}, 'wheel': {'o': 1, 'stroke': YELLOW if pick == 1 else DIM}}

    sc.change(bi('A made-up game. In the room, the player usually takes the door but sometimes tries the wheel.',
                 '虚构的小游戏。进了房间，玩家通常出门，偶尔也去试一下转盘。'),
              {'h': {'o': 1}, **room(-1), 'door-t': {'o': 1}, 'wheel-t': {'o': 1, 'fill': YELLOW}, 's': {'o': 1}, 'axis': {'o': 1},
               **{f't{k}{v}': {'o': 1} for k in 'kl' for v in range(6)}, **me(scores[0], YELLOW)})
    sc.change(bi(f'This time it tries the wheel. The score moves halfway toward what that move promises: {scores[0]:g} becomes {scores[1]:.2f}.',
                 f'这次它试了转盘。分数朝这一步能带来的分值走一半：从 {scores[0]:g} 变成 {scores[1]:.2f}。'),
              {**room(1), 'wheel-t': {'fill': WHITE}, **aim(targets[0], '1', '1'), **me(scores[1], YELLOW),
               'note': {'o': 1, 'text': bi('game 1: spins the wheel', '第 1 局：转转盘')}})
    sc.change(bi(f'Next game it takes the door. Now the score moves up, halfway toward {targets[1]:g}.',
                 f'下一局它走了门。分数往上走，朝 {targets[1]:g} 走一半。'),
              {**room(0), **aim(targets[1], '4', '4'), **me(scores[2], YELLOW), 'note': {'text': bi('game 2: takes the door', '第 2 局：出门')}})
    sc.change(bi('Door again, so it climbs a bit more. Each update uses the move that was really chosen.',
                 '又走了门，分数再升一点。每次更新都用真正选中的那一步。'),
              {**me(scores[3], YELLOW), 'note': {'text': bi('game 3: takes the door', '第 3 局：出门')}})
    sc.change(bi('That is SARSA. Its scores include the price of its own experiments, not just the best possible move.',
                 '这就是 SARSA。它的分数里算进了自己试错的代价，而不是只看最好的那一步。'),
              {**room(-1), **me(scores[3], TEAL), 'note': {'text': bi('tries count too', '试错也算数'), 'fill': TEAL}})
    return sc


print(json.dumps({'sarsa-vs-q-update': scene().write(OUT, 'sarsa-vs-q-update')}))
