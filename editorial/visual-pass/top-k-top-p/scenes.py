import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
rows = article_ns('top-k-top-p')['demo']()['contexts']
flat, peak = rows[0], rows[1]
assert flat['top_k_ids'] == peak['top_k_ids'] == [0, 1]
assert len(flat['top_p_ids']) == 4 and peak['top_p_ids'] == [0]
pk = [round(100 * p) for p in peak['base']]
fk = [round(100 * p) for p in flat['base']]
kf, kp = sum(fk[:2]), sum(pk[:2])

OUT = R / 'public' / 'anim' / 'top-k-top-p'
X0, L = 30, 340
YS = {'flat': 62, 'peak': 160}
DATA = {'flat': fk, 'peak': pk}


def scene():
    sc = Scene(bi('Cutting off unlikely words before picking', '抽词之前，先剪掉不靠谱的词'), h=300)
    sc.text('h-flat', X0, YS['flat'] - 12, bi('case 1: model is unsure', '情况一：模型拿不准'), size=14, weight=700, anchor='start')
    sc.text('h-peak', X0, YS['peak'] - 12, bi('case 2: model is fairly sure', '情况二：模型比较有把握'), size=14, weight=700, anchor='start')
    for r, y in YS.items():
        x = X0
        for i, v in enumerate(DATA[r]):
            w = L * v / 100
            sc.rect(f'{r}-{i}', x + 1, y, w - 2, 40, fill=BLUE, rx=3)
            if v >= 25:
                sc.text(f'{r}-t{i}', x + w / 2, y + 25, f'{v}%', size=14, fill=BG, weight=700)
            x += w
        sc.text(f'{r}-sum', 200, y + 62, bi('', ''), size=13, weight=700, o=0)
    sc.text('small', 370, YS['peak'] - 12, bi(f'small ones: {pk[1]}% each', f'三个小词各 {pk[1]}%'), size=13, fill=GREY, anchor='end')
    sc.text('rule', 200, 262, bi('', ''), size=15, fill=YELLOW, weight=700, o=0)
    sc.text('rule2', 200, 288, bi('', ''), size=13, fill=GREY, o=0)

    def keep(r, n, color=YELLOW):
        u = {f'{r}-{i}': {'fill': color if i < n else DIM, 'o': 1} for i in range(4)}
        u.update({f'{r}-t{i}': {'fill': BG if i < n else WHITE} for i, v in enumerate(DATA[r]) if v >= 25})
        return u

    def both(a, b):
        return {k: {**a.get(k, {}), **b.get(k, {})} for k in set(a) | set(b)}

    def note(r, en, zh, color=WHITE):
        return {f'{r}-sum': {'o': 1, 'text': bi(en, zh), 'fill': color}}

    sc.change(bi('Two made-up moments. Each bar is all the chance for the next word, split among four words.',
                 '两个虚构情况。每根长条是下一个词的全部概率，分给四个词。'),
              {**{f'{r}-{i}': {'fill': YELLOW} for r in YS for i in range(4)}})
    s = both(keep('flat', 2), keep('peak', 2))
    s.update(note('flat', f'kept 2 words: only {kf}% of the chance', f'留 2 个词：只占 {kf}% 的概率', YELLOW))
    s.update(note('peak', f'kept 2 words: {kp}% of the chance', f'留 2 个词：占 {kp}% 的概率', YELLOW))
    s['rule'] = {'o': 1, 'text': bi('top-k: always keep k words (k = 2)', 'top-k：固定保留 k 个词（k = 2）')}
    sc.change(bi('First rule, top-k: keep a fixed number of the likeliest words, here two, whatever the case.',
                 '第一种规则 top-k：不管什么情况，固定留下最可能的几个词，这里是两个。'), s)
    s = both(keep('flat', 4), keep('peak', 0, BLUE))
    s.update({f'peak-{i}': {'fill': BLUE} for i in range(4)})
    s['peak-t0'] = {'fill': BG}
    s.update(note('flat', 'all 4 are needed to reach 80%', '要 4 个词才凑够 80%', YELLOW))
    s.update(note('peak', '', ''))
    s['rule'] = {'text': bi('top-p: add words until 80% is reached', 'top-p：从大到小加，够 80% 为止')}
    sc.change(bi('Second rule, top-p: add words, likeliest first, until they hold 80%. The unsure case needs all four.',
                 '第二种规则 top-p：从最可能的词加起，够 80% 才停。拿不准时四个全要。'), s)
    s = keep('peak', 1)
    s.update(note('peak', f'1 word already holds {pk[0]}%', f'1 个词就占了 {pk[0]}%', YELLOW))
    s.update(keep('flat', 4, BLUE))
    s['flat-sum'] = {'fill': WHITE}
    sc.change(bi('In the fairly sure case, the first word alone passes 80%, so all other words are dropped.',
                 '模型有把握时，第一个词就超过了 80%，其余的词全部去掉。'), s)
    s = {'rule2': {'o': 1, 'text': bi('then the next word is drawn from the kept ones', '之后只在留下的词里抽')}}
    s.update(keep('flat', 4, TEAL))
    s.update(keep('peak', 1, TEAL))
    s['peak-sum'] = {'fill': TEAL}
    s['flat-sum'] = {'fill': TEAL}
    sc.change(bi('So top-p keeps many words when the model is unsure and few when it is sure. Top-k always keeps two.',
                 '所以 top-p 拿不准时多留、有把握时少留；top-k 则永远留两个。'), s)
    return sc


name = json.loads((Path(__file__).parent / 'placement.json').read_text())[0]['name']
print(json.dumps({name: scene().write(OUT, name)}))
