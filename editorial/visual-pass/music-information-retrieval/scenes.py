import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('music-information-retrieval')
d = ns['demo']()
query, doc = d['query_pitches'], d['document_pitches']
path, shift = d['aligned']['path'], d['aligned']['shift']
up = (12 - shift) % 12
before, after = d['without_transposition'], d['aligned']['cost_per_query_frame']
span = {i: [j for a, j in path if a == i] for i in range(4)}
assert up == 2 and [doc[span[i][0]] for i in range(4)] == [p + up for p in query]

OUT = R / 'public' / 'anim' / 'music-information-retrieval'
NAME = 'slide-and-stretch-to-match'
NAME_OF = {60: 'C', 62: 'D', 64: 'E', 65: 'F', 66: 'F♯', 67: 'G', 69: 'A'}
X0, DX = 62, 30


def Y(p):
    return 220 - (p - 60) * 17


def scene():
    sc = Scene(bi('Finding a tune played higher and slower', '调高了、放慢了，也能找到那段旋律'), h=306)
    for p in (60, 62, 64, 65, 66, 67, 69):
        sc.line(f'gl{p}', X0 - 8, Y(p), 392, Y(p), stroke=DIM, width=1, dash='2 4', o=0)
    for p in (60, 62, 64, 67, 69):
        sc.text(f'nm{p}', 30, Y(p) + 5, NAME_OF[p], size=13, fill=GREY, o=0)
    for j, p in enumerate(doc):
        sc.rect(f'd{j}', X0 + j * DX, Y(p) - 9, DX - 4, 18, fill=TEAL, rx=4, o=0)
    for i, p in enumerate(query):
        sc.rect(f'q{i}', X0 + i * DX, Y(p) - 5, DX - 4, 10, fill=YELLOW, rx=3, o=0)
    sc.text('kq', 130, 266, bi('yellow: the tune you hum', '黄色：你记得的旋律'), size=13, fill=YELLOW, o=0)
    sc.text('kd', 306, 266, bi('green: a long recording', '绿色：一段长录音'), size=13, fill=TEAL, o=0)
    sc.text('tot', 200, 296, '', size=14, fill=YELLOW, weight=700, o=0)
    sc.text('up', 200, 26, '', size=14, fill=WHITE, weight=700, o=0)

    def place(rise, stretch=False):
        out = {}
        for i, p in enumerate(query):
            a, b = (span[i][0], span[i][-1]) if stretch else (i, i)
            out[f'q{i}'] = {'o': 1, 'fill': YELLOW, 'x': X0 + a * DX, 'width': (b - a + 1) * DX - 4, 'y': Y(p + rise) - 5}
        return out

    grid = {f'gl{p}': {'o': 1} for p in (60, 62, 64, 65, 66, 67, 69)}
    grid.update({f'nm{p}': {'o': 1} for p in (60, 62, 64, 67, 69)})
    sc.change(bi('You remember a made-up tune of four notes: C, E, G, C. Higher on the picture means a higher note.',
                 '你记得一段虚构的四音旋律：C、E、G、C。图上越高，音越高。'),
              {**grid, **place(0), 'kq': {'o': 1}})
    sc.change(bi('Is it somewhere in this long recording? Compared as it is, not one of your four notes is in it.',
                 '这段长录音里有它吗？原样去比，你的几个音里面一个都没有。'),
              {**{f'd{j}': {'o': 1, 'stroke': YELLOW, 'stroke-width': 2} for j in range(len(doc))}, 'kd': {'o': 1},
               'tot': {'o': 1, 'text': bi(f'mismatch: {before:.2f} (1 is total)', f'不符程度：{before:.2f}（1 为完全不同）')}})
    sc.change(bi('The recording may be in another key. So try sliding the whole tune up or down, step by step.',
                 '录音可能换了调。那就把整段旋律一格一格地上下挪着试。'),
              {**{f'd{j}': {'stroke': 'none'} for j in range(len(doc))}, **place(1),
               'up': {'o': 1, 'text': bi('try: 1 step up', '试：升 1 格'), 'fill': YELLOW}, 'tot': {'o': 0}})
    sc.change(bi('Two steps up, the pitches appear in the recording. The speed still differs.',
                 '升两格后，这些音高在录音里都找得到了，只是快慢还不同。'),
              {**place(up), 'up': {'text': bi('try: 2 steps up', '试：升 2 格'), 'fill': YELLOW}})
    sc.change(bi('Now let each note of yours stretch over more time. All four find their places in the recording.',
                 '再允许每个音拉长一些，四个音就都在录音里找到了位置。'),
              {**place(up, True), 'up': {'text': bi('2 steps up, stretched', '升 2 格，再拉长'), 'fill': WHITE},
               'tot': {'o': 1, 'text': bi(f'mismatch: {after:.2f}', f'不符程度：{after:.2f}')}})
    sc.change(bi('Found: the same tune, higher and slower. The exact start and end can be off by a note.',
                 '找到了：同一旋律，只是更高更慢。起止位置可能差一个音。'),
              {**{f'd{j}': {'fill': '#3a4866' if j < path[0][1] or j > path[-1][1] else TEAL} for j in range(len(doc))},
               'tot': {'fill': WHITE}, 'up': {'text': bi('match found', '匹配成功'), 'fill': YELLOW}})
    return sc


print(json.dumps({NAME: scene().write(OUT, NAME)}))
