import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
import itertools
ns = article_ns('seq2seq')
np = ns['np']
pairs = [(list(x), list(reversed(x))) for n in range(4) for x in itertools.product((0, 1), repeat=n)]
p = ns['initialize']()
for _ in range(700):
    _, g = ns['loss_grad'](p, pairs)
    p = {k: v - 0.3 * g[k] for k, v in p.items()}
src = [1, 0, 0]
enc = ns['encode'](p, src)
h, prev, out, mem = enc[-1], ns['BOS'], [], []
for _ in range(4):
    h, lp = ns['step'](p, h, prev)
    prev = int(np.argmax(lp))
    out.append(prev)
    mem.append(h)
assert out == [0, 0, 1, ns['EOS']] and len(enc[0]) == 8
OUT = R / 'public' / 'anim' / 'seq2seq'

sc = Scene(bi('Saying three digits backwards', '把三个数字倒着说出来'), h=310)
sc.text('il', 16, 46, bi('reads', '读入'), size=13, fill=GREY, anchor='start', o=0)
sc.text('ol', 16, 280, bi('writes', '写出'), size=13, fill=GREY, anchor='start', o=0)
for i, d in enumerate(src):
    sc.rect(f'i{i}', 96 + i * 56, 24, 42, 34, fill=CARD, stroke=DIM, sw=1.5, rx=7, o=0)
    sc.text(f'it{i}', 117 + i * 56, 47, str(d), size=18, weight=700, o=0)
sc.rect('m', 16, 80, 368, 158, fill=CARD, stroke=DIM, sw=1.3, rx=10, o=0)
sc.text('ml', 200, 101, bi('memory: 8 numbers', '记忆：8 个数'), size=13, fill=GREY, weight=700, o=0)
sc.line('z', 40, 170, 360, 170, stroke=DIM, sw=1.2, o=0)
for k in range(8):
    sc.rect(f'b{k}', 46 + k * 40, 169, 28, 2, fill=BLUE, stroke=None, rx=3, o=0)
for j, lab in enumerate([str(out[0]), str(out[1]), str(out[2]), bi('stop', '停')]):
    sc.rect(f'o{j}', 96 + j * 56, 258, 42, 34, fill=CARD, stroke=TEAL, sw=1.5, rx=7, o=0)
    sc.text(f'ot{j}', 117 + j * 56, 281, lab, size=15 if j == 3 else 18, weight=700, o=0)


def bars(v):
    d = {}
    for k in range(8):
        hh = max(2, abs(float(v[k])) * 52)
        d[f'b{k}'] = {'o': 1, 'y': 170 - hh if v[k] > 0 else 170, 'height': hh, 'fill': YELLOW}
    return d


s = {k: {'o': 1} for k in ['il', 'i0', 'i1', 'i2', 'it0', 'it1', 'it2', 'm', 'ml', 'z']}
s.update({f'b{k}': {'o': 1} for k in range(8)})
for i in range(3):
    s[f'i{i}'] = {'o': 1, 'stroke': YELLOW}
    s[f'it{i}'] = {'o': 1, 'fill': YELLOW}
sc.change(bi('A tiny program practised one job on short lists of 0s and 1s: hear them, then say them backwards.',
             '一个很小的程序只练过一件事：听一小串 0 和 1，再倒着说出来。'), s)
sc.change(bi('It reads the first digit, 1. Its whole memory is 8 numbers, drawn as bars up or down, and they change.',
             '先读第一个数字 1。它的全部记忆是 8 个数（画成上下的短柱），这时变了。'),
          {**bars(enc[1]), 'i1': {'stroke': DIM}, 'it1': {'fill': WHITE}, 'i2': {'stroke': DIM}, 'it2': {'fill': WHITE}})
sc.change(bi('Then 0, then 0. Each digit changes the same 8 numbers again. No separate list of digits is kept.',
             '接着读 0，再读 0。每个数字都把这 8 个数改一遍，并没有另外记下原串。'),
          {**bars(enc[3]), 'i0': {'stroke': DIM}, 'it0': {'fill': WHITE}, 'i1': {'stroke': YELLOW}, 'it1': {'fill': YELLOW},
           'i2': {'stroke': YELLOW}, 'it2': {'fill': YELLOW}})
dim = {f'i{i}': {'stroke': DIM, 'o': 0.25} for i in range(3)}
dim.update({f'it{i}': {'fill': WHITE, 'o': 0.25} for i in range(3)})
sc.change(bi('The input is now out of sight. Working from those numbers, it writes 0: the last digit it read.',
             '现在原串看不到了。它靠这些数写出第一个答案 0，正是最后读到的那个。'),
          {**dim, **bars(mem[0]), 'ol': {'o': 1}, 'o0': {'o': 1, 'stroke': YELLOW}, 'ot0': {'o': 1, 'fill': YELLOW}})
sc.change(bi('Each digit it writes is fed back in and changes the memory again. Out come 0, then 1.',
             '每写出一个数字，就把它送回去，记忆随之再变。接着写出 0，再写出 1。'),
          {**bars(mem[2]), 'o0': {'stroke': TEAL}, 'ot0': {'fill': WHITE}, 'o1': {'o': 1, 'stroke': YELLOW}, 'ot1': {'o': 1, 'fill': YELLOW},
           'o2': {'o': 1, 'stroke': YELLOW}, 'ot2': {'o': 1, 'fill': YELLOW}})
sc.change(bi('Last, it picks “stop” by itself. Read everything into memory, then write piece by piece.',
             '最后它自己选了“停”。这就是做法：先把整串读进记忆，再一个一个写出来。'),
          {**bars(mem[3]), 'o1': {'stroke': TEAL}, 'ot1': {'fill': WHITE}, 'o2': {'stroke': TEAL}, 'ot2': {'fill': WHITE},
           'o3': {'o': 1, 'stroke': YELLOW}, 'ot3': {'o': 1, 'fill': YELLOW}})
print(json.dumps({'read-into-memory-then-write': sc.write(OUT, 'read-into-memory-then-write')}))
