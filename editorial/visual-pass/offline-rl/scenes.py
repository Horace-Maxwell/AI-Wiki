import json, sys

sys.path.insert(0, __file__.rsplit("/", 4)[0] + "/scripts")
from animkit import *

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'offline-rl'
ns = article_ns('offline-rl')
exit_, good, bad = (ns['real_value'](p) for p in ([0, 0], [1, 0], [1, 1]))
assert (round(exit_, 2), round(good, 2), round(bad, 2)) == (0.4, 0.9, -1.8)
start = 2.0                      # the untried move keeps this starting guess
trusted = 0.9 * start
m = lambda v: f'{v:g}'.replace('-', '−')


def scene():
    sc = Scene(bi('The danger of a move nobody tried', '没人试过的那一步有多危险'), h=300)

    def box(i, x, y, w, top, low, c=DIM):
        sc.rect(i, x, y, w, 56, fill='#172136', stroke=c, sw=1.5, rx=8, o=0)
        sc.text(f'{i}-a', x + w / 2, y + 23, top, size=13, fill=GREY, weight=700, o=0)
        sc.text(f'{i}-b', x + w / 2, y + 45, low, size=14, weight=700, o=0)

    box('door', 12, 96, 96, bi('door', '门口'), bi('start', '起点'))
    box('exit', 150, 30, 110, bi('walk out', '直接走'), bi(f'{m(exit_)} points', f'{m(exit_)} 分'))
    box('room', 150, 160, 96, bi('go in', '进去'), bi('0 points', '0 分'))
    box('red', 282, 110, 106, bi('red button', '红按钮'), bi('1 point', '1 分'))
    box('blue', 282, 200, 106, bi('blue button', '蓝按钮'), bi('never tried', '从没按过'))
    sc.arrow('e1', 110, 110, 146, 66, o=0)
    sc.arrow('e2', 110, 138, 146, 180, o=0)
    sc.arrow('e3', 248, 176, 278, 146, o=0)
    sc.arrow('e4', 248, 200, 278, 222, o=0)
    sc.text('think', 200, 284, ' ', size=14, weight=700, o=0)

    def on(*ids, c=None):
        out = {}
        for i in ids:
            out[i] = {'o': 1, **({'stroke': c} if c else {})}
            out[f'{i}-a'] = {'o': 1}
            out[f'{i}-b'] = {'o': 1, **({'fill': c} if c else {})}
        return out

    off = lambda *ids: {k: v for i in ids for k, v in {i: {'stroke': DIM}, f'{i}-b': {'fill': WHITE}}.items()}
    say = lambda t, c=YELLOW: {'think': {'o': 1, 'text': t, 'fill': c}}
    sc.change(bi('A made-up game, learned only from old records. Nobody can play it again while learning.',
                 '一个虚构的游戏，只能从旧记录里学。学习时不能再去玩它。'),
              {**on('door', 'exit', 'room', c=YELLOW), 'e1': {'o': 1}, 'e2': {'o': 1}})
    sc.change(bi('The records show the red button. Nobody ever pressed the blue one, so what it does is unknown.',
                 '记录里有人按过红按钮。蓝按钮从没人按过，按了会怎样谁也不知道。'),
              {**off('door', 'exit', 'room'), **on('red'), **on('blue', c=YELLOW), 'e3': {'o': 1}, 'e4': {'o': 1}})
    sc.change(bi(f'The computer still holds its starting guess of {m(start)} for blue. So going in looks worth {m(trusted)}, as later points count a bit less.',
                 f'电脑对蓝按钮还留着最初的猜测 {m(start)} 分。算上越晚的分打折扣，“进去”看起来值 {m(trusted)} 分。'),
              {'blue-b': {'text': bi(f'guess: {m(start)}', f'猜：{m(start)}'), 'fill': YELLOW}, 'room': {'stroke': YELLOW},
               **say(bi(f'looks like: go in {m(trusted)}, walk out {m(exit_)}', f'看起来：进去 {m(trusted)}，走开 {m(exit_)}'))})
    sc.change(bi(f'Trusting it, the computer goes in and presses blue. In the real game that ends at {m(bad)} points.',
                 f'电脑信了它，进去按了蓝按钮。在真正的游戏里，结果是 {m(bad)} 分。'),
              {'blue': {'stroke': RED}, 'blue-b': {'text': bi('really: −2', '实际：−2'), 'fill': RED}, 'e4': {'stroke': YELLOW},
               'e2': {'stroke': YELLOW}, **say(bi(f'really got: {m(bad)}', f'实际拿到：{m(bad)}'), RED)})
    sc.change(bi(f'The fix: do not rely on moves the records never tried. Then the choice is red, worth {m(good)}.',
                 f'补救办法：记录里没试过的走法，不要指望它。那就选红按钮，值 {m(good)} 分。'),
              {'blue': {'stroke': DIM, 'o': 0.4}, 'blue-a': {'o': 0.4}, 'blue-b': {'o': 0.4, 'fill': WHITE}, 'e4': {'stroke': GREY, 'o': 0.4},
               'red': {'stroke': YELLOW}, 'red-b': {'fill': YELLOW}, 'e2': {'stroke': TEAL}, 'e3': {'stroke': TEAL},
               'room': {'stroke': TEAL}, **say(bi(f'go in, press red: {m(good)}', f'进去按红按钮：{m(good)}'), TEAL)})
    sc.change(bi('A guess about something never seen is not evidence. Learning from records has to be careful there.',
                 '对从没见过的事情所做的猜测，不能当证据。只靠记录学习时，这里要格外小心。'),
              {'red': {'stroke': TEAL}, 'red-b': {'fill': TEAL}})
    return sc


print(json.dumps({'the-untried-button': scene().write(OUT, 'the-untried-button')}))
