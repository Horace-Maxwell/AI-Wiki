import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
ns = article_ns('speaker-diarization')
res = ns['demo']()
vec, clus = res['embeddings'], res['clustering']
assert clus['labels'] == [0, 0, 1, 1, 2] and [m['left'] + m['right'] for m in clus['merges']] == [[0, 1], [2, 3]]
OUT = R / 'public' / 'anim' / 'speaker-diarization'
COL = [BLUE, TEAL, PURPLE]
TX = lambda i: 24 + i * 72
PX = lambda v: 200 + v[0] * 110
PY = lambda v: 168 - v[1] * 62
LAB = [(20, 4), (20, 6), (22, 0), (-22, 0), (0, -16)]

sc = Scene(bi('Sorting voice clips by speaker', '按说话人给声音片段归组'), h=318)
sc.text('tl', 200, 22, bi('one recording, cut into short clips', '一段录音，切成几小段'), size=13, fill=GREY, o=0)
for i in range(5):
    sc.rect(f'c{i}', TX(i), 32, 66, 34, fill=CARD, stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text(f'ct{i}', TX(i) + 33, 54, str(i + 1), size=15, weight=700, o=0)
sc.rect('plot', 24, 82, 352, 172, fill=CARD, stroke=DIM, sw=1, rx=8, o=0)
sc.text('pl', 36, 100, bi('voice sketches', '声音特征图'), size=13, fill=GREY, anchor='start', o=0)
sc.circle('origin', 200, 168, 3, fill=GREY, o=0)
for i, v in enumerate(vec):
    sc.line(f'l{i}', 200, 168, PX(v), PY(v), stroke=DIM, sw=1.5, o=0)
for i, v in enumerate(vec):
    sc.circle(f'p{i}', PX(v), PY(v), 7, fill=GREY, o=0)
    sc.text(f'pn{i}', PX(v) + LAB[i][0], PY(v) + LAB[i][1] + 5, str(i + 1), size=13, o=0)
for g, label in enumerate([bi('speaker 1', '说话人 1'), bi('speaker 2', '说话人 2'), bi('speaker 3', '说话人 3')]):
    sc.text(f'sp{g}', [84, 200, 320][g], 280, label, size=14, fill=COL[g], weight=700, o=0)
sc.text('end', 200, 308, bi('who spoke when, without any names', '知道谁在何时说话，却不知道姓名'), size=13, fill=YELLOW, weight=700, o=0)
s = {'tl': {'o': 1}}
for i in range(5):
    s[f'c{i}'] = {'o': 1, 'stroke': YELLOW}
    s[f'ct{i}'] = {'o': 1}
sc.change(bi('A recording is cut into five short clips. We want to know which clips share a speaker.',
             '一段录音切成五小段。想知道哪几段是同一个人说的。'), s)
s = {f'c{i}': {'stroke': DIM} for i in range(5)}
s.update({'plot': {'o': 1}, 'pl': {'o': 1, 'fill': YELLOW}, 'origin': {'o': 1}})
for i in range(5):
    s.update({f'l{i}': {'o': 1}, f'p{i}': {'o': 1, 'fill': YELLOW}, f'pn{i}': {'o': 1}})
sc.change(bi('Each clip gets a voice sketch, here two made-up numbers, drawn as a point. Similar voices point the same way.',
             '每段得到一个声音特征（这里是两个虚构的数），画成一个点。声音越像，指的方向越近。'), s)
join = lambda a, c: {**{f'{k}{i}': {'fill': c} for i in a for k in ('p',)}, **{f'l{i}': {'stroke': c} for i in a},
                     **{f'c{i}': {'stroke': c} for i in a}}
s = {f'p{i}': {'fill': GREY} for i in range(5)}
s.update(join((0, 1), YELLOW))
s['pl'] = {'fill': GREY}
sc.change(bi('The program joins the two most alike groups first: clips 1 and 2 point almost the same way.',
             '程序总是先合并最像的两组：第 1 段和第 2 段指的方向几乎一样。'), s)
s = join((0, 1), COL[0])
s.update(join((2, 3), YELLOW))
sc.change(bi('Then the next closest pair: clips 3 and 4. Each group is taken to be one voice.',
             '接着是次近的一对：第 3 段和第 4 段。每一组当作同一个声音。'), s)
s = join((2, 3), COL[1])
s.update(join((4,), YELLOW))
sc.change(bi('Joining stops when what is left is too different. Clip 5 points elsewhere, so it stays alone.',
             '剩下的差别太大时就停手。第 5 段指向别处，于是单独成组。'), s)
s = join((4,), COL[2])
for g in range(3):
    s[f'sp{g}'] = {'o': 1}
for i, g in enumerate(clus['labels']):
    s[f'c{i}'] = {'stroke': COL[g]}
    s[f'ct{i}'] = {'fill': COL[g]}
s['end'] = {'o': 1}
sc.change(bi('Colour the clips by group: three speakers. The program knows who spoke when, but not their names.',
             '按组给片段上色：共三个说话人。程序知道谁在什么时候说话，但不知道名字。'), s)
print(json.dumps({'voice-clips-into-groups': sc.write(OUT, 'voice-clips-into-groups')}))
