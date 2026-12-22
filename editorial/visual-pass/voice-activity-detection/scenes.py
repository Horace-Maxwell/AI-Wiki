import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'voice-activity-detection'
ns = article_ns('voice-activity-detection')
d = ns['demo']()
p, seg = d['probabilities'], d['segmentation']
assert seg['spans'] == [[1, 6]] and [e['kept'] for e in seg['events']] == [True, False] and seg['events'][0]['detected_at'] == 8
simple = [i for i, v in enumerate(p) if v >= 0.6]
assert simple == [1, 5, 8]
X = lambda i: 24 + i * 30
BASE = 180
Y = lambda v: round(BASE - 140 * v, 2)


def scene():
    sc = Scene(bi('When is someone actually speaking?', '到底什么时候有人在说话？'), h=322)
    sc.text('h', 14, 20, bi('Score per slice of sound: is it speech?', '每一小段声音的得分：像说话吗？'), size=13, fill=GREY, anchor='start')
    for i, v in enumerate(p):
        sc.rect(f'b{i}', X(i), Y(v), 22, round(BASE - Y(v), 2), fill=BLUE, rx=2)
        sc.text(f'i{i}', X(i) + 11, 198, str(i + 1), size=13, fill=GREY)
    sc.line('on', 20, Y(.6), 384, Y(.6), stroke=GREY, width=1.5, dash='6 4', o=0)
    sc.text('on-l', 386, Y(.6) - 6, '0.6', size=13, anchor='end', o=0)
    sc.line('off', 20, Y(.4), 384, Y(.4), stroke=GREY, width=1.5, dash='2 4', o=0)
    sc.text('off-l', 386, Y(.4) + 16, '0.4', size=13, anchor='end', o=0)
    sc.text('h1', 14, 222, bi('One line only:', '只用一条线：'), size=13, anchor='start', o=0)
    sc.text('h2', 14, 264, bi('With the tidy-up rules:', '加上整理规则：'), size=13, anchor='start', o=0)
    for i in range(len(p)):
        sc.rect(f's{i}', X(i), 230, 22, 14, fill='#172136', stroke=DIM, sw=1, rx=2, o=0)
        sc.rect(f'r{i}', X(i), 272, 22, 14, fill='#172136', stroke=DIM, sw=1, rx=2, o=0)
    sc.text('end', 200, 312, bi('The stop is only known after a short wait.', '什么时候停，要等一小会儿才知道。'),
            size=13, fill=YELLOW, weight=700, o=0)

    sc.change(bi('Sound is cut into short slices. A detector scores how likely each one is to be speech (made-up scores).',
                 '声音切成一小段一小段，检测器给每段打“像说话”的分（虚构）。'),
              {f'b{i}': {'fill': YELLOW} for i in range(len(p))})
    s = {f'b{i}': {'fill': YELLOW if i in simple else BLUE} for i in range(len(p))}
    s.update({'on': {'o': 1}, 'on-l': {'o': 1}, 'h1': {'o': 1}})
    s.update({f's{i}': {'o': 1, 'fill': YELLOW if i in simple else '#172136'} for i in range(len(p))})
    sc.change(bi('Simplest rule: speech if the score reaches 0.6. The result is three tiny, chopped-up pieces.',
                 '最简单的规则：得分到 0.6 就算说话。结果碎成三小块。'), s)
    s = {f'b{i}': {'fill': BLUE} for i in range(len(p))}
    s.update({f's{i}': {'fill': GREY if i in simple else '#172136'} for i in range(len(p))})
    s.update({'off': {'o': 1, 'stroke': YELLOW}, 'off-l': {'o': 1, 'fill': YELLOW}, 'b1': {'fill': YELLOW}})
    sc.change(bi('Better rule: start at 0.6, but stop only after two slices in a row fall below 0.4.',
                 '更好的规则：到 0.6 才开始；要连续两段低于 0.4 才算停。'), s)
    a, b = seg['spans'][0]
    s = {'off': {'stroke': GREY}, 'off-l': {'fill': WHITE}, 'h2': {'o': 1}}
    s.update({f'b{i}': {'fill': YELLOW if a <= i < b else BLUE} for i in range(len(p))})
    s.update({f'r{i}': {'o': 1, 'fill': YELLOW if a <= i < b else '#172136'} for i in range(len(p))})
    sc.change(bi('Slice 4 dips low, but slice 5 comes back up. So slices 2 to 6 stay one unbroken stretch.',
                 '第 4 段掉得很低，但第 5 段又回来了，所以第 2 到 6 段连成一整段。'), s)
    j = seg['events'][1]['start']
    s = {f'b{i}': {'fill': RED if i == j else BLUE} for i in range(len(p))}
    s.update({f'r{i}': {'fill': TEAL if a <= i < b else '#172136'} for i in range(len(p))})
    s[f'r{j}'] = {'stroke': YELLOW}
    sc.change(bi('Slice 9 spikes alone. One slice is too short to count as speech, so it is thrown away.',
                 '第 9 段孤零零地冒高。只有一段，太短不算说话，丢掉。'), s)
    sc.change(bi('Simple rules turn jumpy scores into a clean stretch. The price is a short wait before calling the end.',
                 '几条简单规则把忽高忽低的分数理成整段。代价是要等一下才能宣布结束。'),
              {f'b{j}': {'fill': BLUE}, f'r{j}': {'stroke': DIM}, 'end': {'o': 1}})
    return sc


print(json.dumps({'scores-into-clean-stretches': scene().write(OUT, 'scores-into-clean-stretches')}))
