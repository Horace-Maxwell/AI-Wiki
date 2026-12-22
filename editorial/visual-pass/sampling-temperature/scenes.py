import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
d = article_ns('sampling-temperature')['demo']()
share = {r['temperature']: [round(100 * p) for p in r['probabilities']] for r in d['results']}
assert all(sum(share[t]) == 100 for t in (1.0, 0.5, 0.25, 4.0)) and d['declared_correct_token'] == 1

OUT = R / 'public' / 'anim' / 'sampling-temperature'
COL = [BLUE, TEAL, PURPLE]
GX, GY, S = 30, 62, 20


def scene():
    sc = Scene(bi('Temperature: a dial for how bold to be', '温度：控制模型有多敢冒险'), h=322)
    sc.text('dial', 200, 24, bi('temperature 1', '温度 1'), size=17, fill=WHITE, weight=700)
    sc.text('head', 130, 50, bi('100 picks of the next word', '下一个词抽 100 次'), size=13, fill=GREY)
    for k in range(100):
        sc.rect(f's-{k}', GX + (k % 10) * S, GY + (k // 10) * S, S - 3, S - 3, fill=DIM, rx=3)
    for i, n in enumerate('ABC'):
        y = 110 + i * 56
        sc.rect(f'key-{i}', 262, y - 12, 14, 14, fill=COL[i], rx=3)
        sc.text(f'w-{i}', 284, y, bi(f'word {n}', f'词 {n}'), size=14, weight=700, anchor='start')
        sc.text(f'p-{i}', 284, y + 21, '?', size=15, anchor='start')
    sc.text('note', 200, 300, bi('', ''), size=14, fill=YELLOW, weight=700, o=0)

    def show(t, label, hot=None):
        u, k = {}, 0
        for i in range(3):
            for _ in range(share[t][i]):
                u[f's-{k}'] = {'fill': COL[i]}
                k += 1
            u[f'p-{i}'] = {'text': f'{share[t][i]}', 'fill': YELLOW if hot == i else WHITE}
            u[f'w-{i}'] = {'fill': YELLOW if hot == i else WHITE}
        u['dial'] = {'text': bi(f'temperature {label}', f'温度 {label}'), 'fill': YELLOW}
        return u

    s = show(1.0, '1', hot=0)
    s['dial']['fill'] = WHITE
    sc.change(bi(f'A made-up model chooses the next word. It draws A {share[1.0][0]} times in 100, on average.',
                 f'虚构例子：模型在挑下一个词。平均 100 次里有 {share[1.0][0]} 次抽到 A。'), s)
    s = show(0.5, '0.5', hot=0)
    sc.change(bi(f'Turn the temperature down to 0.5. The favourite grows stronger: A now gets {share[0.5][0]}.',
                 f'把温度调低到 0.5。热门词更强势：A 现在占 {share[0.5][0]} 次。'), s)
    sc.change(bi(f'Lower still and it almost always says A: {share[0.25][0]} times in 100.',
                 f'再调低，几乎总是说 A：100 次里 {share[0.25][0]} 次。'), show(0.25, '0.25', hot=0))
    sc.change(bi(f'Turn it up to 4 and the three words come out much more evenly: {share[4.0][0]}, {share[4.0][1]} and {share[4.0][2]}.',
                 f'调高到 4，三个词出现得平均多了：{share[4.0][0]}、{share[4.0][1]}、{share[4.0][2]}。'), show(4.0, '4', hot=2))
    s = show(0.25, '0.25', hot=1)
    s['note'] = {'o': 1, 'text': bi('here the right answer is B', '这里正确答案是 B')}
    sc.change(bi(f'Suppose the right word is B. At low temperature it appears only {share[0.25][1]} times: sure, but wrong.',
                 f'假设正确的词是 B。低温时它只出现 {share[0.25][1]} 次：很笃定，却是错的。'), s)
    s = show(1.0, '1')
    s['dial']['fill'] = WHITE
    s['note'] = {'text': bi('bold or safe is not the same as right', '大胆或保守，都不等于正确'), 'fill': YELLOW}
    sc.change(bi('Temperature changes how often each word is picked. It does not teach the model anything new.',
                 '温度只改变每个词被抽到的频率，并没有教给模型任何新东西。'), s)
    return sc


name = json.loads((Path(__file__).parent / 'placement.json').read_text())[0]['name']
print(json.dumps({name: scene().write(OUT, name)}))
