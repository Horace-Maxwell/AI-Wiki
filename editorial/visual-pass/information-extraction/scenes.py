import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'information-extraction'
d = article_ns('information-extraction')['demo']()
docs = [x['text'] for x in d['documents']]
claims = {c['document']: c for c in d['extraction']['claims']}
rejected = {r['document']: r['reason'] for r in d['extraction']['rejected']}
a, no, may, said = claims['d0'], claims['d1'], claims['d2'], claims['d3']
assert a['polarity'] == 'positive' and no['polarity'] == 'negative' and may['modality'] == 'possible'
assert said['attribution'] == 'Cedar News' and a['attribution'] is None and rejected['d6'] == 'unsupported grammar'


def name(c, k):
    return c['fields'][k]['surface']


ROWS = [('buyer', bi('who buys', '买方')), ('bought', bi('who is bought', '被买方')), ('date', bi('date', '日期')),
        ('yes', bi('said to happen?', '说发生了吗')), ('who', bi('who says so', '谁说的'))]
Y0, DY = 108, 34


def values(c):
    ans = bi('no', '没有') if c['polarity'] == 'negative' else bi('maybe', '可能') if c['modality'] == 'possible' else bi('yes', '是')
    src = c['attribution']
    return {'buyer': name(c, 'subject'), 'bought': name(c, 'object'), 'date': c['date'], 'yes': ans,
            'who': src if src else bi('the sentence itself', '句子自己')}


ZH_LINE = {0: ('Aster Labs 公司收购了 Beacon Works，', '日期 2024-03-04。'),
           1: ('Aster Labs 公司没有收购 Beacon Works，', '日期 2024-03-04。'),
           2: ('Harbor Group 公司可能收购 Delta Labs，', '日期 2025-01-02。'),
           3: ('据 Cedar News，Elm Corp 公司', '于 2023-11-20 收购了 Fern Labs。'),
           6: ('Ivy Corp 公司被 Juniper Labs 收购，', '日期 2024-06-07。')}


def zh_name(v):
    return v if v[:1].isdigit() else v + (' 这家媒体' if v == 'Cedar News' else ' 公司')


def as_bi(v):
    return v if isinstance(v, dict) else bi(v, zh_name(v))


def scene():
    sc = Scene(bi('Turning a sentence into a filled-in form', '把一句话填进一张表'), h=318)
    sc.rect('s-box', 14, 14, 372, 62, fill='#172136', stroke=DIM, sw=1.3, rx=8)
    sc.text('s1', 200, 40, bi('Aster Labs acquired Beacon Works', ZH_LINE[0][0]), size=13)
    sc.text('s2', 200, 62, bi('on 2024-03-04.', ZH_LINE[0][1]), size=13)
    for i, (k, label) in enumerate(ROWS):
        y = Y0 + i * DY
        sc.rect(f'c-{k}', 150, y, 236, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
        sc.text(f'l-{k}', 138, y + 19, label, size=13, fill=GREY, anchor='end', o=0)
        sc.text(f'v-{k}', 268, y + 19, as_bi(values(a)[k]), size=13, o=0)
    sc.text('end', 200, 302, bi('Keep the “no”, the “maybe” and who said it.', '“没有”“可能”和说话人都要留住。'),
            size=13, fill=YELLOW, o=0)

    def fill(c, hot):
        v = values(c)
        return {f'v-{k}': {'o': 1, 'text': as_bi(v[k]), 'fill': YELLOW if k in hot else WHITE} for k, _ in ROWS}

    sc.change(bi('Here is one made-up sentence. A program wants its facts in a form with the same boxes every time.',
                 '这是一句虚构的话。程序想把里面的事实填进一张格子固定的表。'),
              {'s1': {'fill': YELLOW}, 's2': {'fill': YELLOW},
               **{f'{p}-{k}': {'o': 1} for p in 'cl' for k, _ in ROWS}})
    sc.change(bi('It copies the two company names and the date into their boxes.',
                 '它把两个公司名和日期抄进对应的格子。'),
              {'s1': {'fill': WHITE}, 's2': {'fill': WHITE}, **fill(a, ['buyer', 'bought', 'date'])})

    def sentence(i):
        t = docs[i]
        cut = t.index(' on ') + 1
        return {'s1': {'text': bi(t[:cut].strip(), ZH_LINE[i][0]), 'fill': WHITE},
                's2': {'text': bi(t[cut:], ZH_LINE[i][1]), 'fill': WHITE}}

    s = {**sentence(1), **fill(no, ['yes'])}
    s['s1']['fill'] = YELLOW
    sc.change(bi('Now the sentence says “did not acquire”. Same names, but the answer box must say no.',
                 '换一句写的是“没有收购”。名字一样，这一格必须填“没有”。'), s)
    s = {**sentence(2), **fill(may, ['buyer', 'bought', 'date', 'yes'])}
    s['s1']['fill'] = YELLOW
    sc.change(bi('Another sentence says “may acquire”. The form must say maybe, not yes.',
                 '另一句说的是“可能收购”。这一格要填“可能”，不能填“是”。'), s)
    s = {**sentence(3), **fill(said, ['who'])}
    s['s1']['fill'] = YELLOW
    sc.change(bi('This one starts “According to Cedar News”. The form records who is making the claim.',
                 '这句开头是“据 Cedar News”（一家媒体）。表里要记下这话是谁说的。'), s)
    t, i = docs[6], 6
    cut = t.index(' on ') + 1
    s = {'s1': {'text': bi(t[:cut].strip(), ZH_LINE[i][0]), 'fill': YELLOW},
         's2': {'text': bi(t[cut:], ZH_LINE[i][1]), 'fill': WHITE}}
    for k, _ in ROWS:
        s[f'v-{k}'] = {'text': bi('?', '？'), 'fill': YELLOW}
    sc.change(bi('“Was acquired by” is wording this small program does not know, so it fills nothing and sets the line aside.',
                 '倒过来说的“被收购”，这个小程序不认识，于是不填，先放到一边。'), s)
    s = {**sentence(3), **fill(said, [])}
    s['end'] = {'o': 1}
    sc.change(bi('Pulling facts from text means filling boxes, without dropping the words that change their meaning.',
                 '从文字里抽事实就是填格子，而且不能丢掉改变意思的那些词。'), s)
    return sc


print(json.dumps({'sentence-into-form': scene().write(OUT, 'sentence-into-form')}))
