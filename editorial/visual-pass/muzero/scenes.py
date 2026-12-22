import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'muzero'
ns = article_ns('muzero')
run = ns['train'](0)
route = lambda k: run[k]['sequences'][0]
after, before = route('after'), route('before')
r1, r2 = after['predicted_rewards']
end, total, real = after['predicted_terminal_value'], after['predicted_return'], after['real_return']
g = ns['GAMMA']
assert after['actions'] == [0, 0] and abs(r1 + g * r2 + g * g * end - total) < 1e-9
assert max(run['after']['sequences'], key=lambda s: s['real_return']) == after
f = lambda v: f'{v:.2f}'.replace('-0.00', '0.00').replace('-', '−')


def scene():
    sc = Scene(bi('Thinking ahead without touching the game', '不碰真游戏，也能往后想'), h=290)

    def box(i, x, y, w, top, low, color=DIM):
        sc.rect(f'{i}', x, y, w, 56, fill='#172136', stroke=color, sw=1.4, rx=7, o=0)
        sc.text(f'{i}-a', x + w / 2, y + 22, top, size=13, fill=GREY, weight=700, o=0)
        sc.text(f'{i}-b', x + w / 2, y + 44, low, size=14, fill=WHITE, weight=700, o=0)

    box('screen', 14, 12, 110, bi('game screen', '游戏画面'), bi('start', '起点'))
    box('s0', 160, 12, 226, bi('its own short notes', '它自己的简短笔记'), bi('8 numbers', '8 个数'))
    sc.arrow('a0', 126, 40, 156, 40, o=0)
    box('m1', 14, 104, 110, bi('imagine A', '想象走 A'), bi(f'points {f(r1)}', f'得分 {f(r1)}'))
    box('m2', 145, 104, 110, bi('imagine A', '想象走 A'), bi(f'points {f(r2)}', f'得分 {f(r2)}'))
    box('m3', 276, 104, 110, bi('what is left', '后面还有'), bi(f'points {f(end)}', f'得分 {f(end)}'))
    sc.arrow('a1', 200, 70, 72, 100, o=0)
    sc.arrow('a2', 126, 132, 142, 132, o=0)
    sc.arrow('a3', 257, 132, 273, 132, o=0)
    box('guess', 70, 196, 124, bi('imagined total', '想象的总分'), f(total), TEAL)
    box('real', 206, 196, 124, bi('real score', '真实得分'), f'{real:.1f}', BLUE)

    def on(*ids, color=None):
        out = {}
        for i in ids:
            out[i] = {'o': 1, **({'stroke': color} if color else {})}
            out[f'{i}-a'] = {'o': 1}
            out[f'{i}-b'] = {'o': 1, **({'fill': color} if color else {})}
        return out

    def off(*ids):
        return {k: v for i in ids for k, v in {i: {'stroke': DIM}, f'{i}-b': {'fill': WHITE}}.items()}

    sc.change(bi(f'A tiny game of two moves. The best way, A then A, really scores {real:.1f}. Can a computer see that just by imagining?',
                 f'一个只走两步的小游戏。最好的走法是先 A 再 A，实际得 {real:.1f} 分。电脑光靠想象能看出来吗？'),
              {**on('screen'), **on('real', color=YELLOW)})
    sc.change(bi('This small MuZero, already trained, turns the start screen into its own short notes: 8 numbers.',
                 '这个训练好的迷你 MuZero，先把起点画面变成自己的简短笔记：8 个数。'),
              {**off('real'), **on('s0', color=YELLOW), 'a0': {'o': 1}})
    sc.change(bi('It imagines move A. A learned rule turns the notes into new notes and guesses the points won: about 0.',
                 '它想象走一步 A：学来的规则把笔记改成新笔记，并猜这一步得多少分：大约 0。'),
              {**off('s0'), **on('m1', color=YELLOW), 'a1': {'o': 1}})
    sc.change(bi(f'It imagines A again, without touching the real game. It guesses {f(r2)} points, and almost nothing after that.',
                 f'它再想象一步 A，全程不碰真游戏。它猜这步得 {f(r2)} 分，之后几乎没有分了。'),
              {**off('m1'), **on('m2', color=YELLOW), **on('m3'), 'a2': {'o': 1}, 'a3': {'o': 1}})
    sc.change(bi(f'Add up the guesses, counting later ones a bit less: {f(total)}. That is close to the real {real:.1f}.',
                 f'把猜的分加起来（越晚的分打一点折扣）：{f(total)}。和真实的 {real:.1f} 很接近。'),
              {**off('m2'), **on('guess', color=YELLOW)})
    sc.change(bi(f'Before training, the same sum said only {f(before["predicted_return"])}. Playing the real game taught the imagined one, in this small run.',
                 f'训练前，同样的加法只得出 {f(before["predicted_return"])}。在这个小例子里，是真玩游戏教会了它想象。'),
              {'guess': {'stroke': YELLOW}, 'guess-b': {'fill': YELLOW, 'text': bi(f'{f(before["predicted_return"])} → {f(total)}', f'{f(before["predicted_return"])} → {f(total)}')}})
    return sc


print(json.dumps({'imagined-moves': scene().write(OUT, 'imagined-moves')}))
