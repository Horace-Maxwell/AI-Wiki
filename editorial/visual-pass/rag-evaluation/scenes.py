import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('rag-evaluation')
wilson = ns['wilson']

samples = [(8, 10), (16, 20), (40, 50), (80, 100)]
ivs = [(k, n, wilson(k, n)[0], wilson(k, n)[1]) for k, n in samples]

OUT = R / 'public' / 'anim' / 'rag-evaluation'
dims = {}


def scene_wilson_narrowing():
    widths = [hi - lo for _, _, lo, hi in ivs]
    w0, w1, w2, w3 = widths
    sc = Scene(bi('Why 80% means less on 10 than 100 queries',
                  '同样 80%，样本越少区间越宽'), h=296)

    # Number line [0.4, 1.0]
    lx, rx, ny = 36, 364, 108
    lo_x, hi_x = 0.40, 1.00
    def X(v):
        return lx + (v - lo_x) / (hi_x - lo_x) * (rx - lx)

    sc.text('n-hdr', 200, 24, bi('8 of 10 correct (80%)', '10 题对 8 题（80%）'),
            size=14, color=YELLOW, weight=700, o=0)

    # Axis line and ticks
    sc.line('axis', lx, ny, rx, ny, color=GREY, sw=1.5, o=0)
    for t in (0.4, 0.6, 0.8, 1.0):
        sc.line(f'tk-{int(t*10)}', X(t), ny - 6, X(t), ny + 6, color=GREY, sw=1.4, o=0)
        sc.text(f'tl-{int(t*10)}', X(t), ny + 24, f'{t:.1f}', size=13, color=GREY, o=0)

    # Animated Wilson interval bar + end caps + fixed 0.80 center dot
    sc.line('iv-bar', X(ivs[0][2]), ny, X(ivs[0][3]), ny, color=YELLOW, sw=8.0, o=0)
    sc.line('cap-l', X(ivs[0][2]), ny - 12, X(ivs[0][2]), ny + 12, color=YELLOW, sw=2.4, o=0)
    sc.line('cap-r', X(ivs[0][3]), ny - 12, X(ivs[0][3]), ny + 12, color=YELLOW, sw=2.4, o=0)
    sc.circle('pt-80', X(0.8), ny, 6.0, fill=BLUE, o=0)

    # Endpoint labels above caps
    sc.text('lbl-l', X(ivs[0][2]), ny - 20, f'{ivs[0][2]:.2f}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('lbl-r', X(ivs[0][3]), ny - 20, f'{ivs[0][3]:.2f}', size=13, color=YELLOW, weight=700, o=0)

    # Width readout card below axis
    sc.rect('card', 84, 152, 232, 64, fill='#172136', stroke=DIM, sw=1.2, rx=8, o=0)
    sc.text('w-hdr', 200, 174, bi('95% Wilson interval width', '95% Wilson 区间宽度'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('w-val', 200, 202, f'{w0:.2f}', size=16, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 242, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 242 + 19 + 5,
            bi('Same 80% rate: more queries narrow the range',
               '同样 80% 正确率，独立样本越多不确定区间越窄'),
            size=13, color=YELLOW, weight=700, o=0)

    def frame(idx, final=False):
        k, n, lo, hi = ivs[idx]
        w_cur = widths[idx]
        col = TEAL if final else YELLOW
        return {
            'n-hdr': {'o': 1, 'text': bi(f'{k} of {n} correct (80%)', f'{n} 题对 {k} 题（80%）'), 'fill': WHITE if final else YELLOW},
            'iv-bar': {'o': 1, 'x1': X(lo), 'x2': X(hi), 'stroke': col},
            'cap-l': {'o': 1, 'x1': X(lo), 'x2': X(lo), 'stroke': col},
            'cap-r': {'o': 1, 'x1': X(hi), 'x2': X(hi), 'stroke': col},
            'lbl-l': {'o': 1, 'x': X(lo), 'text': f'{lo:.2f}', 'fill': col},
            'lbl-r': {'o': 1, 'x': X(hi), 'text': f'{hi:.2f}', 'fill': col},
            'w-val': {'o': 1, 'text': f'{w_cur:.2f}', 'fill': col},
        }

    # Step 1: 8 / 10
    s1 = {'axis': {'o': 1}, 'pt-80': {'o': 1}, 'card': {'o': 1}, 'w-hdr': {'o': 1}}
    for t in (4, 6, 8, 10):
        s1[f'tk-{t}'] = {'o': 1}
        s1[f'tl-{t}'] = {'o': 1}
    s1.update(frame(0))
    sc.change(bi(f'Made-up test: 8 of 10 answers are right. The true success rate could plausibly be anywhere from {ivs[0][2]:.2f} to {ivs[0][3]:.2f}.',
                 f'虚构测试：10 题答对 8 题。真实正确率大致可能在 {ivs[0][2]:.2f} 到 {ivs[0][3]:.2f} 之间。'), s1)

    # Step 2: 16 / 20
    sc.change(bi(f'Keep the same 80% but ask 20 questions, each independent: the range narrows to {ivs[1][2]:.2f} to {ivs[1][3]:.2f}.',
                 f'正确率仍是 80%，但改测 20 道互相独立的题：范围收窄到 {ivs[1][2]:.2f} 至 {ivs[1][3]:.2f}。'), frame(1))

    # Step 3: 40 / 50
    sc.change(bi(f'With 40 right out of 50, the range tightens to {ivs[2][2]:.2f} to {ivs[2][3]:.2f}.',
                 f'50 题答对 40 题时，范围进一步收窄到 {ivs[2][2]:.2f} 至 {ivs[2][3]:.2f}。'), frame(2))

    # Step 4: 80 / 100
    sc.change(bi(f'With 80 right out of 100, the range shrinks to {ivs[3][2]:.2f} to {ivs[3][3]:.2f}.',
                 f'100 题答对 80 题时，范围缩到 {ivs[3][2]:.2f} 至 {ivs[3][3]:.2f}。'), frame(3))

    # Step 5: Takeaway
    s5 = frame(3, final=True)
    s5.update({'tbar': {'o': 1}, 'ttxt': {'o': 1}})
    sc.change(bi('Saying only "80%" hides how many questions were tested. Here 10 questions leave a far wider range than 100.',
                 '只报“80%”看不出测了多少题。在这个例子里，10 题的范围比 100 题宽得多。'), s5)

    return sc


dims['wilson-narrowing'] = scene_wilson_narrowing().write(OUT, 'wilson-narrowing')
print(json.dumps(dims))
