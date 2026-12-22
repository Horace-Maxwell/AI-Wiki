import json, sys

sys.path.insert(0, __file__.rsplit("/", 4)[0] + "/scripts")
from animkit import *

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'neural-audio-codecs'
ns = article_ns('neural-audio-codecs')
np = ns['np']
out = ns['demo']()
P = {k: np.array(v) for k, v in out['parameters'].items()}
block = ns['blocks'](np.array(out['original']))[27]
z = block @ P['encoder']
codes = [int(c) for c in ns['quantize'](z[None], P['books'])['codes'][0]]
first = P['books'][0, codes[0]] @ P['decoder']
both = (P['books'][0, codes[0]] + P['books'][1, codes[1]]) @ P['decoder']
assert codes == [3, 1] and np.mean((block - both) ** 2) < np.mean((block - first) ** 2)
f = lambda v: f'{v:.2f}'.replace('-', '−')
Y = lambda v: 76 - v * 150         # values from -0.8 to 0


def scene():
    sc = Scene(bi('Send numbers from a list, not the sound', '只传编号，不传原声'), h=300)
    sc.text('s-t', 14, 22, bi('4 sound samples', '4 个声音采样值'), size=13, fill=GREY, anchor='start', o=0)
    for i, v in enumerate(block):
        x = 62 + i * 88
        sc.text(f'x{i}', x, 46, f(v), size=14, fill=BLUE, weight=700, o=0)
    sc.line('zero', 30, Y(0), 370, Y(0), stroke=DIM, width=1.2, o=0)
    sc.text('zero-t', 16, Y(0) + 5, '0', size=13, fill=GREY, o=0)
    for i, v in enumerate(block):
        x = 62 + i * 88
        sc.circle(f'd{i}', x, Y(v), 7, fill=BLUE, o=0)
        sc.circle(f'r{i}', x, Y(0), 10, fill='none', stroke=YELLOW, stroke_width=2.5, o=0)
    sc.rect('msg', 30, 208, 340, 36, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.text('msg-t', 200, 231, bi('message: nothing yet', '要发的消息：还没有'), size=14, weight=700, o=0)
    sc.text('key', 200, 278, bi('blue dot: original · ring: rebuilt', '蓝点：原来的 · 圆圈：还原的'), size=13, fill=GREY, o=0)

    on = lambda *k: {i: {'o': 1} for i in k}
    sc.change(bi('A short piece of sound is just numbers. Here are 4 of them. Sending them exactly would take many bits.',
                 '一小段声音就是一串数。这里取 4 个。原样发送要花很多比特。'),
              {**on('s-t', 'zero', 'zero-t'), **{f'x{i}': {'o': 1, 'fill': YELLOW} for i in range(4)},
               **{f'd{i}': {'o': 1} for i in range(4)}})
    sc.change(bi('Sender and receiver share two short lists of sound shapes. The sender picks one from list 1 and sends its number.',
                 '发送方和接收方手里有同样的两张声音形状小清单。发送方先从清单 1 挑一个，只发它的编号。'),
              {**{f'x{i}': {'fill': BLUE} for i in range(4)}, **on('msg', 'key'), 'msg': {'o': 1, 'stroke': YELLOW},
               'msg-t': {'o': 1, 'fill': YELLOW, 'text': bi(f'message: list 1 → no. {codes[0]}', f'消息：清单 1 → {codes[0]} 号')}})
    sc.change(bi('From that number alone, the receiver can draw the rings. They are roughly right, but most sit too close to 0.',
                 '接收方只凭这个编号就能画出圆圈。大致对了，但多数离 0 太近。'),
              {'msg': {'stroke': DIM}, 'msg-t': {'fill': WHITE}, **{f'r{i}': {'o': 1, 'cy': Y(v), 'stroke': YELLOW} for i, v in enumerate(first)}})
    sc.change(bi('List 2 holds small fixes. The sender adds one more number, and on the whole the rings get closer to the dots.',
                 '清单 2 放的是小修正。再发一个编号，圆圈整体上更靠近蓝点了。'),
              {'msg': {'stroke': YELLOW},
               'msg-t': {'fill': YELLOW, 'text': bi(f'message: no. {codes[0]}, then no. {codes[1]}', f'消息：{codes[0]} 号，再加 {codes[1]} 号')},
               **{f'r{i}': {'cy': Y(v)} for i, v in enumerate(both)}})
    sc.change(bi('So only two small numbers travel, 4 bits in all, plus a little labelling that every real message needs.',
                 '真正传走的只是两个小编号，一共 4 比特，外加每条消息都要带的少量说明信息。'),
              {'msg': {'stroke': TEAL}, 'msg-t': {'fill': TEAL}, **{f'r{i}': {'stroke': TEAL} for i in range(4)}})
    return sc


print(json.dumps({'two-numbers-for-a-sound': scene().write(OUT, 'two-numbers-for-a-sound')}))
