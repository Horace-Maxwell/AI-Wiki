import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'language-evaluation'
ns = article_ns('language-evaluation')
neg = ns['demo']()['negation']
ref, cand, score = neg['reference'], neg['candidate'], neg['score']['score']
assert ref == 'The room is not open.' and cand == 'The room is open.'
rows = ns['sentence_stats'](cand, ref, ns['config']())
found = [int(m) / int(t) for m, h, t in rows]   # share of the reference's pieces found in the answer
assert found[0] > found[2] and 0.5 < score < 1
BX, FULL = 150, 190


def scene():
    sc = Scene(bi('A high score can still say the opposite', '分数高，意思可能正相反'), h=300)
    sc.text('h1', 14, 24, bi('correct sentence', '标准句子'), size=13, fill=GREY, anchor='start')
    sc.text('a', 14, 52, bi(ref, ref + '（房间没开）'), size=16, weight=700, anchor='start')
    nx = 14 + text_width('The room is ', 16, True)
    sc.line('u', nx, 60, nx + text_width('not', 16, True), 60, stroke=RED, width=3, o=0)
    sc.text('h2', 14, 86, bi('program’s sentence', '程序写的句子'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('b', 14, 114, bi(cand, cand + '（房间开着）'), size=16, weight=700, anchor='start', o=0)
    sc.text('h3', 14, 152, bi('pieces of the correct sentence found again', '标准句子里的字母片段，找回了多少'), size=13, fill=GREY, anchor='start', o=0)
    labels = [bi('single letters', '单个字母'), bi('pairs', '两个一组'), bi('threes', '三个一组')]
    for i, t in enumerate(labels):
        y = 168 + i * 28
        sc.text(f'l{i}', 14, y + 13, t, size=13, anchor='start', o=0)
        sc.rect(f'bg{i}', BX, y, FULL, 16, fill='#172136', rx=3, o=0)
        sc.rect(f'f{i}', BX, y, 1, 16, fill=BLUE, rx=3, o=0)
        sc.text(f'p{i}', BX + FULL + 8, y + 13, f'{100 * found[i]:.0f}%', size=13, anchor='start', o=0)
    sc.text('sl', 14, 268, bi('overall score (1 is perfect)', '总分（满分 1）'), size=14, anchor='start', o=0)
    sc.text('sv', 376, 268, f'{score:.2f}', size=22, weight=700, anchor='end', o=0)
    sc.text('end', 200, 292, bi('Shared letters do not prove shared meaning.', '字母相同，不代表意思相同。'), size=13, fill=YELLOW, o=0)

    sc.change(bi('Here is the sentence we wanted: the room is not open.',
                 '这是我们想要的句子：房间没开。'),
              {'a': {'fill': YELLOW}})
    s = {'a': {'fill': WHITE}, 'u': {'o': 1, 'stroke': YELLOW}, 'h2': {'o': 1}, 'b': {'o': 1, 'fill': YELLOW}}
    sc.change(bi('A program writes this instead. One word, “not”, is gone, so it says the opposite.',
                 '程序却写成了这样：少了一个“not”（不），意思正好反过来。'), s)
    s = {'u': {'stroke': RED}, 'b': {'fill': WHITE}, 'h3': {'o': 1}}
    for i in range(3):
        s.update({f'l{i}': {'o': 1, 'fill': YELLOW}, f'bg{i}': {'o': 1}, f'f{i}': {'o': 1, 'width': FULL * found[i], 'fill': YELLOW},
                  f'p{i}': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('One scoring method only compares runs of letters. Most runs in the correct sentence still appear.',
                 '有一种打分法只比对连续的字母片段。标准句里大部分片段都还在。'), s)
    s = {'sl': {'o': 1}, 'sv': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s.update({f'l{i}': {'fill': WHITE}, f'f{i}': {'fill': BLUE}, f'p{i}': {'fill': WHITE}})
    sc.change(bi(f'Combined with how much of the new sentence is right, the score is {score:.2f} out of 1.',
                 f'再算上程序句子里有多少片段是对的，总分是 {score:.2f}（满分 1）。'), s)
    sc.change(bi('So a high overlap score does not tell us the meaning is right. Someone still has to check that.',
                 '所以重合分数高，不说明意思对。意思对不对还得另外检查。'),
              {'end': {'o': 1}, 'sv': {'fill': WHITE}, 'u': {'stroke': YELLOW}})
    return sc


print(json.dumps({'high-score-wrong-meaning': scene().write(OUT, 'high-score-wrong-meaning')}))
