import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('multi-armed-bandits')
d = ns['demo']()
actions = [p['action'] for p in d['hand']['path']]
rewards = [int(p['observed']) for p in d['hand']['path']]
means = [.25, .45, .7]          # the hidden chances in the article's invented machine
assert actions == [0, 1, 2, 2, 0, 2] and rewards == [1, 0, 1, 1, 0, 1] and d['estimates'] == [.5, 0, 1]

OUT = R / 'public' / 'anim' / 'multi-armed-bandits'
NAME = 'learn-only-what-you-press'
XS = [78, 200, 322]
NAMES = 'ABC'


def scene():
    sc = Scene(bi('You only learn about the button you press', '按哪个按钮，才知道哪个的结果'), h=304)
    for a, x in enumerate(XS):
        sc.rect(f'b{a}', x - 28, 18, 56, 56, rx=28, fill='#172136', stroke=DIM, stroke_width=2.5, o=0)
        sc.text(f'bn{a}', x, 53, NAMES[a], size=20, fill=WHITE, weight=700, o=0)
        for k in range(3):
            sc.rect(f'r{a}{k}', x - 40 + 28 * k, 99, 24, 22, rx=6, fill='#26324d', o=0)
            sc.text(f'rt{a}{k}', x - 28 + 28 * k, 115, '', size=14, fill=BG, weight=700, o=0)
        sc.text(f'c{a}', x, 156, bi('no tries yet', '还没按过'), size=13, fill=GREY, o=0)
        sc.text(f'g{a}', x, 188, '?', size=20, fill=WHITE, weight=700, o=0)
        sc.text(f't{a}', x, 232, bi(f'really {means[a]:.0%}', f'实际 {means[a]:.0%}'), size=15, fill=TEAL, weight=700, o=0)
    sc.text('hdr', 200, 138, bi('results seen', '看到的结果'), size=13, fill=GREY, o=0)
    sc.text('sum', 200, 272, bi('number: share of wins seen', '数字：看到的赢的比例'), size=13, fill=GREY, o=0)

    base = {f'{k}{a}': {'o': 1} for a in range(3) for k in ('b', 'bn', 'c', 'g')}
    base.update({f'r{a}{k}': {'o': 1} for a in range(3) for k in range(3)})
    base['sum'] = {'o': 1}
    sc.change(bi('A made-up machine has three buttons. Each pays with its own hidden chance. Which one is best?',
                 '虚构机器有三个按钮，各有一个看不见的中奖机会。哪个最好？'),
              {**base, **{f'b{a}': {'o': 1, 'stroke': YELLOW} for a in range(3)}})
    caps = [('Press A: it pays. A looks perfect so far. B and C stay unknown.', '按 A：中了。目前 A 看着百发百中，B 和 C 仍是未知。'),
            ('Press B: nothing. One miss does not mean B never pays.', '按 B：没中。一次没中，不代表 B 永远不中。'),
            ('Press C: it pays. On that turn, nobody learns what A or B would have given.', '按 C：中了。这一回若按 A 或 B 会怎样，谁也不知道。'),
            ('Press C again: it pays again.', '再按 C：又中了。'),
            ('Press A again: nothing this time. A drops from 100% to 50%.', '再按 A：这次没中。A 从 100% 掉到 50%。'),
            ('Press C once more: paid. Three for three, but three tries are very few.', '再按一次 C：又中。三次全中，可三次实在太少。')]
    seen = [[], [], []]
    for i, (a, r) in enumerate(zip(actions, rewards)):
        k = len(seen[a])
        seen[a].append(r)
        won, n = sum(seen[a]), len(seen[a])
        st = {f'b{j}': {'stroke': YELLOW if j == a else DIM} for j in range(3)}
        st.update({f'r{a}{k}': {'fill': TEAL if r else RED}, f'rt{a}{k}': {'o': 1, 'text': '✓' if r else '✗'},
                   f'c{a}': {'text': bi(f'{won} of {n} paid', f'{n} 次中 {won} 次')},
                   'hdr': {'o': 0}})
        for j in range(3):
            st[f'g{j}'] = {'fill': YELLOW if j == a else WHITE}
        st[f'g{a}']['text'] = bi(f'{won / n:.0%}', f'{won / n:.0%}')
        sc.change(bi(*caps[i]), st)
    sc.change(bi('The real chances: C is best, but B is far better than its 0% and C far below 100%. Keep trying.',
                 '真实机会：C 最好，但 B 远不是 0%，C 也远不到 100%。还得多试。'),
              {**{f't{a}': {'o': 1} for a in range(3)}, 'b2': {'stroke': TEAL}, 'g1': {'fill': YELLOW}, 'g2': {'fill': YELLOW}})
    return sc


print(json.dumps({NAME: scene().write(OUT, NAME)}))
