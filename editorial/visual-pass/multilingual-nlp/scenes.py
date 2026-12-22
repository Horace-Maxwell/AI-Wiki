import json, math, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('multilingual-nlp')
d = ns['demo']()
src, tgt, W = d['source'], d['target'], d['mapping']
known = [i for i, j in d['seed_pairs']]
held = [i for i, j in d['heldout_pairs']]
assert d['raw_heldout_accuracy'] == 0 and d['aligned']['accuracy'] == 1
turn = math.atan2(W[0][1], W[0][0])          # row vectors: [1, 0] goes to W[0]
assert abs(abs(math.degrees(turn)) - 90) < 1e-6

OUT = R / 'public' / 'anim' / 'multilingual-nlp'
NAME = 'turn-one-word-map-onto-another'
CX, CY, RAD = 200, 138, 92


def pos(p, part=0.0, r=RAD):
    a = math.atan2(p[1], p[0]) + turn * part
    n = math.hypot(*p)
    return CX + r * n * math.cos(a), CY - r * n * math.sin(a)


def scene():
    sc = Scene(bi('Matching two languages by turning one', '把一种语言的词图转过去对齐'), h=308)
    for i in range(6):
        x, y = pos(tgt[i])
        sc.rect(f'T{i}', x - 15, y - 15, 30, 30, rx=15, fill='none', stroke=TEAL, stroke_width=2.5, o=0)
        lx, ly = pos(tgt[i], r=RAD + 30)
        sc.text(f'tl{i}', lx, ly + 5, f'B{i + 1}', size=13, fill=TEAL, weight=700, o=0)
    for i in range(6):
        x, y = pos(src[i])
        sc.rect(f'S{i}', x - 12, y - 12, 24, 24, rx=12, fill=BLUE, o=0)
        sc.text(f'sl{i}', x, y + 5, str(i + 1), size=13, fill=BG, weight=700, o=0)
    sc.text('key', 200, 280, bi('dot 1–6: words of language A; rings B1–B6: of B', '圆点 1–6：语言甲的词；圆圈 B1–B6：语言乙的词'),
            size=13, fill=GREY, o=0)
    sc.text('tot', 200, 302, '', size=14, fill=YELLOW, weight=700, o=0)

    def move(part):
        out = {}
        for i in range(6):
            x, y = pos(src[i], part)
            out[f'S{i}'] = {'o': 1, 'x': x - 12, 'y': y - 12}
            out[f'sl{i}'] = {'o': 1, 'x': x, 'y': y + 5}
        return out

    all_on = {f'{k}{i}': {'o': 1} for i in range(6) for k in ('S', 'sl', 'T', 'tl')}
    sc.change(bi('Made-up data: six words in two languages, drawn as points. Related words sit in the same pattern.',
                 '虚构数据：两种语言各有六个词，画成点。两边的排列形状一样。'),
              {**all_on, **{f'S{i}': {'o': 1, 'fill': YELLOW} for i in range(6)}, 'key': {'o': 1}})
    ks = {f'S{i}': {'fill': YELLOW if i in known else BLUE} for i in range(6)}
    ks.update({f'T{i}': {'stroke': YELLOW if i in known else TEAL, 'o': 1} for i in range(6)})
    sc.change(bi('We know only three translations, the yellow pairs. What about the other three words?',
                 '我们只知道三对翻译，即黄色的那几对。另外三个词呢？'), ks)
    sc.change(bi('Right now, point 2 is not on ring B2. Guessing by nearest ring would get all three unknowns wrong.',
                 '现在圆点 2 不在圈 B2 上。按最近的圈去猜，这三个未知词全会猜错。'),
              {**{f'S{i}': {'fill': YELLOW if i in held else BLUE} for i in range(6)},
               **{f'T{i}': {'stroke': TEAL} for i in range(6)},
               'tot': {'o': 1, 'text': bi('unknown words right: 0 of 3', '未知词猜对：3 个中 0 个'), 'fill': YELLOW}})
    half = move(0.5)
    for i in range(6):
        half[f'S{i}']['fill'] = YELLOW if i in known else BLUE
    sc.change(bi('Turn all of language A together, like a wheel, until the three known pairs meet.',
                 '把语言甲整体像转盘一样旋转，目标是让三对已知词重合。'),
              {**half, **{f'T{i}': {'stroke': YELLOW if i in known else TEAL} for i in range(6)}, 'tot': {'o': 0}})
    done = move(1)
    for i in range(6):
        done[f'S{i}']['fill'] = YELLOW if i in held else BLUE
    sc.change(bi('The known pairs now sit together, and the three unknown words have landed in their rings too.',
                 '三对已知词对上了，三个未知词也正好落进了各自的圆圈。'),
              {**done, **{f'T{i}': {'stroke': TEAL} for i in range(6)},
               'tot': {'o': 1, 'text': bi('unknown words right: 3 of 3', '未知词猜对：3 个中 3 个'), 'fill': YELLOW}})
    sc.change(bi('It works here because both patterns were built to match. Real languages may not line up so neatly.',
                 '这里行得通，是因为两个形状本来就造得一样。真实语言未必对得这么齐。'),
              {**{f'S{i}': {'fill': BLUE} for i in range(6)}, 'tot': {'fill': WHITE},
               **{f'T{i}': {'stroke': TEAL} for i in range(6)}, 'key': {'fill': YELLOW}})
    return sc


print(json.dumps({NAME: scene().write(OUT, NAME)}))
