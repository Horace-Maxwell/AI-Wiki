import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'video-understanding'
ns = article_ns('video-understanding')
T = [0, .04, .08, .13, .20, .28, .40]
EV = T.index(.08)


def chosen(req):
    out = ns['sample_timestamps'](T, req)
    if isinstance(out, tuple):
        out = out[0]
    return [int(i) for i in out]


first, second = chosen([0, .20, .40]), chosen([0, .08, .40])
assert first == [0, 4, 6] and EV not in first and EV in second
X = [28 + t / .40 * 344 for t in T]
SX = [110, 200, 290]


def card(sc, key, x, y, lit, o=1):
    sc.rect(f'{key}', x - 15, y, 30, 40, fill='#172136', stroke=DIM, sw=1.5, rx=4, o=o)
    sc.circle(f'{key}-l', x, y + 20, 8, fill=YELLOW if lit else DIM, o=o)


def scene():
    sc = Scene(bi('A model cannot see a skipped moment', '没给模型看的瞬间，它看不到'), h=270)
    sc.text('h', 14, 22, bi('The video (seconds below)', '这段视频（下面是秒数）'), size=13, fill=GREY, anchor='start')
    for i, t in enumerate(T):
        card(sc, f'f{i}', X[i], 36, i == EV)
        sc.text(f't{i}', X[i], 94, f'{t:g}', size=13, fill=GREY)
    sc.text('h2', 14, 130, bi('What the model gets', '模型拿到的画面'), size=13, fill=GREY, anchor='start', o=0)
    for k in range(3):
        card(sc, f'g{k}', SX[k], 144, False, o=0)
    sc.text('ans', 200, 214, bi('Flash seen? No', '看到闪光了吗？没有'), size=15, weight=700, o=0)
    sc.text('end', 200, 252, bi('Check what the model was shown.', '先查模型到底看到了什么。'),
            size=13, fill=YELLOW, weight=700, o=0)

    def mark(idx, color):
        return {f'f{i}': {'stroke': color if i in idx else DIM} for i in range(len(T))}

    sc.change(bi('A made-up short video: seven pictures in under half a second. A light flashes in just one of them.',
                 '虚构的短视频：不到半秒有 7 张画面，只有一张里灯闪了一下。'),
              {f'f{EV}': {'stroke': YELLOW}})
    s = mark(first, YELLOW)
    s.update({'h2': {'o': 1}, **{f'g{k}': {'o': 1, 'stroke': YELLOW} for k in range(3)},
              **{f'g{k}-l': {'o': 1} for k in range(3)}})
    sc.change(bi('To save work, the model is given only three of them: from the start, the middle and the end.',
                 '为了省力，只给模型三张：开头、中间和结尾各一张。'), s)
    sc.change(bi('None of the three shows the flash. Asked about it, the model has nothing to go on.',
                 '三张里都没有闪光。问它灯闪没闪，它毫无依据。'),
              {**{f'g{k}': {'stroke': DIM} for k in range(3)}, 'ans': {'o': 1, 'fill': YELLOW}})
    s = mark(second, YELLOW)
    s.update({'g1': {'stroke': YELLOW}, 'g1-l': {'fill': YELLOW},
              'ans': {'text': bi('Flash seen? Yes', '看到闪光了吗？看到了'), 'fill': WHITE}})
    sc.change(bi('Pick the middle one at a slightly earlier time, on the flash. Now the flash reaches the model.',
                 '把中间那张改到早一点、正好闪光的时刻。闪光这才进了模型。'), s)
    s = mark(range(len(T)), YELLOW)
    s.update({f'g{k}': {'o': 0} for k in range(3)})
    s.update({f'g{k}-l': {'o': 0} for k in range(3)})
    s.update({'h2': {'o': 0}, 'ans': {'text': bi('Given all 7: flash included', '7 张全给：闪光在里面'), 'fill': YELLOW}})
    sc.change(bi('You seldom know when to look. Giving all seven catches it, but that is far more to process.',
                 '通常事先不知道该看哪一刻。全给就能看到，但要处理的多得多。'), s)
    sc.change(bi('A model cannot know about a moment that is not in what it was given. Check that first.',
                 '没进到模型里的瞬间，它无从知道。出错时先查这一点。'),
              {**mark([EV], TEAL), 'ans': {'fill': WHITE}, 'end': {'o': 1}})
    return sc


print(json.dumps({'skipped-moment-is-lost': scene().write(OUT, 'skipped-moment-is-lost')}))
