import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
ns = article_ns('sentiment-analysis')
res = ns['analyze']('battery great but screen slow')
great, slow = [e['value'] for e in res['evidence']]
total = great + slow
assert res['aspects']['battery']['label'] == 'positive' and res['aspects']['screen']['label'] == 'negative' and total > 0
OUT = R / 'public' / 'anim' / 'sentiment-analysis'
num = lambda v: f'{v:+g}'.replace('-', '−')

sc = Scene(bi('Who is the praise about?', '夸的到底是哪一样？'), h=290)
words = [('battery', 20, 76), ('great', 102, 62), ('but', 170, 46), ('screen', 222, 72), ('slow', 300, 60)]
for i, (w, x, wd) in enumerate(words):
    sc.rect(f'w{i}', x, 30, wd, 32, fill=CARD, stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text(f't{i}', x + wd / 2, 51, bi(w, ['电池', '很棒', '但是', '屏幕', '很慢'][i]), size=15, weight=700, o=0)
sc.text('g', 133, 90, num(great), size=17, fill=TEAL, weight=700, o=0)
sc.text('s', 330, 90, num(slow), size=17, fill=RED, weight=700, o=0)
sc.line('cut', 193, 68, 193, 132, stroke=YELLOW, sw=2, dash='5 4', o=0)
sc.rect('sum', 100, 140, 200, 58, fill=CARD, stroke=DIM, sw=1.3, rx=8, o=0)
sc.text('sum1', 200, 164, f'{num(great)} − {abs(slow):g} = {num(total)}', size=16, weight=700, o=0)
sc.text('sum2', 200, 186, bi('one score: “good”', '一个总分：“好评”'), size=13, fill=YELLOW, o=0)
sc.text('x1', 320, 178, '✗', size=26, fill=RED, weight=700, o=0)
sc.arrow('a1', 133, 100, 90, 166, color=TEAL, o=0)
sc.arrow('a2', 330, 100, 310, 166, color=RED, o=0)
for k, (x, name, verdict, col) in enumerate([(20, 'battery', bi('praised ✓', '被夸 ✓'), TEAL),
                                             (220, 'screen', bi('complained about ✗', '被嫌 ✗'), RED)]):
    sc.rect(f'r{k}', x, 172, 160, 58, fill=CARD, stroke=col, sw=1.6, rx=8, o=0)
    sc.text(f'rn{k}', x + 80, 195, bi(name, ['电池', '屏幕'][k]), size=15, weight=700, o=0)
    sc.text(f'rv{k}', x + 80, 218, verdict, size=13, fill=col, weight=700, o=0)
sc.text('end', 200, 266, bi('Ask: good or bad about what?', '要问：好或差，说的是什么？'), size=15, fill=YELLOW, weight=700, o=0)

s = {f'{k}{i}': {'o': 1} for k in 'wt' for i in range(5)}
for i in range(5):
    s[f'w{i}'] = {'o': 1, 'stroke': YELLOW}
sc.change(bi('A made-up review: “battery great but screen slow”. Is this a good review or a bad one?',
             '一条虚构评价：“电池很棒，但是屏幕很慢”（程序读的是英文原句）。算好评还是差评？'), s)
sc.change(bi(f'The program has a short list of opinion words with scores: “great” is {num(great)}, “slow” is {num(slow)}.',
             f'程序有一张带分数的评价词小清单：“很棒”记 {num(great)}，“很慢”记 {num(slow)}。'),
          {'w0': {'stroke': DIM}, 'w2': {'stroke': DIM}, 'w3': {'stroke': DIM}, 'w1': {'stroke': YELLOW}, 'w4': {'stroke': YELLOW}, 'g': {'o': 1}, 's': {'o': 1}})
sc.change(bi('Add them into one score and the review just looks good. The complaint about the screen has vanished.',
             '加成一个总分，整条评价就只显得“好”。对屏幕的抱怨不见了。'),
          {'w1': {'stroke': DIM}, 'w4': {'stroke': DIM}, 'sum': {'o': 1, 'stroke': YELLOW}, 'sum1': {'o': 1, 'fill': YELLOW}, 'sum2': {'o': 1}})
sc.change(bi('Better: cross out the total and cut the sentence at “but”, so each half is read on its own.',
             '换个办法：划掉总分，在“but”（但是）处把句子切开，两半分开读。'),
          {'x1': {'o': 1}, 'cut': {'o': 1}, 'w2': {'stroke': YELLOW}, 'sum': {'stroke': DIM}, 'sum1': {'fill': GREY}, 'sum2': {'fill': GREY}})
s = {'sum': {'o': 0}, 'sum1': {'o': 0}, 'sum2': {'o': 0}, 'x1': {'o': 0}, 'w2': {'stroke': DIM}, 'a1': {'o': 1}, 'a2': {'o': 1},
     'w0': {'stroke': YELLOW}, 'w3': {'stroke': YELLOW}}
s.update({f'{k}{i}': {'o': 1} for k in ('r', 'rn', 'rv') for i in range(2)})
sc.change(bi('Give each score to the thing named in the same half. The battery is praised; the screen is not.',
             '把分数记给同一半里提到的东西：电池得到夸奖，屏幕挨了批评。'), s)
sc.change(bi('So ask what the opinion is about, not only “good or bad?”. Simple word rules like these can still be fooled.',
             '所以别只问好评还是差评，还要问说的是什么。这种简单的词语规则仍然会上当。'), {'end': {'o': 1}, 'w0': {'stroke': TEAL}, 'w3': {'stroke': RED}})
print(json.dumps({'one-review-two-targets': sc.write(OUT, 'one-review-two-targets')}))
