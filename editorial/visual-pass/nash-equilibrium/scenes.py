import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('nash-equilibrium')
chicken_A = ns['chicken_A']
chicken_B = ns['chicken_B']
support_enumeration = ns['support_enumeration']

found, stats = support_enumeration(chicken_A, chicken_B)
n_pairs = stats['support_pairs']     # 5
n_eq = len(found)                    # 3
mix_eq = next(e for e in found if e[0][0] != 0 and e[0][0] != 1)
p_sw = float(mix_eq[0][0])           # 0.5
v_mix = int(mix_eq[2])               # 2

OUT = R / 'public' / 'anim' / 'nash-equilibrium'
dims = {}


def scene_chicken_equilibria():
    sc = Scene(bi('Three self-enforcing outcomes in Chicken',
                  '胆小鬼博弈中的三个纳什均衡'), h=264)

    # Left half: 2x2 Chicken payoff table (Swerve vs Straight)
    cx0, cy0, cw, ch, gap = 66, 54, 62, 64, 6
    cx1, cy1 = cx0 + cw + gap, cy0 + ch + gap

    sc.text('c-sw', cx0 + cw / 2, 42, bi('Swerve', '避让'), size=13, color=GREY, weight=600, o=0)
    sc.text('c-st', cx1 + cw / 2, 42, bi('Straight', '直行'), size=13, color=GREY, weight=600, o=0)
    sc.text('r-sw', cx0 - 6, cy0 + ch / 2 + 5, bi('Swerve', '避让'), size=13, color=GREY, anchor='end', weight=600, o=0)
    sc.text('r-st', cx0 - 6, cy1 + ch / 2 + 5, bi('Straight', '直行'), size=13, color=GREY, anchor='end', weight=600, o=0)

    for r in range(2):
        for c in range(2):
            x = cx0 if c == 0 else cx1
            y = cy0 if r == 0 else cy1
            sc.rect(f'b-{r}{c}', x, y, cw, ch, fill='#172136', stroke=DIM, sw=1.6, rx=5, o=0)
            sc.text(f'v-{r}{c}', x + cw / 2, y + ch / 2 + 5,
                    f'{chicken_A[r][c]}, {chicken_B[r][c]}',
                    size=14, color=WHITE, weight=700, o=0)

    # Right half: Row driver's expected payoff against other driver's Swerve probability q in [0, 1]
    ax = Axes(sc, 'ax', x=242, y=38, w=132, h=148,
              xlim=(0, 1), ylim=(0, 4.2),
              xticks=[0, 0.5, 1], yticks=[0, 2, 4],
              xlabel=bi('Other swerves', '对方避让概率'),
              ylabel=bi('Payoff', '期望收益'),
              shown=False)

    # Swerve pays 1 + 2q (from 1 to 3); Straight pays 4q (from 0 to 4)
    sc.line('ln-sw', ax.X(0), ax.Y(chicken_A[0][1]), ax.X(1), ax.Y(chicken_A[0][0]),
            stroke=BLUE, width=2.3, o=0)
    sc.line('ln-st', ax.X(0), ax.Y(chicken_A[1][1]), ax.X(1), ax.Y(chicken_A[1][0]),
            stroke=PURPLE, width=2.3, o=0)
    sc.line('v-mix', ax.X(p_sw), ax.Y(0), ax.X(p_sw), ax.Y(v_mix),
            stroke=YELLOW, width=1.4, dash='3 3', o=0)
    sc.circle('p-cross', ax.X(p_sw), ax.Y(v_mix), 5.5, fill=YELLOW, o=0)

    # Step 1: Why (3, 3) is NOT an equilibrium — either driver gains alone by switching to Straight (4 > 3)
    sc.change(bi(f'In this made-up game of Chicken, both swerving pays {chicken_A[0][0]} each. But one driver alone can go straight for {chicken_A[1][0]}, so (3, 3) is unstable.',
                 f'这个虚构的胆小鬼博弈里，两车都避让各得 {chicken_A[0][0]}；但任一司机单独改成直行就能得 {chicken_A[1][0]}，所以 (3, 3) 不稳定。'), {
        'c-sw': {'o': 1}, 'c-st': {'o': 1}, 'r-sw': {'o': 1}, 'r-st': {'o': 1},
        'b-00': {'o': 1, 'stroke': YELLOW}, 'v-00': {'o': 1, 'fill': YELLOW},
        'b-01': {'o': 1}, 'v-01': {'o': 0.65},
        'b-10': {'o': 1}, 'v-10': {'o': 0.65},
        'b-11': {'o': 1}, 'v-11': {'o': 0.65},
    })

    # Step 2: Two pure Nash equilibria — (1, 4) and (4, 1)
    sc.change(bi('When one swerves and the other goes straight, neither gains by switching alone—giving 2 pure Nash equilibria.',
                 '当一方避让、另一方直行时，谁单独改主意都会吃亏——形成 2 个纯策略纳什均衡。'), {
        'b-00': {'stroke': DIM}, 'v-00': {'fill': WHITE, 'o': 0.55},
        'b-01': {'stroke': YELLOW}, 'v-01': {'o': 1, 'fill': YELLOW},
        'b-10': {'stroke': YELLOW}, 'v-10': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Mixed equilibrium at crossing q = 0.5, expected payoff = 2
    s3 = ax.show(1)
    s3.update({
        'b-01': {'stroke': TEAL}, 'v-01': {'fill': TEAL},
        'b-10': {'stroke': TEAL}, 'v-10': {'fill': TEAL},
        'ln-sw': {'o': 1}, 'ln-st': {'o': 1},
        'v-mix': {'o': 1, 'stroke': YELLOW},
        'p-cross': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'If the other driver swerves with probability {p_sw}, swerve and straight tie at payoff {v_mix}—a third, mixed equilibrium.',
                 f'当对方以 {p_sw} 的概率避让时，避让与直行的期望收益同为 {v_mix}，构成第 3 个混合均衡。'), s3)

    # Step 4: Takeaway
    sc.change(bi(f'Checking all {n_pairs} ways to pick each driver\'s actions found all {n_eq} equilibria here. In bigger games the ways to pick grow explosively.',
                 f'把双方可能用到的动作组合全部查一遍（共 {n_pairs} 种），这里找齐了 {n_eq} 个均衡；博弈变大后，组合数会爆炸式增长。'), {
        'v-mix': {'stroke': TEAL},
        'p-cross': {'fill': TEAL},
    })

    return sc


dims['chicken-equilibria'] = scene_chicken_equilibria().write(OUT, 'chicken-equilibria')
print(json.dumps(dims))
