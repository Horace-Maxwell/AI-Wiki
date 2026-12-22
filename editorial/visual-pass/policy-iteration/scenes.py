import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('policy-iteration')
P, rewards = ns['model']()
pm = ns['policy_matrix']
ev = ns['exact_value']
av = ns['action_values']
gamma = 0.9

# Three evaluated policies in policy iteration
v0 = ev(P, rewards, pm([0, 0, 0], P), gamma)
q0 = av(P, rewards, v0, gamma)
v1 = ev(P, rewards, pm([1, 0, 0], P), gamma)
q1 = av(P, rewards, v1, gamma)
v2 = ev(P, rewards, pm([1, 1, 0], P), gamma)
q2 = av(P, rewards, v2, gamma)

OUT = R / 'public' / 'anim' / 'policy-iteration'
dims = {}


def scene_chain_improvement():
    sc = Scene(bi('How one improvement unlocks a second one',
                  '一次策略改进如何触发第二次改进'), h=306)

    base_y = 196
    top_y = 54
    max_v = 5.6

    def bar_h(v):
        return max(2, (v / max_v) * (base_y - top_y))

    sc.line('base', 24, base_y, 376, base_y, color=GREY, sw=1.5, o=0)
    sc.text('phase', 200, 22, '', size=14, color=YELLOW, weight=700, o=0)

    # Four action-value bars: Entry (Exit, Advance) and Room (Exit, Spin)
    bw = 58
    xs = {'e0': 38, 'e1': 114, 'r0': 226, 'r1': 302}
    for k in ('e0', 'e1', 'r0', 'r1'):
        sc.rect(f'b-{k}', xs[k], base_y, bw, 0, fill=BLUE, rx=4, o=0)
        sc.text(f'v-{k}', xs[k] + bw / 2, base_y - 8, '', size=13, color=WHITE, weight=700, o=0)

    # Active-choice indicator stars/badges above or under bars
    sc.text('l-e0', xs['e0'] + bw / 2, base_y + 18, bi('Exit', '离开'), size=13, color=GREY, o=0)
    sc.text('l-e1', xs['e1'] + bw / 2, base_y + 18, bi('Advance', '前进'), size=13, color=GREY, o=0)
    sc.text('l-r0', xs['r0'] + bw / 2, base_y + 18, bi('Exit', '离开'), size=13, color=GREY, o=0)
    sc.text('l-r1', xs['r1'] + bw / 2, base_y + 18, bi('Spin', '转盘'), size=13, color=GREY, o=0)

    sc.text('g-e', 105, base_y + 38, bi('Entry actions', '入口动作'), size=13, color=WHITE, weight=700, o=0)
    sc.text('g-r', 293, base_y + 38, bi('Room actions', '房间动作'), size=13, color=WHITE, weight=700, o=0)

    # Moving choice rings under the chosen action label in Entry and Room
    sc.rect('sel-e', xs['e0'] - 2, base_y + 3, bw + 4, 20, fill='none', stroke=TEAL, sw=1.8, rx=4, o=0)
    sc.rect('sel-r', xs['r0'] - 2, base_y + 3, bw + 4, 20, fill='none', stroke=TEAL, sw=1.8, rx=4, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 252, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 252 + 19 + 5,
            bi('Re-evaluating after a switch reveals new better actions',
               '改动作后重新评估，会让原本落后的动作反超'),
            size=13, color=YELLOW, weight=700, o=0)

    def set_bars(qmat, cols):
        ch = {}
        vals = {'e0': float(qmat[0, 0]), 'e1': float(qmat[0, 1]),
                'r0': float(qmat[1, 0]), 'r1': float(qmat[1, 1])}
        for k, v in vals.items():
            h = bar_h(v)
            c = cols[k]
            ch[f'b-{k}'] = {'o': 1, 'y': base_y - h, 'height': h, 'fill': c}
            ch[f'v-{k}'] = {'o': 1, 'y': base_y - h - 8, 'text': f'{v:.2f}', 'fill': c if c == YELLOW else WHITE}
        return ch

    # Step 1: Evaluate (Exit, Exit)
    s1 = {
        'base': {'o': 1}, 'phase': {'o': 1, 'text': bi('Round 1: evaluate (Exit, Exit)', '第 1 轮：评估（离开，离开）'), 'fill': YELLOW},
        'l-e0': {'o': 1}, 'l-e1': {'o': 1}, 'l-r0': {'o': 1}, 'l-r1': {'o': 1},
        'g-e': {'o': 1}, 'g-r': {'o': 1},
        'sel-e': {'o': 1, 'x': xs['e0'] - 2, 'stroke': TEAL},
        'sel-r': {'o': 1, 'x': xs['r0'] - 2, 'stroke': TEAL},
    }
    s1.update(set_bars(q0, {'e0': TEAL, 'e1': YELLOW, 'r0': TEAL, 'r1': BLUE}))
    sc.change(bi(f'Made-up game, first rule: leave at once. Yet advancing is worth {q0[0,1]:.2f}, above {q0[0,0]:.2f}; spinning {q0[1,1]:.2f}, below {q0[1,0]:.2f}.',
                 f'虚构游戏，起初的规则是马上离开。但入口前进值 {q0[0,1]:.2f}，高于 {q0[0,0]:.2f}；房间转盘值 {q0[1,1]:.2f}，低于 {q0[1,0]:.2f}。'), s1)

    # Step 2: Improve Entry -> (Advance, Exit)
    s2 = {
        'phase': {'text': bi('Improve Entry → Advance', '改进入口 → 前进'), 'fill': YELLOW},
        'sel-e': {'x': xs['e1'] - 2, 'stroke': YELLOW},
        'sel-r': {'x': xs['r0'] - 2, 'stroke': TEAL},
    }
    s2.update(set_bars(q0, {'e0': BLUE, 'e1': YELLOW, 'r0': TEAL, 'r1': BLUE}))
    sc.change(bi('Only Entry switches its rule to Advance; Room keeps Exit because Spin still looks worse.',
                 '因此只有入口改选前进；房间仍保留离开，因为转盘此刻看起来还不如离开。'), s2)

    # Step 3: Re-evaluate (Advance, Exit) -> Spin overtakes Exit!
    s3 = {
        'phase': {'text': bi('Round 2: re-evaluate (Advance, Exit)', '第 2 轮：重估（前进，离开）'), 'fill': YELLOW},
        'sel-e': {'stroke': TEAL},
        'sel-r': {'stroke': TEAL},
    }
    s3.update(set_bars(q1, {'e0': BLUE, 'e1': TEAL, 'r0': BLUE, 'r1': YELLOW}))
    sc.change(bi(f'Re-evaluating raises Entry to {v1[0]:.2f}. Because Spin can return there, Spin jumps to {q1[1,1]:.2f} and overtakes Exit ({q1[1,0]:.2f}).',
                 f'重新评估后入口价值升到 {v1[0]:.2f}。转盘可能回到入口，于是转盘跃升到 {q1[1,1]:.2f}，反超离开（{q1[1,0]:.2f}）。'), s3)

    # Step 4: Improve Room -> (Advance, Spin)
    s4 = {
        'phase': {'text': bi('Improve Room → Spin', '改进房间 → 转盘'), 'fill': YELLOW},
        'sel-e': {'x': xs['e1'] - 2, 'stroke': TEAL},
        'sel-r': {'x': xs['r1'] - 2, 'stroke': YELLOW},
    }
    s4.update(set_bars(q1, {'e0': BLUE, 'e1': TEAL, 'r0': BLUE, 'r1': YELLOW}))
    sc.change(bi('Now Room switches to Spin. A second improvement only appeared after re-evaluating the first.',
                 '现在房间改选转盘。第二次改进是在重新评估第一次改进后才出现的。'), s4)

    # Step 5: Re-evaluate (Advance, Spin) -> Stable optimal + Takeaway
    s5 = {
        'phase': {'text': bi('Round 3: stable optimal (Advance, Spin)', '第 3 轮：稳定最优（前进，转盘）'), 'fill': TEAL},
        'sel-e': {'x': xs['e1'] - 2, 'stroke': TEAL},
        'sel-r': {'x': xs['r1'] - 2, 'stroke': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    }
    s5.update(set_bars(q2, {'e0': BLUE, 'e1': TEAL, 'r0': BLUE, 'r1': TEAL}))
    sc.change(bi(f'Re-evaluating lifts values to {v2[0]:.2f} and {v2[1]:.2f}. Both chosen actions win, so this small run stops.',
                 f'再次评估把价值推高到 {v2[0]:.2f} 和 {v2[1]:.2f}，两个已选动作都占优，这个小例子到此稳定停止。'), s5)

    return sc


dims['chain-improvement'] = scene_chain_improvement().write(OUT, 'chain-improvement')
print(json.dumps(dims))
