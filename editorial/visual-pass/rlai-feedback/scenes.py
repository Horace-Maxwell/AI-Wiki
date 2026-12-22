import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
d = article_ns('rlai-feedback')['demo']()
utility, bonus = d['utility'], d['style_bonus']
judged = [u + b for u, b in zip(utility, bonus)]
start = [40, 40, 20]                                   # the article's reference shares
end = [round(100 * p) for p in d['distilled_policy']]
reward = d['learned_reward']
assert utility == [1.0, 0.4, -0.5] and end[2] > start[2] and end[0] > start[0]

OUT = R / 'public' / 'anim' / 'rlai-feedback'
XS, BASE, MAXH = [40, 160, 280], 244, 100


def scene():
    sc = Scene(bi('When an AI does the judging', '让 AI 来当评委'), h=328)
    sc.text('r1', 200, 24, bi('how good each answer really is', '每个回答实际有多好'), size=13, fill=GREY, o=0)
    sc.text('r2', 200, 74, bi('what the AI judge sees', 'AI 评委眼里的分数'), size=13, fill=GREY, o=0)
    for i, n in enumerate('ABC'):
        cx = XS[i] + 40
        sc.text(f'u-{i}', cx, 48, f'{utility[i]:+.1f}', size=16, weight=700, o=0)
        sc.text(f'j-{i}', cx, 100, f'{judged[i]:+.1f}', size=16, weight=700, o=0)
        h = MAXH * start[i] / 100
        sc.rect(f'bar-{i}', XS[i], BASE - h, 80, h, fill=BLUE, rx=3)
        sc.text(f'pc-{i}', cx, BASE - h - 8, f'{start[i]}%', size=15, weight=700)
        sc.text(f'nm-{i}', cx, BASE + 22, bi(f'answer {n}', f'回答 {n}'), size=14, weight=700)
    sc.line('base', 24, BASE, 376, BASE, stroke=DIM, width=1.5)
    sc.text('note', 200, 296, bi('bars: how often the chatbot gives each', '柱子：聊天模型给出各回答的比例'), size=13, fill=GREY)
    sc.text('sum', 200, 319, bi('', ''), size=13, fill=YELLOW, weight=700, o=0)

    def bars(p, colors):
        u = {}
        for i in range(3):
            h = MAXH * p[i] / 100
            u[f'bar-{i}'] = {'y': BASE - h, 'height': h, 'fill': colors[i]}
            u[f'pc-{i}'] = {'y': BASE - h - 8, 'text': f'{p[i]}%', 'fill': colors[i]}
        return u

    sc.change(bi('A made-up chatbot with three answers. A is good, B is so-so, C is unhelpful but nicely written.',
                 '虚构例子：三个回答。A 好，B 一般，C 没什么用，但文笔漂亮。'),
              {'r1': {'o': 1}, **{f'u-{i}': {'o': 1, 'fill': YELLOW} for i in range(3)}, **bars(start, [BLUE] * 3)})
    sc.change(bi('Asking people is slow, so an AI judge compares the answers. But this judge loves nice writing.',
                 '请人评判太慢，改让 AI 当评委。可这个评委偏爱漂亮文笔。'),
              {**{f'u-{i}': {'fill': WHITE} for i in range(3)}, 'r2': {'o': 1},
               **{f'j-{i}': {'o': 1, 'fill': WHITE} for i in range(3)},
               'j-2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'C gets {bonus[2]} bonus points for style. To the judge, C is now exactly as good as A.',
                 f'C 凭文笔多拿 {bonus[2]} 分。在评委眼里，C 和 A 一样好。'),
              {'j-0': {'fill': YELLOW}, 'u-2': {'fill': YELLOW}})
    sc.change(bi('The chatbot practises to please the judge. A rises, and so does C, the unhelpful one.',
                 '聊天模型练习讨好评委。A 变多了，没用的 C 也跟着变多。'),
              {**bars(end, [BLUE, BLUE, YELLOW]), 'j-0': {'fill': WHITE}, 'j-2': {'fill': WHITE}, 'u-2': {'fill': WHITE}})
    sc.change(bi('The judge’s taste has moved into the chatbot. No person ever said that C was good.',
                 '评委的口味进了聊天模型。从来没有人说过 C 好。'),
              {'sum': {'o': 1, 'text': bi('C: really −0.5, rewarded like A', 'C：实际 −0.5，却和 A 同样受奖励')},
               'j-2': {'fill': YELLOW}, **bars(end, [BLUE, BLUE, RED])})
    sc.change(bi('AI feedback is cheap and fast, but check the judge: its mistakes become training material.',
                 'AI 反馈又快又省，但要检查评委：它的错误会变成训练材料。'),
              {'sum': {'text': bi('who checks the judge?', '谁来检查评委？')}, 'j-2': {'fill': WHITE}})
    return sc


assert abs(reward[0] - reward[2]) < 1e-9
name = json.loads((Path(__file__).parent / 'placement.json').read_text())[0]['name']
print(json.dumps({name: scene().write(OUT, name)}))
