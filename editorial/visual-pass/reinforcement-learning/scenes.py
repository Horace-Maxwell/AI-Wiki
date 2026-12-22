import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('reinforcement-learning')
Arcade = ns['Arcade']
search = ns['search']

policies = [[0, 0], [1, 0], [1, 1]]
learned = search(Arcade(41), policies, episodes_per_policy=200)
hist = learned['history']   # checkpoints at 1, 5, 20, 50, 200 episodes
true_v2 = 0.9 * 1.6 / (1 - 0.4 * 0.9 - 0.4 * 0.9 ** 2)   # 4.556962

OUT = R / 'public' / 'anim' / 'reinforcement-learning'
dims = {}


def scene_sampled_policy_search():
    sc = Scene(bi('Which way to play scores best? Try them',
                  '哪种玩法得分高？试了才知道'), h=304)

    base_y = 200
    top_y = 56
    max_v = 5.4

    def y_of(v):
        return base_y - (v / max_v) * (base_y - top_y)

    sc.text('ep-lbl', 200, 24, '', size=14, color=YELLOW, weight=700, o=0)
    sc.line('base', 34, base_y, 366, base_y, color=GREY, sw=1.5, o=0)
    sc.line('ref2', 34, y_of(true_v2), 260, y_of(true_v2), color=TEAL, sw=1.4, dash='4 3', o=0)
    sc.text('ref2-t', 36, y_of(true_v2) - 8, bi(f'exact for go, spin: {true_v2:.2f}', f'前进+转盘的真值 {true_v2:.2f}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    bw = 74
    xs = [54, 163, 272]
    lbls = [bi('Leave', '立刻离开'), bi('Go, leave', '前进+离开'), bi('Go, spin', '前进+转盘')]
    cols = [GREY, BLUE, TEAL]

    for i in range(3):
        sc.rect(f'b-{i}', xs[i], base_y, bw, 0, fill=cols[i], rx=5, o=0)
        sc.text(f'v-{i}', xs[i] + bw / 2, base_y - 8, '', size=14, color=WHITE, weight=700, o=0)
        sc.text(f'l-{i}', xs[i] + bw / 2, base_y + 20, lbls[i], size=13, color=WHITE, weight=700, o=0)

    sc.text('sub', 200, base_y + 39, bi('Average score in this run', '本次运行的平均得分'),
            size=13, color=GREY, o=0)

    sc.rect('tbar', 16, 252, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 252 + 19 + 5,
            bi('After many tries, go and spin wins here',
               '试得够多后，本例中前进+转盘胜出'),
            size=13, color=YELLOW, weight=700, o=0)

    def frame(idx, final=False):
        ep = hist[idx]['episodes_per_policy']
        ms = hist[idx]['means']
        ch = {'ep-lbl': {'o': 1, 'text': bi(f'{ep} {"tries" if ep > 1 else "try"} per rule',
                                            f'每种玩法试 {ep} 次'),
                         'fill': TEAL if final else YELLOW}}
        for i, val in enumerate(ms):
            h = max(4, (val / max_v) * (base_y - top_y))
            c = TEAL if (final and i == 2) else YELLOW if (not final and i == 2) else cols[i]
            ch[f'b-{i}'] = {'o': 1, 'y': base_y - h, 'height': h, 'fill': c}
            ch[f'v-{i}'] = {'o': 1, 'y': base_y - h - 8, 'text': f'{val:.2f}',
                            'fill': c if c == YELLOW else WHITE}
        return ch

    # Step 1: 1 episode
    s1 = {'base': {'o': 1}, 'ref2': {'o': 1}, 'ref2-t': {'o': 1}, 'sub': {'o': 1},
          'l-0': {'o': 1}, 'l-1': {'o': 1}, 'l-2': {'o': 1}}
    s1.update(frame(0))
    sc.change(bi(f'Made-up arcade game, three fixed ways to play. After one try each they score {hist[0]["means"][0]:.1f}, {hist[0]["means"][1]:.1f} and {hist[0]["means"][2]:.2f}.',
                 f'虚构街机游戏，三种固定玩法。各试一次，得分为 {hist[0]["means"][0]:.1f}、{hist[0]["means"][1]:.1f} 和 {hist[0]["means"][2]:.2f}。'), s1)

    # Step 2: 5 episodes
    sc.change(bi(f'After 5 tries each, luck on the wheel lifts “go, spin” to {hist[1]["means"][2]:.2f}. The two ways without a wheel do not change.',
                 f'各试 5 次：转盘运气好，“前进+转盘”平均分升到 {hist[1]["means"][2]:.2f}；不转盘的两种不变。'),
              frame(1))

    # Step 3: 20 episodes
    sc.change(bi(f'By 20 tries its average falls to {hist[2]["means"][2]:.2f}, closer to its exact value of {true_v2:.2f}, which the learner never sees.',
                 f'试到 20 次，平均分回落到 {hist[2]["means"][2]:.2f}，更接近学习者看不到的真值 {true_v2:.2f}。'),
              frame(2))

    # Step 4: 50 episodes
    sc.change(bi(f'By 50 tries it drops to {hist[3]["means"][2]:.2f}, below the exact value but still ahead of {hist[3]["means"][1]:.2f}. Averages still wobble.',
                 f'试到 50 次降到 {hist[3]["means"][2]:.2f}，低于真值，但仍领先 {hist[3]["means"][1]:.2f}。平均值还在摆动。'),
              frame(3))

    # Step 5: 200 episodes + Takeaway
    s5 = frame(4, final=True)
    s5.update({'tbar': {'o': 1}, 'ttxt': {'o': 1}})
    sc.change(bi(f'After 200 tries in this run it ends at {hist[4]["means"][2]:.2f} and is chosen. The learner never needed the wheel’s odds.',
                 f'本次试满 200 次后停在 {hist[4]["means"][2]:.2f} 并被选中。学习者始终不需要知道转盘概率。'), s5)

    return sc


dims['sampled-policy-search'] = scene_sampled_policy_search().write(OUT, 'sampled-policy-search')
print(json.dumps(dims))
