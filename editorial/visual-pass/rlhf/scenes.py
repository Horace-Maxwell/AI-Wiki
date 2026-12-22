import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('rlhf')
d = ns['demo']()
start = d['reference']
score = d['learned_reward']
targets = d['targets']                      # A over B, B over C, A over C
res = {r['beta']: r['policy'] for r in d['results']}
import numpy as np
early = ns['train_policy'](np.array(start), np.array(score), 1., steps=10)[0].tolist()
pc = lambda p: [round(100 * v) for v in p]
win = pc(targets)

OUT = R / 'public' / 'anim' / 'rlhf'
XS, BASE, MAXH = [40, 160, 280], 232, 112


def scene():
    sc = Scene(bi('How people’s choices reshape a chatbot', '人的选择怎样改变聊天模型'), h=312)
    sc.text('vote-1', 200, 26, bi(f'A beats B {win[0]}% · B beats C {win[1]}% · A beats C {win[2]}%',
                                  f'A 胜 B {win[0]}% · B 胜 C {win[1]}% · A 胜 C {win[2]}%'), size=14, weight=700, o=0)
    sc.text('mode', 200, 58, bi('how often the chatbot gives each answer', '聊天模型给出每个回答的比例'), size=13, fill=GREY, o=0)
    sc.line('base', 24, BASE, 376, BASE, stroke=DIM, width=1.5)
    for i, n in enumerate('ABC'):
        h = MAXH * start[i]
        sc.rect(f'bar-{i}', XS[i], BASE - h, 80, h, fill=BLUE, rx=3)
        sc.text(f'pc-{i}', XS[i] + 40, BASE - h - 8, f'{pc(start)[i]}%', size=15, weight=700)
        sc.text(f'nm-{i}', XS[i] + 40, BASE + 22, bi(f'answer {n}', f'回答 {n}'), size=14, weight=700)
        s = f'{score[i]:+.2f}' if round(score[i], 2) else '0'
        sc.text(f'sc-{i}', XS[i] + 40, BASE + 46, bi(f'score {s}', f'得分 {s}'), size=14, fill=GREY, o=0)
    sc.text('leash', 200, 303, bi('', ''), size=14, fill=YELLOW, weight=700, o=0)

    def bars(p, color=YELLOW):
        u = {}
        for i in range(3):
            h = MAXH * p[i]
            u[f'bar-{i}'] = {'y': BASE - h, 'height': h, 'fill': color}
            u[f'pc-{i}'] = {'y': BASE - h - 8, 'text': f'{pc(p)[i]}%', 'fill': color}
        return u

    sc.change(bi('A made-up chatbot has three answers to one question. At first it gives A 60% of the time.',
                 '虚构例子：聊天模型对一个问题有三种回答。起初 60% 的时候给 A。'),
              {**bars(start), 'mode': {'o': 1}})
    sc.change(bi('People compare answers two at a time. The top line says how often one is preferred.',
                 '人把回答两两比较。最上面一行是每一对里谁更常被选。'),
              {**bars(start, BLUE), 'vote-1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('A second model learns one score per answer from these choices. This is the “reward”.',
                 '另一个模型从这些选择里学出每个回答的分数，这叫“奖励”。'),
              {'vote-1': {'fill': WHITE}, **{f'sc-{i}': {'o': 1, 'fill': YELLOW} for i in range(3)}})
    sc.change(bi('The chatbot practises and moves toward higher scores. After 10 small updates, A is up and C is down.',
                 '聊天模型反复练习，向高分靠拢。小改 10 次后，A 涨了，C 降了。'),
              {**bars(early), **{f'sc-{i}': {'fill': GREY} for i in range(3)}})
    sc.change(bi(f'It settles at A {pc(res[1.0])[0]}%, not 100%: a rule also holds it near its old habits.',
                 f'最后停在 A 占 {pc(res[1.0])[0]}%，而不是 100%：另有一条规矩把它拉在旧习惯附近。'),
              {**bars(res[1.0]), 'leash': {'o': 1, 'text': bi('pull toward old habits: medium', '拉回旧习惯的力：中')}})
    sc.change(bi(f'Pull twice as hard and it changes less: A stops at {pc(res[2.0])[0]}%.',
                 f'把这股拉力加大一倍，它改得就少：A 只到 {pc(res[2.0])[0]}%。'),
              {**bars(res[2.0]), 'leash': {'text': bi('pull toward old habits: strong', '拉回旧习惯的力：强')}})
    sc.change(bi('Learning from human feedback (RLHF): people choose, a model learns their taste, the chatbot shifts, on a leash.',
                 '这就是“从人类反馈中学习”（RLHF）：人来选，模型学口味，聊天模型跟着改，但被拴着。'),
              {**bars(res[1.0], TEAL), 'leash': {'text': bi('pull toward old habits: medium', '拉回旧习惯的力：中'), 'fill': TEAL}})
    return sc


name = 'policy-gradient-to-oracle'
print(json.dumps({name: scene().write(OUT, name)}))
