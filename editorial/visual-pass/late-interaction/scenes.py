import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'late-interaction'
import numpy as np

maxsim = article_ns('late-interaction')['maxsim']
q = np.eye(2)
A, B = np.eye(2), np.array([[1.0, 0.0]])
ra, rb = maxsim(q, A), maxsim(q, B)
assert ra['score'] == 2 and rb['score'] == 1
simA, simB = q @ A.T, q @ B.T
CX = [190, 262]
RY = [94, 136]


def scene():
    sc = Scene(bi('Each search word finds its own best match', '每个搜索词各找各的最佳搭档'), h=312)
    sc.text('hq', 14, 40, bi('your words', '你搜的词'), size=13, fill=GREY, anchor='start')
    words = [bi('bicycle', '自行车'), bi('brake', '刹车')]
    for i, w in enumerate(words):
        sc.text(f'q{i}', 14, RY[i] + 5, w, size=15, weight=700, anchor='start')
    sc.text('hd', 226, 30, bi('words in page 1', '文章一里的词'), size=13, fill=GREY, o=0)
    for j, w in enumerate(words):
        sc.text(f'd{j}', CX[j], 58, w, size=14, weight=700, o=0)
    for i in range(2):
        for j in range(2):
            sc.rect(f'c{i}{j}', CX[j] - 30, RY[i] - 15, 60, 32, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
            sc.text(f'v{i}{j}', CX[j], RY[i] + 6, f'{simA[i][j]:.0f}', size=15, o=0)
    sc.text('hb', 352, 58, bi('best', '最高'), size=13, fill=GREY, o=0)
    for i in range(2):
        sc.text(f'b{i}', 352, RY[i] + 6, f'{simA[i].max():.0f}', size=18, weight=700, o=0)
    sc.line('rule', 320, 164, 386, 164, stroke=GREY, width=1.5, o=0)
    sc.text('tl', 300, 192, bi('page total', '整篇得分'), size=14, anchor='end', o=0)
    sc.text('tv', 352, 194, f'{ra["score"]:.0f}', size=22, weight=700, o=0)
    sc.text('note', 14, 234, bi('1 = same meaning, 0 = unrelated', '1 表示意思相同，0 表示无关'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('end', 200, 298, bi('This is called late interaction.', '这叫“后期交互”。'), size=13, fill=YELLOW, o=0)

    sc.change(bi('You search for two words. Instead of blending them into one, the program keeps each separate.',
                 '你搜两个词。程序不把它们揉成一个，而是一个个分开留着。'),
              {'q0': {'fill': YELLOW}, 'q1': {'fill': YELLOW}})
    s = {'q0': {'fill': WHITE}, 'q1': {'fill': WHITE}, 'hd': {'o': 1}, 'note': {'o': 1}}
    for i in range(2):
        s[f'd{i}'] = {'o': 1}
        for j in range(2):
            s[f'c{i}{j}'] = {'o': 1}
            s[f'v{i}{j}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Each word is compared with each word of a page. In this made-up example a match is 1, no match 0.',
                 '每个词和文章里的每个词比一次。虚构例子：相配记 1，不相干记 0。'), s)
    s = {f'v{i}{j}': {'fill': YELLOW if i == j else GREY} for i in range(2) for j in range(2)}
    s.update({f'c{i}{i}': {'stroke': YELLOW} for i in range(2)})
    s.update({f'b{i}': {'o': 1, 'fill': YELLOW} for i in range(2)})
    s['hb'] = {'o': 1}
    sc.change(bi('Each of your words keeps only its single best score on that page.',
                 '你的每个词只保留它在这篇里的最高分。'), s)
    sc.change(bi(f'Add the best scores. Page 1 has both words, so it gets {ra["score"]:.0f}.',
                 f'把最高分加起来。文章一两个词都有，得 {ra["score"]:.0f} 分。'),
              {'rule': {'o': 1}, 'tl': {'o': 1}, 'tv': {'o': 1, 'fill': YELLOW}, 'b0': {'fill': WHITE}, 'b1': {'fill': WHITE}})
    sc.change(bi(f'Page 2 only mentions bicycle. “Brake” finds nothing, so the page gets just {rb["score"]:.0f}.',
                 f'文章二只提到自行车。“刹车”找不到搭档，整篇只得 {rb["score"]:.0f} 分。'),
              {'hd': {'text': bi('words in page 2', '文章二里的词')}, 'd1': {'o': 0}, 'c01': {'o': 0}, 'c11': {'o': 0},
               'v01': {'o': 0}, 'v11': {'o': 0}, 'c11': {'o': 0, 'stroke': DIM}, 'v10': {'fill': WHITE},
               'b1': {'text': f'{simB[1].max():.0f}', 'fill': YELLOW}, 'tv': {'text': f'{rb["score"]:.0f}', 'fill': YELLOW}})
    sc.change(bi('Words meet only at the end, one by one, so a page missing one of them scores lower here.',
                 '词和词到最后才一个个配对，所以这里缺了一个词的文章得分更低。'),
              {'end': {'o': 1}, 'b1': {'fill': WHITE}, 'tv': {'fill': WHITE}, 'v00': {'fill': WHITE}})
    return sc


print(json.dumps({'best-match-per-word': scene().write(OUT, 'best-match-per-word')}))
