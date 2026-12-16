import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'rosenblatt'
dims = {}


def scene_threshold_and_measurements():
    w_l, w_r = 1, -1
    p_l, p_r, p_tie = (1, 0), (0, 1), (1, 1)
    p_faint, p_noise = (0.2, 0.0), (0.2, 0.4)
    s_l = w_l * p_l[0] + w_r * p_l[1]                       # 1
    s_r = w_l * p_r[0] + w_r * p_r[1]                       # -1
    s_tie = w_l * p_tie[0] + w_r * p_tie[1]                 # 0
    s_faint = round(w_l * p_faint[0] + w_r * p_faint[1], 2) # 0.2
    s_noise = round(w_l * p_noise[0] + w_r * p_noise[1], 2) # -0.2

    sc = Scene(bi('Threshold scoring vs. learning from data',
                  '固定阈值计分与从数据中学习'), h=250)

    ax = Axes(sc, 'ax', x=48, y=22, w=150, h=150,
              xlim=(-0.15, 1.25), ylim=(-0.15, 1.25),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
              xlabel=bi('left mark', '左记号'),
              ylabel=bi('right mark', '右记号'),
              shown=False, equal=True)

    # Diagonal score = 0 boundary (left = right)
    sc.line('diag', ax.X(0), ax.Y(0), ax.X(1.2), ax.Y(1.2),
            color=GREY, sw=1.6, dash='4 3', o=0)

    # Points on the equal-scale feature plane
    sc.circle('d-l', ax.X(p_l[0]), ax.Y(p_l[1]), 4.8, fill=TEAL, o=0)
    sc.circle('d-r', ax.X(p_r[0]), ax.Y(p_r[1]), 4.8, fill=BLUE, o=0)
    sc.circle('d-tie', ax.X(p_tie[0]), ax.Y(p_tie[1]), 5.0, fill=YELLOW, o=0)
    sc.line('tr-n', ax.X(p_faint[0]), ax.Y(p_faint[1]),
            ax.X(p_faint[0]), ax.Y(p_faint[1]), color=YELLOW, sw=1.8, dash='3 2', o=0)
    sc.circle('d-f', ax.X(p_faint[0]), ax.Y(p_faint[1]), 5.5, fill=YELLOW, o=0)

    # Right side: live score meter centered at 0
    xz, ym, mscale = 302, 118, 62
    sc.text('t-head', xz, 46,
            bi('Score = left − right', '分数 = 左 − 右'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('t-card', xz, 76,
            bi(f'{p_l} → +{s_l} (Left)', f'{p_l} → +{s_l}（选左）'),
            size=13, color=YELLOW, weight=700, o=0)

    sc.line('m-base', xz - 68, ym, xz + 68, ym, color=GREY, sw=2.0, o=0)
    sc.line('m-zero', xz, ym - 11, xz, ym + 11, color=WHITE, sw=2.0, o=0)
    sc.rect('m-bar', xz, ym - 7, 0, 14, fill=YELLOW, rx=3, o=0)

    sc.text('t-zr', 260, 148, bi('≤ 0: Right', '≤ 0：选右'), size=13, color=BLUE, o=0)
    sc.text('t-zl', 344, 148, bi('> 0: Left', '> 0：选左'), size=13, color=TEAL, o=0)
    sc.text('t-note', xz, 182,
            bi('Fixed weights, not trained', '权重预先给定，并非训练所得'),
            size=13, color=YELLOW, weight=600, o=0)

    # Takeaway
    sc.text('t-end', 200, 236,
            bi('Hand-set weights: no learning here',
               '区分固定计分、权重学习更新与真实实验装置'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Clean cards (1, 0) -> +1 Left, (0, 1) -> -1 Right
    s1 = ax.show(1)
    s1.update({
        'diag': {'o': 1},
        'd-l': {'o': 1, 'fill': YELLOW}, 'd-r': {'o': 1, 'fill': BLUE},
        't-head': {'o': 1}, 't-card': {'o': 1, 'fill': YELLOW},
        'm-base': {'o': 1}, 'm-zero': {'o': 1},
        'm-bar': {'o': 1, 'x': xz, 'width': s_l * mscale, 'fill': YELLOW},
        't-zr': {'o': 1}, 't-zl': {'o': 1},
    })
    sc.change(bi(f'A simplified example: score = left mark minus right mark. Card {p_l} scores +{s_l}, so the answer is “left”.',
                 f'一个简化的例子：分数 = 左记号减右记号。卡片 {p_l} 得 +{s_l} 分，所以答案是“左”。'), s1)

    # Step 2: Tie card (1, 1) sits directly on score = 0 line
    sc.step(bi(f'Card {p_tie} scores exactly {s_tie}. The answer “right” comes from a rule we chose for ties, not from the scoring.',
               f'卡片 {p_tie} 正好得 {s_tie} 分。答案“右”来自我们为平分定的规矩，而不是来自计分本身。'),
            d__l={'fill': TEAL},
            d__tie={'o': 1, 'fill': YELLOW},
            m__bar={'x': xz - 2, 'width': 4, 'fill': YELLOW},
            t__card={'fill': YELLOW, 'text': bi(f'{p_tie} → {s_tie} (Tie → Right)', f'{p_tie} → {s_tie}（平分选右）')})

    # Step 3: Faint left mark (0.2, 0) -> +0.2 still positive
    sc.step(bi(f'A faint left mark, card (0.2, 0), scores +{s_faint}. It is still on the “left” side of the line.',
               f'一个很淡的左记号，卡片 (0.2, 0)，得 +{s_faint} 分，仍在分界线的“左”一侧。'),
            d__tie={'fill': PURPLE},
            d__f={'o': 1, 'fill': YELLOW},
            m__bar={'x': xz, 'width': s_faint * mscale, 'fill': YELLOW},
            t__card={'fill': YELLOW, 'text': bi(f'(0.2, 0) → +{s_faint} (Left)', f'(0.2, 0) → +{s_faint}（选左）')})

    # Step 4: Spurious right noise shifts it to (0.2, 0.4) -> -0.2 flips to Right; note weights were fixed
    w_neg = abs(s_noise) * mscale
    sc.step(bi(f'A stray right mark makes it {p_noise}. The score becomes {s_noise}, so the answer flips to “right”.',
               f'多出一个多余的右记号，变成 {p_noise}。分数变成 {s_noise}，答案翻成了“右”。'),
            tr__n={'o': 1, 'y2': ax.Y(p_noise[1]), 'stroke': YELLOW},
            d__f={'cy': ax.Y(p_noise[1]), 'fill': YELLOW},
            m__bar={'x': xz - w_neg, 'width': w_neg, 'fill': YELLOW},
            t__card={'fill': YELLOW, 'text': bi(f'{p_noise} → {s_noise} (Flips)', f'{p_noise} → {s_noise}（反转选右）')},
            t__note={'o': 1, 'fill': YELLOW})

    # Step 5: Takeaway
    sc.step(bi('Nothing here was learned: the scoring was set by hand. In this example, a tie rule or a stray mark can change the answer.',
               '这里没有学到任何东西，计分是人手工定的。在这个例子里，平分规矩或一个多余的记号就能改变答案。'),
            tr__n={'stroke': RED}, d__f={'fill': RED},
            m__bar={'fill': RED}, t__card={'fill': RED},
            t__note={'fill': GREY},
            t__end={'o': 1})

    return sc


dims['threshold-and-measurements'] = scene_threshold_and_measurements().write(OUT, 'threshold-and-measurements')
print(json.dumps(dims))
