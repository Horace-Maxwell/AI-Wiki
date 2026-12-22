import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('wav2vec')
d = ns['demo']()
target = d['quantized']['features']
context = np.array(d['context'])
chance = {}
for step in range(7):          # the article's own six updates
    out = ns['contrastive'](context, target, d['negatives'])
    chance[step] = [round(100 * float(p)) for p in out['probabilities'][0]]
    context = context - .2 * out['context_gradient']
# Candidate 0 is the true piece; show the strongest wrong one second.
order = [0] + sorted((1, 2, 3), key=lambda i: -chance[0][i])
NAMES = [bi('true piece', '真的那段'), bi('other 1', '干扰 1'), bi('other 2', '干扰 2'), bi('other 3', '干扰 3')]
c = {k: [v[i] for i in order] for k, v in chance.items()}
assert c[0][1] > c[0][0] and c[6][0] > c[6][1] and c[0][0] < c[1][0] < c[6][0]

OUT = R / 'public' / 'anim' / 'wav2vec'
BX, BL = 108, 2.4


def scene():
    sc = Scene(bi('Learning from sound without any text', '不靠文字，只从声音里学'), h=318)
    sc.text('head', 200, 22, bi('a recording, cut into short pieces', '一段录音，切成小段'), size=13, fill=GREY)
    for i in range(len(target)):          # the article's four frames
        x = 62 + i * 72
        sc.rect(f'p-{i}', x, 34, 60, 40, fill='#172136', stroke=DIM, sw=1.3, rx=5)
        for k in range(5):
            h = 6 + 24 * abs(np.sin((i * 5 + k) * 1.7))
            sc.rect(f'w-{i}-{k}', x + 8 + k * 10, 54 - h / 2, 5, float(h), fill=TEAL, rx=2)
    sc.text('hid', 92, 62, '?', size=20, fill=YELLOW, weight=700, o=0)
    sc.text('ask', 200, 106, bi('which sound was behind the “?”', '“？”挡住的是哪段声音？'), size=14, weight=700, o=0)
    for j in range(4):
        y = 130 + j * 40
        sc.text(f'n-{j}', 20, y + 16, NAMES[j], size=13, anchor='start', weight=700, o=0)
        sc.rect(f'c-{j}', BX, y, 4, 22, fill=BLUE, rx=3, o=0)
        sc.text(f'v-{j}', BX + 12, y + 16, '', size=13, anchor='start', weight=700, o=0)
    sc.text('foot', 200, 306, bi('', ''), size=14, fill=YELLOW, weight=700, o=0)

    def bars(p, hot=()):
        u = {}
        for j in range(4):
            col = YELLOW if j in hot else BLUE
            u[f'n-{j}'] = {'o': 1, 'fill': YELLOW if j in hot else WHITE}
            u[f'c-{j}'] = {'o': 1, 'width': BL * p[j], 'fill': col}
            u[f'v-{j}'] = {'o': 1, 'x': BX + BL * p[j] + 8, 'text': f'{p[j]}%', 'fill': col if j in hot else WHITE}
        return u

    hidden = (0,)
    sc.change(bi('wav2vec 2.0 studies recordings that nobody has typed out. Here is a tiny made-up one.',
                 'wav2vec 2.0 研究的是没人转写过的录音。这是一段虚构的小例子。'),
              {f'p-{i}': {'stroke': YELLOW} for i in range(len(target))})
    s = {f'p-{i}': {'stroke': YELLOW if i in hidden else DIM} for i in range(len(target))}
    s.update({**{f'w-0-{k}': {'o': 0} for k in range(5)}, 'hid': {'o': 1}, 'ask': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('It hides a piece and asks itself: judging by the sounds around it, what was there?',
                 '它先盖住一段，然后问自己：根据周围的声音，这里原来是什么？'), s)
    s = bars(c[0], (1,))
    s['ask'] = {'fill': WHITE}
    sc.change(bi(f'It must pick among four choices. At first it favours a wrong one, {c[0][1]}% against {c[0][0]}%.',
                 f'要在四个选项里挑。起初它更看好错的那个：{c[0][1]}% 对 {c[0][0]}%。'), s)
    sc.change(bi(f'It is corrected and adjusts its numbers. After one update the true piece rises to {c[1][0]}%.',
                 f'错了就改自己的参数。改一次后，真的那段升到 {c[1][0]}%。'), bars(c[1], (0,)))
    sc.change(bi(f'After six updates the true piece leads clearly: {c[6][0]}%. No transcript was needed.',
                 f'改六次后，真的那段明显领先：{c[6][0]}%。全程不需要任何文字稿。'), bars(c[6], (0,)))
    s = bars(c[6])
    s.update({'c-0': {'fill': TEAL}, **{f'w-0-{k}': {'o': 1} for k in range(5)}, 'hid': {'o': 0}, 'p-0': {'stroke': TEAL},
              'foot': {'o': 1, 'text': bi('later: a few typed examples teach it words', '之后：少量文字稿教它认字')}})
    sc.change(bi('This practice teaches what speech sounds like. Turning sound into text is learned afterwards.',
                 '这种练习让它熟悉语音是什么样子。把声音变成文字，是之后再学的。'), s)
    return sc


name = json.loads((Path(__file__).parent / 'placement.json').read_text())[0]['name']
print(json.dumps({name: scene().write(OUT, name)}))
