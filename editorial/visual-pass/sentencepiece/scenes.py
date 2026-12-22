import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
ns = article_ns('sentencepiece')
proc = ns['train']()[0]
typed = ns['demo']()['models']['unigram']
plain = ns['inspect'](proc, 'AI lab')
assert typed['ids'] == plain['ids'] and typed['decoded'] == 'AI lab' and len(typed['ids']) == 2
ids, pieces = typed['ids'], typed['pieces']
OUT = R / 'public' / 'anim' / 'sentencepiece'

sc = Scene(bi('Text to numbers and back again', '文字变编号，再变回来'), h=300)
chars = ['Ａ', 'I', '␣', '␣', 'l', 'a', 'b']
X = [74 + i * 44 for i in range(7)]
sc.text('r0', 16, 46, bi('typed', '打的字'), size=13, fill=GREY, anchor='start', o=0)
for i, c in enumerate(chars):
    sc.rect(f'a{i}', X[i], 26, 38, 32, fill=CARD, stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text(f'at{i}', X[i] + 19, 48, c, size=17, weight=700, o=0)
sc.text('wd', X[0] + 19, 76, bi('wide', '宽体'), size=13, fill=GREY, o=0)
sc.text('r1', 16, 112, bi('tidied', '整理后'), size=13, fill=GREY, anchor='start', o=0)
for i, c in enumerate(['A', 'I', '␣', 'l', 'a', 'b']):
    sc.rect(f'b{i}', X[i], 92, 38, 32, fill=CARD, stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text(f'bt{i}', X[i] + 19, 114, c, size=17, weight=700, o=0)
sc.text('r2', 16, 176, bi('pieces', '小块'), size=13, fill=GREY, anchor='start', o=0)
sc.text('r3', 16, 222, bi('numbers', '编号'), size=13, fill=GREY, anchor='start', o=0)
for k, (x, w) in enumerate([(74, 82), (162, 170)]):
    sc.rect(f'p{k}', x, 156, w, 32, fill=CARD, stroke=TEAL, sw=1.5, rx=6, o=0)
    sc.text(f'pt{k}', x + w / 2, 178, bi(pieces[k], pieces[k] + '\u200a'), size=17, weight=700, o=0)
    sc.rect(f'n{k}', x + w / 2 - 24, 204, 48, 28, fill=CARD, stroke=BLUE, sw=1.5, rx=14, o=0)
    sc.text(f'nt{k}', x + w / 2, 224, str(ids[k]), size=17, fill=BLUE, weight=700, o=0)
sc.rect('back', 74, 250, 302, 36, fill=CARD, stroke=DIM, sw=1.3, rx=7, o=0)
sc.text('r4', 16, 273, bi('back', '变回来'), size=13, fill=GREY, anchor='start', o=0)
sc.text('backt', 225, 274, bi(f"“{typed['decoded']}”", f"「{typed['decoded']}」"), size=18, weight=700, o=0)

on = lambda *names: {i: {'o': 1} for i in names}
sc.change(bi('Someone types this, with a wide “Ａ” and two spaces (shown as ␣). A language model needs numbers.',
             '有人打了这串字：一个宽体“Ａ”，两个空格（画作 ␣）。语言模型要的却是编号。'),
          {**on('r0', 'wd'), **{f'a{i}': {'o': 1, 'stroke': YELLOW} for i in range(7)}, **{f'at{i}': {'o': 1} for i in range(7)}})
s = on('r1', *[f'b{i}' for i in range(6)], *[f'bt{i}' for i in range(6)])
for i in (0, 2):
    s[f'b{i}'] = {'o': 1, 'stroke': YELLOW}; s[f'bt{i}'] = {'o': 1, 'fill': YELLOW}
s.update({f'a{i}': {'stroke': DIM} for i in (1, 2, 4, 5, 6)})
s.update({'a0': {'stroke': YELLOW}, 'a3': {'stroke': YELLOW, 'o': 0.35}, 'at3': {'o': 0.35}})
sc.change(bi('First the tool tidies the text: the wide “Ａ” becomes a normal “A”, and two spaces become one.',
             '工具先把文字整理一遍：宽体“Ａ”换成普通的“A”，两个空格并成一个。'), s)
s = on('r2', 'p0', 'p1', 'pt0', 'pt1')
s['p0']['stroke'] = YELLOW; s['p1']['stroke'] = YELLOW
s.update({'a0': {'stroke': DIM}, 'a3': {'stroke': DIM}, 'b0': {'stroke': DIM}, 'bt0': {'fill': WHITE}, 'b2': {'stroke': DIM}, 'bt2': {'fill': WHITE}})
sc.change(bi('Next it cuts the text into pieces from a list it learned earlier. The mark ▁ stands for a space.',
             '接着按它事先学会的一张清单，把文字切成小块。记号 ▁ 代表一个空格。'), s)
s = on('r3', 'n0', 'n1', 'nt0', 'nt1')
s.update({'p0': {'stroke': TEAL}, 'p1': {'stroke': TEAL}, 'n0': {'o': 1, 'stroke': YELLOW}, 'n1': {'o': 1, 'stroke': YELLOW},
          'nt0': {'o': 1, 'fill': YELLOW}, 'nt1': {'o': 1, 'fill': YELLOW}})
sc.change(bi(f'Each piece has a number in that list. Only the numbers are passed on: {ids[0]} and {ids[1]}.',
             f'清单里每个小块都有编号。往下传的只有编号：{ids[0]} 和 {ids[1]}。'), s)
sc.change(bi('Turn the numbers back into text and you get “AI lab”. The wide letter and the extra space are lost.',
             '把编号变回文字，得到“AI lab”。宽体字母和多出的空格找不回来了。'),
          {**on('r4', 'back', 'backt'), 'back': {'o': 1, 'stroke': YELLOW}, 'backt': {'o': 1, 'fill': YELLOW},
           'n0': {'stroke': BLUE}, 'n1': {'stroke': BLUE}, 'nt0': {'fill': BLUE}, 'nt1': {'fill': BLUE}})
s = {'wd': {'o': 0}, 'back': {'stroke': DIM}, 'backt': {'fill': WHITE}, 'a3': {'o': 0}, 'at3': {'o': 0},
     'a0': {'stroke': YELLOW}, 'at0': {'text': 'A', 'fill': YELLOW}}
for i, x in [(4, 3), (5, 4), (6, 5)]:
    s[f'a{i}'] = {'x': X[x]}; s[f'at{i}'] = {'x': X[x] + 19}
for k in (0, 1):
    s[f'n{k}'] = {'stroke': YELLOW}; s[f'nt{k}'] = {'fill': YELLOW}
sc.change(bi(f'A plain “AI lab” gives the same {ids[0]} and {ids[1]}. From the numbers, nobody can tell which one was typed.',
             f'直接打普通的“AI lab”，编号同样是 {ids[0]} 和 {ids[1]}。只看编号，分不出原来打的是哪个。'), s)
print(json.dumps({'typed-text-to-numbers': sc.write(OUT, 'typed-text-to-numbers')}))
