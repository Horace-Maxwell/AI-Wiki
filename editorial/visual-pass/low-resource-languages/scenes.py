import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'low-resource-languages'
ns = article_ns('low-resource-languages')
pool, _ = ns['invented_data']()
rare = [r for r in pool if r['group'] == 'rare' and r['cue'] == 'bright']
assert rare and all(r['label'] == 0 for r in rare) and len(rare) == 2
borrow = [ns['posterior'](ns['fit'](rare[:k], {'bright': .9, 'dim': .1}), 'rare', 'bright') for k in range(3)]
fresh = [ns['posterior'](ns['fit'](rare[:k]), 'rare', 'bright') for k in range(3)]
assert borrow[1]['mean'] > .5 > borrow[2]['mean'] and fresh[1]['mean'] < .5
X0, FULL = 20, 360


def pct(p):
    return f'{100 * p["mean"]:.0f}%'


def scene():
    sc = Scene(bi('Borrowing from a big language can mislead', '向大语言“借经验”，也可能借错'), h=324)
    sc.text('q', 200, 26, bi('small language: does this word mean “yes”?', '小语言里：这个词表示“是”吗？'), size=14, weight=700)
    for k, y, t in (('b', 66, bi('starts with the big language’s habit', '带着大语言的习惯起步')),
                    ('f', 156, bi('starts with no opinion', '不带任何看法起步'))):
        p = (borrow if k == 'b' else fresh)[0]
        sc.text(f'h{k}', X0, y, t, size=13, fill=GREY, anchor='start', o=0)
        sc.rect(f'bg{k}', X0, y + 12, FULL, 20, fill='#172136', rx=4, o=0)
        sc.rect(f'f{k}', X0, y + 12, FULL * p['mean'], 20, fill=BLUE, rx=4, o=0)
        sc.text(f'v{k}', X0, y + 54, bi(f'belief in “yes”: {pct(p)}', f'认为“是”的把握：{pct(p)}'), size=14, weight=700, anchor='start', o=0)
        sc.text(f'd{k}', 380, y + 54, '', size=14, weight=700, anchor='end', o=0)
    sc.line('half', X0 + FULL / 2, 72, X0 + FULL / 2, 104, stroke=WHITE, width=1.5, dash='4 4', o=0)
    sc.line('half2', X0 + FULL / 2, 162, X0 + FULL / 2, 194, stroke=WHITE, width=1.5, dash='4 4', o=0)
    sc.text('ex', 200, 260, bi('examples seen: none', '看到的例子：还没有'), size=14, o=0)
    sc.text('end', 200, 306, bi('Borrowed knowledge needs checking.', '借来的经验要用本地例子核对。'), size=13, fill=YELLOW, o=0)

    def at(k, n, color):
        out = {'ex': {'o': 1, 'text': bi(f'examples saying “no”: {n}', f'说“不是”的例子：{n} 个'), 'fill': YELLOW}}
        for key, ps in (('b', borrow), ('f', fresh)):
            p = ps[n]
            say = p['mean'] > .5
            out[f'f{key}'] = {'width': FULL * p['mean'], 'fill': color}
            out[f'v{key}'] = {'text': bi(f'belief in “yes”: {pct(p)}', f'认为“是”的把握：{pct(p)}'), 'fill': YELLOW}
            out[f'd{key}'] = {'o': 1, 'text': bi('says yes ✗', '回答“是” ✗') if say else bi('says no ✓', '回答“不是” ✓'),
                              'fill': RED if say else TEAL}
        return out

    sc.change(bi('A made-up small language: here the word means “no”, though the big language suggests “yes”.',
                 '虚构的小语言：这里这个词其实表示“不是”，大语言的习惯却指向“是”。'),
              {'q': {'fill': YELLOW}})
    s = {'q': {'fill': WHITE}, 'half': {'o': 1}, 'half2': {'o': 1}}
    for k in 'bf':
        s.update({f'h{k}': {'o': 1}, f'bg{k}': {'o': 1}, f'f{k}': {'o': 1, 'fill': YELLOW}, f'v{k}': {'o': 1, 'fill': YELLOW}})
    s['ex'] = {'o': 1}
    sc.change(bi(f'With no local examples, one learner is already {pct(borrow[0])} sure of “yes”. The other is undecided.',
                 f'还没有本地例子时，一个已经有 {pct(borrow[0])} 把握认为“是”，另一个五五开。'), s)
    sc.change(bi('One local example says “no”. The fresh learner switches at once. The borrower still says “yes”.',
                 '来了一个本地例子说“不是”。白手起家的马上改口，借经验的还说“是”。'), at('b', 1, BLUE))
    sc.change(bi('After a second example the borrower finally switches too.',
                 '再来第二个例子，借经验的那个才终于改口。'), at('b', 2, BLUE))
    sc.change(bi('Here the borrowed habit was wrong, so it cost extra examples. When habits match, borrowing can help.',
                 '这里借来的习惯是错的，所以要多花例子纠正。两边习惯一致时，借经验才可能帮上忙。'),
              {'ex': {'fill': WHITE}, 'vb': {'fill': WHITE}, 'vf': {'fill': WHITE}, 'end': {'o': 1}})
    return sc


print(json.dumps({'borrowed-habit': scene().write(OUT, 'borrowed-habit')}))
