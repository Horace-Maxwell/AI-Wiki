import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
import numpy as np

OUT = R / 'public' / 'anim' / 'vocoder'
ns = article_ns('vocoder')
x = ns['source_filter']()['signal']
m = abs(ns['stft'](x))
runs = {k: ns['reconstruct'](m, len(x), iterations=k) for k in (0, 1, 40)}
hist = runs[40]['history']
assert abs(hist[0] - 0.404261) < 1e-5 and abs(hist[40] - 0.0013045) < 1e-6
left = {k: 100 * hist[k] / hist[0] for k in (0, 1, 40)}
N = 128
top = max(np.abs(x[:N]).max(), *(np.abs(r['signal'][:N]).max() for r in runs.values()))


def wave(sig, mid):
    return pts_str([(20 + 360 * i / (N - 1), mid - 34 * float(sig[i]) / top) for i in range(N)])


def scene():
    sc = Scene(bi('Rebuilding a sound from a loudness chart', '只凭“响度表”把声音拼回来'), h=322)
    sc.text('h-o', 20, 22, bi('The real sound wave (computer-made)', '原来的声波（电脑合成的）'), size=13, fill=GREY, anchor='start')
    sc.polyline('orig', [(20 + 360 * i / (N - 1), 66 - 34 * float(x[i]) / top) for i in range(N)], stroke=TEAL, width=2)
    sc.text('h-c', 20, 130, bi('Chart: how loud each pitch is, moment by moment', '响度表：每一刻、每个音高有多响'),
            size=13, fill=GREY, anchor='start', o=0)
    cols = m[:N // 8, :9]
    for t in range(cols.shape[0]):
        for f in range(cols.shape[1]):
            v = float(cols[t, f] / m.max()) ** 0.5
            col = '#' + ''.join(f'{int(round(a + (b - a) * v)):02x}' for a, b in zip((23, 33, 54), (108, 182, 255)))
            sc.rect(f'c{t}-{f}', 20 + t * 22.5, 186 - f * 5.5, 21.5, 4.5, fill=col, rx=1, o=0)
    sc.text('h-r', 20, 212, bi('The rebuilt wave', '重新拼出的声波'), size=13, fill=GREY, anchor='start', o=0)
    sc.polyline('re', [(20 + 360 * i / (N - 1), 264 - 34 * float(runs[0]['signal'][i]) / top) for i in range(N)], stroke=BLUE, width=2, o=0)
    sc.text('gap', 200, 310, bi('Gap from the chart: 100%', '和响度表的差距：100%'), size=14, weight=700, o=0)

    cells = {f'c{t}-{f}': {'o': 1} for t in range(cols.shape[0]) for f in range(cols.shape[1])}
    sc.change(bi('A sound is a wave: air pushed back and forth. Here is a short one that a program made.',
                 '声音是一种波：空气被来回推动。这是程序合成的一小段。'),
              {'orig': {'stroke': YELLOW}})
    sc.change(bi('A vocoder turns a description of sound back into sound. Here it gets only this loudness chart.',
                 '声码器负责把声音的“描述”变回声音。这里只给它这张响度表。'),
              {'orig': {'stroke': TEAL}, 'h-c': {'o': 1, 'fill': YELLOW}, **cells})
    sc.change(bi('It starts from random hiss. Compared with the chart, this is far off: call that gap 100%.',
                 '它从一团随机杂音开始。和响度表差得很远，把这个差距记作 100%。'),
              {'h-c': {'fill': GREY}, 'h-r': {'o': 1}, 're': {'o': 1, 'stroke': YELLOW}, 'gap': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('One repair round: make each loudness match the chart, then rebuild a wave. The gap falls sharply.',
                 '修一轮：让响度符合表格，再重新拼出波形。差距一下子小了很多。'),
              {'re': {'points': wave(runs[1]['signal'], 264), 'stroke': BLUE},
               'gap': {'text': bi(f'Gap from the chart: {left[1]:.0f}%', f'和响度表的差距：{left[1]:.0f}%')}, 'h-r': {'fill': YELLOW}})
    sc.change(bi(f'After 40 rounds only {left[40]:.1f}% of the gap is left. The loudness now fits closely.',
                 f'修 40 轮后，差距只剩 {left[40]:.1f}%。响度几乎对上了。'),
              {'h-r': {'fill': GREY}, 're': {'points': wave(runs[40]['signal'], 264)},
               'gap': {'text': bi(f'Gap from the chart: {left[40]:.1f}%', f'和响度表的差距：{left[40]:.1f}%'), 'fill': YELLOW}})
    sc.change(bi('So fitting the chart is not copying the sound: the chart never said where each ripple starts.',
                 '可见对上表格不等于复原声音：表里没说每个起伏从哪里开始。'),
              {'gap': {'fill': WHITE}, 'orig': {'stroke': YELLOW}, 're': {'stroke': YELLOW}})
    return sc


print(json.dumps({'loudness-chart-to-wave': scene().write(OUT, 'loudness-chart-to-wave')}))
