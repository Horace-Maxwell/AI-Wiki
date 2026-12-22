import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('music-generation')
p = ns['fit']()['parameters']
tune = ns['sample'](p, 0, [0], 8, seed=3)
assert tune[:4] == [0, 3, 0, 8]
odds = {n: [float(x) for x in ns['objective'](tune[:n] + [0], p, 0)['probabilities'][-1]] for n in (1, 2, 3)}
assert max(range(9), key=odds[1].__getitem__) == 8 and tune[1] == 3

OUT = R / 'public' / 'anim' / 'music-generation'
NAME = 'one-note-at-a-time'
NOTES = [bi('C', 'C'), bi('D', 'D'), bi('E♭', '降E'), bi('E', 'E'), bi('G', 'G'), bi('A', 'A'), bi('B♭', '降B'),
         bi('high C', '高音C'), bi('rest', '休止')]
BW = 44


def word(i, lang):
    return NOTES[i][lang]


def scene():
    sc = Scene(bi('A tune written one note at a time', '曲子是一个音一个音写出来的'), h=300)
    sc.text('tl', 16, 20, bi('the tune so far', '目前写出的曲子'), size=13, fill=GREY, anchor='start', o=0)
    for k in range(8):
        x = 16 + k * 46
        sc.rect(f's{k}', x, 30, 42, 36, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
        sc.text(f'st{k}', x + 21, 53, NOTES[tune[k]], size=13, fill=WHITE, weight=700, o=0)
    sc.text('ol', 200, 100, '', size=13, fill=WHITE, weight=700, o=0)
    base = 232
    for i in range(9):
        x = 4 + i * BW
        sc.rect(f'b{i}', x + 6, base - 1, 32, 1, fill=BLUE, rx=2, o=0)
        sc.text(f'bp{i}', x + 22, base - 8, '', size=13, fill=WHITE, o=0)
        sc.text(f'bn{i}', x + 22, base + 20, NOTES[i], size=13, fill=GREY, o=0)
    sc.text('foot', 200, 282, bi('bar height: chance of being next', '柱高：成为下一个音的可能性'), size=13, fill=GREY, o=0)

    def bars(n, picked=None):
        out = {'foot': {'o': 1},
               'ol': {'o': 1, 'fill': YELLOW, 'text': bi(f'choosing note {n + 1}', f'正在选第 {n + 1} 个音')}}
        for i in range(9):
            h = max(1, odds[n][i] * 260)
            out[f'b{i}'] = {'o': 1, 'y': base - h, 'height': h, 'fill': YELLOW if i == picked else BLUE}
            out[f'bp{i}'] = {'o': 1 if odds[n][i] >= .045 else 0, 'y': base - h - 7,
                             'text': bi(f'{odds[n][i]:.0%}', f'{odds[n][i]:.0%}'), 'fill': YELLOW if i == picked else WHITE}
            out[f'bn{i}'] = {'o': 1, 'fill': YELLOW if i == picked else GREY}
        return out

    def slots(n, new=None):
        out = {}
        for k in range(8):
            out[f's{k}'] = {'o': 1, 'stroke': YELLOW if k == new else DIM}
            out[f'st{k}'] = {'o': 1 if k < n else 0, 'fill': YELLOW if k == new else WHITE}
        return out

    sc.change(bi('A tiny model studied two short made-up tunes. We give it a first note, C, and ask it to go on.',
                 '一个很小的模型学过两段虚构短曲。给它第一个音 C，让它接着写。'), {'tl': {'o': 1}, **slots(1, 0)})
    sc.change(bi('It does not write the whole tune at once. First it rates every choice for the second note.',
                 '它不是一下写完整首。先给第二个音的每个选项估一个可能性。'), {**slots(1, 1), **bars(1)})
    sc.change(bi('Then it draws one by chance, favouring tall bars. It drew E, although a rest was a bit likelier.',
                 '然后按可能性抽一个，柱子越高越容易中。抽到 E，虽然休止的可能略大。'), {**slots(2, 1), **bars(1, tune[1])})
    sc.change(bi('E joins the tune, and the chances are worked out again. Now C leads. It drew C.',
                 'E 进入曲子后，可能性重新计算。这次 C 领先，抽到的也是 C。'), {**slots(3, 2), **bars(2, tune[2])})
    sc.change(bi('Again the chances change with what came before. This time the draw is a rest: a short silence.',
                 '可能性又随前面的内容改变。这次抽到休止，也就是停一下。'), {**slots(4, 3), **bars(3, tune[3])})
    sc.change(bi('Repeating this gives eight notes. Each one was chosen after looking at the notes before it.',
                 '这样重复下去得到八个音。每个音都是看过前面的音之后才选的。'),
              {**slots(8), **{f'st{k}': {'o': 1, 'fill': YELLOW} for k in range(4, 8)}, 'ol': {'text': bi('eight notes', '八个音'), 'fill': WHITE},
               **{f'b{i}': {'o': 0} for i in range(9)}, **{f'bp{i}': {'o': 0} for i in range(9)}, **{f'bn{i}': {'o': 0} for i in range(9)},
               'foot': {'o': 0}})
    sc.change(bi('That is how this model makes music. Copying a pattern well does not promise a good tune.',
                 '这个模型就是这样写曲的。学会照样子接，不保证写得好听。'),
              {**{f's{k}': {'stroke': TEAL} for k in range(8)}, **{f'st{k}': {'fill': WHITE} for k in range(8)},
               'ol': {'text': bi('note → chances → pick → repeat', '看前面 → 估可能 → 抽一个 → 重复'), 'fill': YELLOW}})
    return sc


print(json.dumps({NAME: scene().write(OUT, NAME)}))
