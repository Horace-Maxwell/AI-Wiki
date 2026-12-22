import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('wavenet')
d = ns['demo']()
params = {k: np.array(v) for k, v in d['parameters'].items()}
history = d['codes'][1:9]


def guess(codes):
    """Most likely next level and its chance, from the article's trained model."""
    p = ns['objective'](codes + [0], params)['probabilities'][-1]
    k = int(p.argmax())
    return k, round(100 * float(p[k]))


n1, c1 = guess(history)
n2, c2 = guess(history + [n1])
assert d['receptive_field'] == 8 and n1 == d['codes'][9]

OUT = R / 'public' / 'anim' / 'wavenet'
X0, STEP, BASE, U = 22, 36, 176, 7.2


def scene():
    sc = Scene(bi('Making sound one number at a time', '一个数一个数地生成声音'), h=318)
    sc.text('head', 200, 24, bi('a sound wave, written as numbers', '声波写成一串数'), size=13, fill=GREY)
    for i, v in enumerate(history + [n1, n2]):
        x = X0 + i * STEP
        sc.rect(f'b-{i}', x, BASE - max(v * U, 3), 24, max(v * U, 3), fill=BLUE, rx=3, o=0)
        sc.text(f't-{i}', x + 12, BASE - v * U - 7, str(v), size=13, weight=700, o=0)
    sc.line('base', 16, BASE, 384, BASE, stroke=DIM, width=1.5)
    sc.text('q', X0 + 8 * STEP + 12, BASE - 40, '?', size=24, fill=YELLOW, weight=700, o=0)
    end = X0 + 7 * STEP + 24
    for j, (k, en, zh) in enumerate([(2, 'layer 1 sees 2 back', '第 1 层看前 2 个'),
                                      (4, 'layer 2 sees 4 back', '第 2 层看前 4 个'),
                                      (8, 'layer 3 sees 8 back', '第 3 层看前 8 个')]):
        y = BASE + 16 + j * 30
        x = X0 + (8 - k) * STEP
        sc.line(f'r-{j}', x, y, end, y, stroke=YELLOW, width=4, o=0)
        sc.text(f'rl-{j}', end, y + 18, bi(en, zh), size=13, anchor='end', o=0)
    sc.text('out', 200, 302, bi('', ''), size=14, weight=700, o=0)

    def bars(ids, color=BLUE):
        u = {}
        for i in ids:
            u[f'b-{i}'] = {'o': 1, 'fill': color}
            u[f't-{i}'] = {'o': 1, 'fill': color if color != BLUE else WHITE}
        return u

    sc.change(bi('A sound is a long row of numbers. Here are 8 from a made-up wave, each from 0 to 15.',
                 '声音就是一长串数。这是一段虚构声波里的 8 个数，每个在 0 到 15 之间。'), bars(range(8), YELLOW))
    s = bars(range(8))
    s['q'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('WaveNet’s job: guess the next number, looking only at the ones before it.',
                 'WaveNet 的任务：只看前面的数，猜下一个数。'), s)
    s = {'r-0': {'o': 1}, 'rl-0': {'o': 1, 'fill': YELLOW}, **bars((6, 7), YELLOW)}
    sc.change(bi('It works in layers. The first layer combines the two newest numbers.',
                 '它分层工作。第一层把最新的两个数合起来看。'), s)
    s = {'r-1': {'o': 1}, 'r-2': {'o': 1}, 'rl-0': {'fill': WHITE}, 'rl-1': {'o': 1, 'fill': YELLOW},
         'rl-2': {'o': 1, 'fill': YELLOW}, **bars(range(8), YELLOW)}
    sc.change(bi('Each higher layer skips further back, so three layers already cover all 8 numbers.',
                 '越往上的层跳得越远，只要三层就能看全这 8 个数。'), s)
    s = {'q': {'o': 0}, 'rl-1': {'fill': WHITE}, 'rl-2': {'fill': WHITE}, **bars(range(8)), **bars((8,), YELLOW),
         'out': {'o': 1, 'fill': YELLOW, 'text': bi(f'next number: {n1} (chance {c1}%)', f'下一个数：{n1}（概率 {c1}%）')}}
    sc.change(bi(f'It gives every level a chance. The likeliest is {n1}, which here matches the real wave.',
                 f'它给每个可能的值一个概率。最可能的是 {n1}，和真实波形一致。'), s)
    s = {**bars((8,)), **bars((9,), YELLOW),
         'out': {'text': bi(f'then: {n2} (chance {c2}%), and so on', f'接着：{n2}（概率 {c2}%），如此继续'), 'fill': WHITE}}
    s.update({f'r-{j}': {'x1': X0 + (8 - k) * STEP + STEP, 'x2': end + STEP} for j, k in enumerate((2, 4, 8))})
    s.update({f'rl-{j}': {'x': end + STEP} for j in range(3)})
    sc.change(bi('The new number joins the row, the window slides on, and it guesses again. That makes sound.',
                 '新数接到队尾，窗口向前挪，再猜下一个。声音就这样生成出来。'), s)
    return sc


name = json.loads((Path(__file__).parent / 'placement.json').read_text())[0]['name']
print(json.dumps({name: scene().write(OUT, name)}))
