import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'semantic-role-labeling'

# the article's two sentences: (key, English, Chinese, width)
CHUNKS = {'mina': ('Mina', '米娜', 76), 'verb': ('handed', '递给了', 74), 'jo': ('Jo', '乔', 44),
          'map': ('a map', '一张地图', 72), 'time': ('on Monday', '在周一', 98),
          'was': ('was', '被', 44), 'by': ('by', '，是', 40), 'to': ('to', '给了', 44)}
FIRST = ['mina', 'verb', 'jo', 'map', 'time']
# in Chinese the second sentence reads 一张地图 被 递 / 给了 乔 ，是 米娜递的
SECOND = [['map', 'was', 'verb'], ['to', 'jo', 'by', 'mina']]
ROLE = {'mina': (bi('giver', '给的人'), BLUE), 'jo': (bi('receiver', '收的人'), PURPLE),
        'map': (bi('thing given', '给的东西'), TEAL), 'time': (bi('when', '时间'), GREY)}


def places(rows, ys):
    out = {}
    for row, y in zip(rows, ys):
        x = 200 - (sum(CHUNKS[k][2] for k in row) + 6 * (len(row) - 1)) / 2
        for k in row:
            out[k] = (x, y)
            x += CHUNKS[k][2] + 6
    return out


P1 = places([FIRST], [78])
P2 = places(SECOND, [58, 122])


def scene():
    sc = Scene(bi('Who did what to whom?', '谁把什么给了谁？'), h=300)
    sc.text('h', 200, 26, '', size=14, fill=GREY, o=0)
    for k, (en, zh, w) in CHUNKS.items():
        x, y = P1.get(k, P2.get(k))
        sc.rect(f'b{k}', x, y, w, 34, fill='#172136', stroke=DIM, sw=2, rx=7, o=0)
        sc.text(f't{k}', x + w / 2, y + 22, bi(en, zh), size=15, o=0)
    for i, (k, (lab, col)) in enumerate(ROLE.items()):
        x = 14 + i * 94
        sc.rect(f'r{k}', x, 196, 88, 50, fill='#172136', stroke=col, sw=2, rx=8, o=0)
        sc.text(f'rl{k}', x + 44, 216, lab, size=13, fill=col, o=0)
        sc.text(f'rv{k}', x + 44, 238, '?', size=14, weight=700, o=0)
    sc.text('f', 200, 280, '', size=14, fill=YELLOW, weight=700, o=0)

    def put(pos):
        return {f'{t}{k}': ({'o': 1, 'x': x, 'y': y} if t == 'b' else {'o': 1, 'x': x + CHUNKS[k][2] / 2, 'y': y + 22})
                for k, (x, y) in pos.items() for t in 'bt'}

    def colour(on):
        return {f'b{k}': {'stroke': ROLE[k][1] if on and k in ROLE else DIM} for k in CHUNKS}

    def fill(keys, col):
        return {f'rv{k}': {'o': 1, 'text': bi(CHUNKS[k][0], CHUNKS[k][1]), 'fill': col} for k in keys}

    def merge(*ds):
        out = {}
        for d in ds:
            for k, v in d.items():
                out[k] = {**out.get(k, {}), **v}
        return out

    cards = {f'{t}{k}': {'o': 1} for k in ROLE for t in ('r', 'rl', 'rv')}
    sc.change(bi('A made-up sentence. Finding the names is not enough: who gave the map, and who got it?',
                 '一个虚构的句子。只找出名字还不够：地图是谁给的？给了谁？'),
              merge({'h': {'o': 1, 'text': bi('sentence 1', '句子 1')}}, put(P1), cards, {'tmina': {'fill': YELLOW}, 'tjo': {'fill': YELLOW}}))
    sc.change(bi('Start from the action word, “handed”. It tells us which questions to ask.',
                 '先找表示动作的词“递给了”。由它决定要问哪几个问题。'),
              {'tmina': {'fill': WHITE}, 'tjo': {'fill': WHITE}, 'bverb': {'stroke': YELLOW}, 'tverb': {'fill': YELLOW}})
    sc.change(bi('Give each part of the sentence a role: who gives, who receives, what is given, and when.',
                 '给句子的每一部分安一个角色：谁给、谁收、给什么、什么时候。'),
              merge(colour(True), {'bverb': {'stroke': YELLOW}}, fill(ROLE, YELLOW)))
    sc.change(bi('Now say it the other way round: “A map was handed to Jo by Mina.” The words change places.',
                 '换个说法：“一张地图被递给了乔，是米娜递的。”词的位置全变了。'),
              merge(put(P2), {'btime': {'o': 0}, 'ttime': {'o': 0}, 'h': {'text': bi('sentence 2 (no day given)', '句子 2（没说哪天）')},
                              'tverb': {'fill': YELLOW, 'text': bi('handed', '递')}, 'tmina': {'text': bi('Mina', '米娜递的')}, 'rvtime': {'text': '—', 'fill': GREY}},
                    {f'rv{k}': {'fill': WHITE} for k in ('mina', 'jo', 'map')}))
    sc.change(bi('The map now comes first, yet it did not give anything. Mina is still the giver, at the very end.',
                 '地图现在排在最前，可它没有给任何东西。给的人还是最后面的米娜。'),
              {'bmina': {'stroke': YELLOW}, 'tmina': {'fill': YELLOW}, 'rvmina': {'fill': YELLOW}, 'tverb': {'fill': WHITE}})
    sc.change(bi('Labelling roles records who did what to whom, even when the order of the words changes.',
                 '语义角色标注记下的是谁对谁做了什么，词序变了也一样。'),
              {'bmina': {'stroke': BLUE}, 'tmina': {'fill': WHITE}, 'rvmina': {'fill': WHITE},
               'f': {'o': 1, 'text': bi('same roles, different word order', '角色不变，词序改变')}})
    return sc


print(json.dumps({'greedy-vs-joint-span': scene().write(OUT, 'greedy-vs-joint-span')}))
