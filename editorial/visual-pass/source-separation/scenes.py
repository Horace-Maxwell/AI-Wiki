import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
ns = article_ns('source-separation')
np = ns['np']
d = ns['demo']()
mix = np.array(d['waveform']['mixture'])
src = np.array(d['waveform']['sources'])
est = np.array(d['waveform']['estimates'])
if np.mean((est[0] - src[0]) ** 2) > np.mean((est[1] - src[0]) ** 2):
    raise SystemExit('unexpected output order')
m = np.array(d['masks_at_tones'])          # [output][pitch]
assert np.allclose(m.sum(axis=0), 1) and m[0, 0] > 0.9 and m[1, 1] > 0.85
OUT = R / 'public' / 'anim' / 'source-separation'


def wave(v, cx, cy, w, amp):
    return [(cx - w / 2 + w * i / (len(v) - 1), cy - amp * float(x)) for i, x in enumerate(v)]


sc = Scene(bi('Two notes, one microphone', '两个音，一支话筒'), h=318)
for k, (x, c, lab) in enumerate([(104, BLUE, bi('low note', '低音')), (296, TEAL, bi('high note', '高音'))]):
    sc.text(f'sl{k}', x, 22, lab, size=13, fill=c, weight=700, o=0)
    sc.polyline(f's{k}', wave(src[k], x, 52, 160, 28), stroke=c, width=2, o=0)
sc.text('ml', 200, 108, bi('what the microphone records', '话筒录到的声音'), size=13, fill=GREY, o=0)
sc.polyline('mix', wave(mix, 200, 138, 220, 24), stroke=WHITE, width=2, o=0)
for j, (x, lab) in enumerate([(104, bi('low pitch in it', '其中的低音成分')), (296, bi('high pitch in it', '其中的高音成分'))]):
    sc.text(f'pl{j}', x, 186, lab, size=13, fill=GREY, o=0)
    w0 = 160 * float(m[0, j])
    sc.rect(f'pa{j}', x - 80, 194, 160, 22, fill=GREY, stroke=None, rx=4, o=0)
    sc.rect(f'pb{j}', x - 80 + w0, 194, 160 - w0, 22, fill=TEAL, stroke=None, rx=4, o=0)
    sc.text(f'pt{j}', x, 236, '', size=13, o=0)
for k, (x, c, lab) in enumerate([(104, BLUE, bi('output 1', '输出 1')), (296, TEAL, bi('output 2', '输出 2'))]):
    sc.text(f'ol{k}', x, 262, lab, size=13, fill=c, weight=700, o=0)
    sc.polyline(f'e{k}', wave(est[k], x, 290, 160, 26), stroke=c, width=2, o=0)
on = lambda *i: {x: {'o': 1} for x in i}
sc.change(bi('Two made-up pure notes sound together: a low one and a high one. Each makes its own wave.',
             '两个虚构的纯音同时响起：一低一高，各有各的波形。'), {**on('sl0', 'sl1'), 's0': {'o': 1, 'stroke': YELLOW}, 's1': {'o': 1, 'stroke': YELLOW}})
sc.change(bi('The microphone hears only the two added together. The job is to get the two waves back.',
             '话筒只听到两者叠在一起的声音。任务是把这两条波形分回来。'),
          {**on('ml'), 'mix': {'o': 1, 'stroke': YELLOW}, 'sl0': {'o': 0.3}, 'sl1': {'o': 0.3}, 's0': {'o': 0.3, 'stroke': BLUE}, 's1': {'o': 0.3, 'stroke': TEAL}})
sc.change(bi('A standard sound tool splits the recording by pitch. Here it finds two strong pitches, low and high.',
             '一种常用的声音工具把录音按音高拆开，这里能看到一低一高两个明显的成分。'),
          {**on('pl0', 'pl1', 'pa0', 'pa1'), 'mix': {'stroke': WHITE}, 'pl0': {'o': 1, 'fill': YELLOW}, 'pl1': {'o': 1, 'fill': YELLOW}})
sc.change(bi(f'For each pitch, a small trained model decides the split: {m[0,0]:.0%} of the low one goes to output 1.',
             f'对每个音高，一个练过的小模型决定怎么分：低音的 {m[0,0]:.0%} 归输出 1。'),
          {'pl0': {'fill': GREY}, 'pl1': {'fill': GREY}, 'pa0': {'fill': BLUE}, 'pa1': {'fill': BLUE}, 'pb0': {'o': 1}, 'pb1': {'o': 1},
           'pt0': {'o': 1, 'fill': YELLOW, 'text': bi(f'{m[0,0]:.0%} to output 1', f'{m[0,0]:.0%} 给输出 1')},
           'pt1': {'o': 1, 'text': bi(f'{m[1,1]:.0%} to output 2', f'{m[1,1]:.0%} 给输出 2')}})
sc.change(bi('Turn each share back into sound. Output 1 is mostly the low note and output 2 mostly the high one.',
             '再把各自分到的部分变回声音：输出 1 基本是低音，输出 2 基本是高音。'),
          {'pt0': {'fill': WHITE}, 'ol0': {'o': 1}, 'ol1': {'o': 1}, 'e0': {'o': 1, 'stroke': YELLOW}, 'e1': {'o': 1, 'stroke': YELLOW}})
sc.change(bi('The model practised on this very recording, using the true notes. That does not show it works on new sounds.',
             '这个模型就是拿这段录音和正确答案练的，还不能说明换一段声音也行。'),
          {'e0': {'stroke': BLUE}, 'e1': {'stroke': TEAL}, 's0': {'o': 1}, 's1': {'o': 1}, 'sl0': {'o': 1}, 'sl1': {'o': 1},
           'ml': {'fill': YELLOW}, 'mix': {'stroke': YELLOW}})
print(json.dumps({'split-a-recording-by-pitch': sc.write(OUT, 'split-a-recording-by-pitch')}))
