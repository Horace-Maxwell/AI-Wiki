import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *
import numpy as np

R = Path(__file__).resolve().parents[3]
ns = article_ns('reading-comprehension')
tokenize = ns['tokenize']
decode = ns['decode']
distribution = ns['distribution']

passage = 'Ada moved from Pine to Cedar.'
tok = tokenize(passage)
sa = np.zeros(len(tok))
sb = np.zeros(len(tok))
sa[5] = sb[5] = 3.0   # Cedar has span score 6.0

null_scores = [0.0, 4.0, 5.5, 6.0]
runs = []
for c in null_scores:
    d = distribution(sa, sb, null_score=c, max_length=3)
    res = decode(passage, sa, sb, null_score=c, max_length=3, threshold=0.0)
    best_i = 1 + int(np.argmax(d['scores'][1:]))
    runs.append((c, float(d['probabilities'][best_i]), float(d['probabilities'][0]), res['status']))

OUT = R / 'public' / 'anim' / 'reading-comprehension'
dims = {}


def scene_null_threshold_flip():
    sc = Scene(bi('When a reading system says “no answer”',
                  '阅读系统什么时候回答“无答案”'), h=298)

    # Top passage banner with Cedar highlighted
    sc.rect('pbox', 24, 14, 352, 30, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('ptxt', 200, 34, bi('Ada moved from Pine to [Cedar]. (score 6)',
                                'Ada moved from Pine to [Cedar].（得分 6）'),
            size=13, color=BLUE, weight=700, o=0)

    # Middle: two horizontal probability bars (Best span "Cedar" vs NULL)
    sc.text('c-hdr', 24, 68, bi('No-answer score: 0.0', '“无答案”得分：0.0'),
            size=14, color=YELLOW, anchor='start', weight=700, o=0)
    sc.text('verdict', 376, 68, bi('Answered: Cedar ✓', '回答：Cedar ✓'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    bx, bw, bh = 122, 204, 28
    y_s, y_n = 94, 144

    sc.text('ls', bx - 10, y_s + 19, bi('Answer “Cedar”', '答案 Cedar'), size=13, color=TEAL, anchor='end', weight=700, o=0)
    sc.text('ln', bx - 10, y_n + 19, bi('No answer', '无答案'), size=13, color=RED, anchor='end', weight=700, o=0)

    sc.rect('bgs', bx, y_s, bw, bh, fill='#172136', stroke=DIM, sw=1.1, rx=5, o=0)
    sc.rect('bgn', bx, y_n, bw, bh, fill='#172136', stroke=DIM, sw=1.1, rx=5, o=0)

    sc.rect('bars', bx, y_s, bw * runs[0][1], bh, fill=TEAL, rx=5, o=0)
    sc.rect('barn', bx, y_n, max(3, bw * runs[0][2]), bh, fill=RED, rx=5, o=0)

    sc.text('vs', bx + bw + 8, y_s + 19, f'{runs[0][1]:.2f}', size=13, color=WHITE, anchor='start', weight=700, o=0)
    sc.text('vn', bx + bw + 8, y_n + 19, f'{runs[0][2]:.3f}', size=13, color=WHITE, anchor='start', weight=700, o=0)

    # Rule reminder line
    sc.text('rule', 200, 204, bi('Rule: answer only if Cedar’s score is higher',
                                '规则：Cedar 得分更高时才作答'),
            size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 244, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 244 + 19 + 5,
            bi('The answer must beat “no answer”; a tie loses',
               '答案分须高于“无答案”分，打平就不回答'),
            size=13, color=YELLOW, weight=700, o=0)

    def frame(idx, final=False):
        c, ps, pn, st = runs[idx]
        ans = (st == 'answered')
        return {
            'c-hdr': {'o': 1, 'text': bi(f'No-answer score: {c:.1f}', f'“无答案”得分：{c:.1f}'),
                      'fill': WHITE if final else YELLOW},
            'verdict': {'o': 1,
                        'text': bi('Answered: Cedar ✓', '回答：Cedar ✓') if ans else bi('Abstained ✕', '拒答 ✕'),
                        'fill': TEAL if ans else (RED if final else YELLOW)},
            'bars': {'o': 1, 'width': max(3, bw * ps), 'fill': TEAL if ans else BLUE},
            'barn': {'o': 1, 'width': max(3, bw * pn), 'fill': RED if final else YELLOW},
            'vs': {'o': 1, 'text': f'{ps:.2f}', 'fill': WHITE},
            'vn': {'o': 1, 'text': f'{pn:.2f}' if pn >= 0.01 else f'{pn:.3f}',
                   'fill': RED if final else YELLOW},
        }

    # Step 1: c = 0.0
    s1 = {'pbox': {'o': 1}, 'ptxt': {'o': 1}, 'ls': {'o': 1}, 'ln': {'o': 1},
          'bgs': {'o': 1}, 'bgn': {'o': 1}, 'rule': {'o': 1}}
    s1.update(frame(0))
    sc.change(bi(f'Made-up passage and scores: “Cedar” scores 6 and “no answer” 0. Cedar gets {runs[0][1]:.2f} of the probability.',
                 f'虚构篇章和打分：“Cedar”得 6 分，“无答案”得 0 分，Cedar 分到 {runs[0][1]:.2f} 的概率。'), s1)

    # Step 2: c = 4.0
    sc.change(bi(f'Raise the “no answer” score to 4. Cedar’s share shrinks to {runs[1][1]:.2f}, no answer grows to {runs[1][2]:.2f}. Cedar still wins.',
                 f'把“无答案”提到 4 分：Cedar 的概率降到 {runs[1][1]:.2f}，无答案升到 {runs[1][2]:.2f}，仍答 Cedar。'),
              frame(1))

    # Step 3: c = 5.5
    sc.change(bi(f'At 5.5, no answer grows to {runs[2][2]:.2f} and Cedar shrinks to {runs[2][1]:.2f}. Cedar’s score of 6 is still just higher.',
                 f'提到 5.5 分：无答案升到 {runs[2][2]:.2f}，Cedar 降到 {runs[2][1]:.2f}。Cedar 的 6 分仍略高。'),
              frame(2))

    # Step 4: c = 6.0 -> tie flips to abstain!
    sc.change(bi(f'At 6 the scores tie, so both get {runs[3][1]:.2f}. The rule says a tie means no answer.',
                 f'提到 6 分时两者打平，概率同为 {runs[3][1]:.2f}。按规则，打平就不回答。'),
              frame(3))

    # Step 5: Takeaway
    s5 = frame(3, final=True)
    s5.update({'tbar': {'o': 1}, 'ttxt': {'o': 1}})
    sc.change(bi('So this system answers only when its best answer outscores “no answer”. Raise that score and it goes silent.',
                 '所以这个系统只在最佳答案分高过“无答案”时才回答。把后者调高，它就会沉默。'), s5)

    return sc


dims['null-threshold-flip'] = scene_null_threshold_flip().write(OUT, 'null-threshold-flip')
print(json.dumps(dims))
