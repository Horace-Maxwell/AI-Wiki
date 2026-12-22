import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'vqvae'
ns = article_ns('vqvae')
d = ns['demo']()
data = [float(v) for v in ns['DATA']]
p0, p1 = ns['INITIAL'], d['parameters']
f0, f1 = ns['forward'](p0), ns['forward'](p1)
back0 = [float(p0[2] * q + p0[3]) for q in f0['quantized']]
back1 = [float(p1[2] * q + p1[3]) for q in f1['quantized']]
assert list(f0['codes']) == [0, 0, 0, 2, 2, 2] and abs(float(p1[5]) - float(p0[5])) < 1e-9
assert f'{d["initial_reconstruction"]:.3f}' == '0.018' and f'{d["final_reconstruction"]:.3f}' == '0.013'
X = lambda v: round(200 + 120 * float(v), 2)
LN = bi('entry', '条目')


def scene():
    sc = Scene(bi('Store a list number instead of the value', '只记清单里的编号，不记原数'), h=312)
    for key, y, name in (('in', 56, bi('1. six numbers to shrink', '1. 要压缩的六个数')),
                         ('mid', 152, bi('2. after the first stage', '2. 经过第一步处理')),
                         ('out', 270, bi('4. rebuilt numbers', '4. 重建出来的数'))):
        sc.text(f'h-{key}', 14, y - 30, name, size=13, fill=GREY, anchor='start', o=1 if key == 'in' else 0)
        sc.line(f'ax-{key}', 30, y, 370, y, stroke=DIM, width=1.5, o=1 if key == 'in' else 0)
    for t in (-1, 0, 1):
        sc.text(f'tk{t + 1}', X(t), 76, str(t), size=13, fill=GREY)
    for k in range(3):
        x = X(p0[4 + k])
        sc.rect(f'e{k}', x - 7, 138, 14, 28, fill='none', stroke=PURPLE, sw=2, rx=3, o=0)
        sc.text(f'el{k}', x, 186, bi(f'entry {k}', f'条目 {k}'), size=13, fill=PURPLE, o=0)
    for i, v in enumerate(data):
        sc.circle(f'a{i}', X(v), 56, 5, fill=BLUE)
        sc.circle(f'b{i}', X(v), 56, 5, fill=BLUE, o=0)
        sc.circle(f'c{i}', X(back0[i]), 270, 6, fill=TEAL, o=0)
    sc.text('kept', 200, 214, bi('3. kept: ' + '  '.join(str(int(k)) for k in f0['codes']),
                                 '3. 只存下：' + '  '.join(str(int(k)) for k in f0['codes'])), size=15, weight=700, o=0)
    sc.text('err', 200, 302, bi(f'rebuilding error: {d["initial_reconstruction"]:.3f}', f'重建误差：{d["initial_reconstruction"]:.3f}'),
            size=13, weight=700, o=0)

    sc.change(bi('Six made-up numbers that we want to store more compactly.', '六个虚构的数，我们想用更省的方式存起来。'),
              {f'a{i}': {'fill': YELLOW} for i in range(6)})
    s = {f'a{i}': {'fill': BLUE} for i in range(6)}
    s.update({'h-mid': {'o': 1}, 'ax-mid': {'o': 1}})
    s.update({f'b{i}': {'o': 1, 'cx': X(f0['ze'][i]), 'cy': 152, 'fill': YELLOW} for i in range(6)})
    s.update({f'e{k}': {'o': 1} for k in range(3)})
    s.update({f'el{k}': {'o': 1} for k in range(3)})
    sc.change(bi('A first stage turns each into a new number. There is also a short list of just three entries.',
                 '第一步把每个数变成一个新数。另外有一张只含三个条目的短清单。'), s)
    s = {f'b{i}': {'cx': X(f0['quantized'][i]), 'fill': YELLOW} for i in range(6)}
    s['kept'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Each dot snaps to its nearest entry, and only the entry number is stored. Entry 1 gets no dots.',
                 '每个点吸到最近的条目上，只存条目编号。1 号条目一个点也没分到。'), s)
    s = {f'b{i}': {'fill': BLUE} for i in range(6)}
    s.update({'kept': {'fill': WHITE}, 'h-out': {'o': 1}, 'ax-out': {'o': 1}, 'err': {'o': 1}})
    s.update({f'c{i}': {'o': 1, 'fill': YELLOW} for i in range(6)})
    sc.change(bi('A second stage rebuilds numbers from the entries. Three in a group come back as the same one.',
                 '第二步照着编号把数重建出来。同一组的三个数，回来时变成同一个。'), s)
    s = {f'c{i}': {'cx': X(back1[i]), 'fill': TEAL} for i in range(6)}
    for k in (0, 2):
        x = X(p1[4 + k])
        s.update({f'e{k}': {'x': x - 7, 'stroke': YELLOW}, f'el{k}': {'x': x, 'fill': YELLOW}})
        s.update({f'b{i}': {'cx': x, 'fill': BLUE} for i in range(6) if f1['codes'][i] == k})
    s['err'] = {'text': bi(f'rebuilding error: {d["final_reconstruction"]:.3f}', f'重建误差：{d["final_reconstruction"]:.3f}'), 'fill': YELLOW}
    sc.change(bi('Practice nudges both stages and the used entries. In this run, the rebuilding error gets smaller.',
                 '练习时两步处理和用到的条目都会微调。这次运行里，重建误差变小了。'), s)
    sc.change(bi('Entry 1 was never picked, so it never moved. A list entry learns only when something uses it.',
                 '1 号条目从没被选中，所以一步也没动。清单条目被用到才学得到东西。'),
              {'e0': {'stroke': PURPLE}, 'e2': {'stroke': PURPLE}, 'el0': {'fill': PURPLE}, 'el2': {'fill': PURPLE},
               'err': {'fill': WHITE}, 'e1': {'stroke': RED}, 'el1': {'fill': RED, 'text': bi('entry 1: unused', '条目 1：没用过')}})
    return sc


print(json.dumps({'snap-to-a-short-list': scene().write(OUT, 'snap-to-a-short-list')}))
