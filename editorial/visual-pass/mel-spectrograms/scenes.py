import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('mel-spectrograms')
bk = ns['bank']()
B, edges = bk['matrix'], [float(e) for e in bk['edges']]
STEP = 62.5
tones = {'a': 3, 'b': 8, 'c': 48, 'd': 53}                      # frequency bin numbers
hz = {k: int(v * STEP) for k, v in tones.items()}
out_ = {k: [float(x) for x in B[:, v]] for k, v in tones.items()}
lit = {k: [i for i, x in enumerate(w) if x > 1e-9] for k, w in out_.items()}
assert lit['a'] == [0] and lit['b'] == [0, 1] and lit['c'] == lit['d'] == [5]
top = max(max(w) for w in out_.values())

OUT = R / 'public' / 'anim' / 'mel-spectrograms'
NAME = 'high-notes-share-a-band'


def X(f):
    return 24 + f / 4000 * 352


BASE, PH = 122, 80
COL = [BLUE, TEAL, PURPLE, BLUE, TEAL, PURPLE]


def scene():
    sc = Scene(bi('Why Mel bands blur high notes together', '为什么高音在 Mel 频带里难分清'), h=300)
    sc.line('ax', X(0), BASE, X(4000), BASE, stroke=GREY, width=1.5, o=0)
    for f in (0, 1000, 2000, 3000, 4000):
        sc.line(f'tk{f}', X(f), BASE, X(f), BASE + 5, stroke=GREY, width=1.2, o=0)
        sc.text(f'tl{f}', min(370, max(30, X(f))), BASE + 21, f'{f} Hz' if f == 4000 else str(f), size=13, fill=GREY, o=0)
    for i in range(6):
        l, c, r = edges[i], edges[i + 1], edges[i + 2]
        sc.path(f'tri{i}', f'M{X(l):.1f} {BASE}L{X(c):.1f} {BASE - PH}L{X(r):.1f} {BASE}', stroke=COL[i], width=2, o=0)
    sc.line('n1', X(hz['a']), BASE, X(hz['a']), 30, stroke=YELLOW, width=3, o=0)
    sc.line('n2', X(hz['b']), BASE, X(hz['b']), 30, stroke=YELLOW, width=3, o=0)
    sc.text('h1', 24, 20, '', size=13, fill=YELLOW, weight=700, anchor='start', o=0)
    base2 = 248
    for row, x0 in (('p', 24), ('q', 214)):
        sc.text(f'{row}t', x0 + 80, 174, '', size=13, fill=WHITE, weight=700, o=0)
        sc.line(f'{row}ax', x0, base2, x0 + 160, base2, stroke=GREY, width=1.3, o=0)
        for i in range(6):
            sc.rect(f'{row}b{i}', x0 + 5 + i * 26, base2 - 1, 20, 1, fill=COL[i], rx=0, o=0)
            sc.text(f'{row}n{i}', x0 + 15 + i * 26, base2 + 18, str(i + 1), size=13, fill=GREY, o=0)
    sc.text('foot', 200, 290, bi('lower boxes: what each of the 6 bands reports', '下面两格：6 个频带各自报出的数'), size=13, fill=GREY, o=0)

    def card(row, k):
        res = {f'{row}t': {'o': 1, 'fill': YELLOW, 'text': bi(f'note at {hz[k]} Hz', f'{hz[k]} Hz 的音')}, f'{row}ax': {'o': 1}, 'foot': {'o': 1}}
        for i in range(6):
            h = max(1, out_[k][i] / top * 56)
            res[f'{row}b{i}'] = {'o': 1 if out_[k][i] > 1e-9 else 0, 'y': base2 - h, 'height': h}
            res[f'{row}n{i}'] = {'o': 1}
        return res

    def notes(k1, k2):
        return {'n1': {'o': 1, 'x1': X(hz[k1]), 'x2': X(hz[k1])}, 'n2': {'o': 1, 'x1': X(hz[k2]), 'x2': X(hz[k2])},
                'h1': {'o': 1, 'text': bi(f'two notes: {hz[k1]} and {hz[k2]} Hz', f'两个音：{hz[k1]} 和 {hz[k2]} Hz')}}

    axis = {'ax': {'o': 1}, **{f'{p}{f}': {'o': 1} for p in ('tk', 'tl') for f in (0, 1000, 2000, 3000, 4000)}}
    sc.change(bi('Sound can be split by pitch, counted in Hz: low notes on the left, high notes on the right.',
                 '声音可以按音高拆开，单位是赫兹（Hz）：左边低音，右边高音。'),
              {**axis, 'ax': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi('Six “Mel” bands, each a triangle, share this range. They are narrow for low notes and wide for high ones.',
                 '六个“Mel 频带”（三角形）分管这段范围：低音处窄，高音处宽。'),
              {'ax': {'stroke': GREY}, **{f'tri{i}': {'o': 1, 'stroke': YELLOW} for i in range(6)}})
    sc.change(bi(f'Play a low note. Only the first band hears it, so the report shows one bar.',
                 f'放一个低音。只有第一个频带听得到，报告里就一根柱子。'),
              {**{f'tri{i}': {'stroke': COL[i]} for i in range(6)}, 'n1': {'o': 1}, **card('p', 'a'),
               'h1': {'o': 1, 'text': bi(f'note: {hz["a"]} Hz', f'音：{hz["a"]} Hz')}})
    sc.change(bi('A second low note, a little higher, reaches two bands. The two reports look clearly different.',
                 '另一个稍高的低音落进两个频带。两份报告一眼就能分开。'),
              {**notes('a', 'b'), **card('q', 'b'), 'pt': {'fill': WHITE}})
    sc.change(bi('Now two high notes, about as far apart. Both reach only band 6, and only the bar height differs.',
                 '换两个间隔差不多的高音。两个都只进第六个频带，只有柱子高矮不同。'),
              {**notes('c', 'd'), **card('p', 'c'), **card('q', 'd')})
    sc.change(bi('These bands, shaped loosely after hearing, keep low detail and give up some high detail.',
                 '这种大致仿照听觉的分法，保住了低音的细节，丢掉了一些高音细节。'),
              {'pt': {'fill': WHITE}, 'qt': {'fill': WHITE}, 'h1': {'fill': WHITE}, 'tri5': {'stroke': YELLOW}})
    return sc


print(json.dumps({NAME: scene().write(OUT, NAME)}))
