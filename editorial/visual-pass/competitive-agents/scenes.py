import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('competitive-agents')
expected = ns['expected']
play = ns['play']

target = (0.5, 0.3, 0.2)
unif = (1 / 3, 1 / 3, 1 / 3)
m0 = play(5000, 0)

fp_bias = round(m0['fp_vs_biased'], 2)
un_bias = round(expected(unif, target), 2) + 0.0
fp_cnt = round(m0['fp_vs_counter'], 2)
un_cnt = round(expected(unif, unif), 2) + 0.0
wc_bias = round(min(expected(target, [int(b == j) for j in range(3)]) for b in range(3)), 2)
wc_unif = round(min(expected(unif, [int(b == j) for j in range(3)]) for b in range(3)), 2) + 0.0

OUT = R / 'public' / 'anim' / 'competitive-agents'
dims = {}


def scene_exploit_vs_safe():
    sc = Scene(bi('Exploiting rivals vs staying unexploitable',
                  '利用对手弱点与保持自身安全'), h=256)

    # Horizontal payoff axis from -1.0 to +0.4 (zero line at x0 + 1.0 * scale)
    x_min = 132
    scale = 150.0  # 1.4 units -> 210 px (x from 132 to 342)
    xz = x_min + 1.0 * scale  # x = 282 is payoff 0.0

    def X(v):
        return xz + v * scale

    sc.text('hdr', xz, 20, bi('Payoff per round (0 = break-even)', '每轮平均得分（0 为不输不赢）'),
            size=13, color=GREY, o=0)
    sc.line('z-ln', xz, 30, xz, 224, stroke=GREY, width=1.6, dash='4 3', o=0)

    # Group 1: vs Rock-heavy opponent (50% rock)
    sc.text('g1-l', 122, 54, bi('vs Rock-heavy', '对偏爱石头者'), size=13, color=WHITE, anchor='end', o=0)
    sc.rect('b-fp1', xz, 40, fp_bias * scale, 18, fill=YELLOW, rx=3, o=0)
    sc.text('v-fp1', X(fp_bias) + 6, 54, f'+{fp_bias:.2f}', size=13, color=YELLOW, anchor='start', weight=700, o=0)
    sc.circle('d-un1', xz, 74, 5.0, fill=BLUE, o=0)
    sc.text('v-un1', xz + 10, 79, bi('Random: 0', '随机：0'), size=13, color=BLUE, anchor='start', o=0)

    # Group 2: vs Predictive counter-bot (reads your rule)
    sc.text('g2-l', 122, 122, bi('vs Predictor', '对预判规则者'), size=13, color=WHITE, anchor='end', o=0)
    sc.rect('b-fp2', X(fp_cnt), 108, abs(fp_cnt) * scale, 18, fill=YELLOW, rx=3, o=0)
    sc.text('v-fp2', X(fp_cnt) + 6, 142, f'{fp_cnt:.2f} ✗', size=13, color=YELLOW, anchor='start', weight=700, o=0)
    sc.circle('d-un2', xz, 142, 5.0, fill=TEAL, o=0)
    sc.text('v-un2', xz + 10, 147, bi('Random: 0 ✓', '随机：0 ✓'), size=13, color=TEAL, anchor='start', weight=600, o=0)

    # Group 3: Worst-case payoff against ANY opponent
    sc.text('g3-l', 122, 192, bi('Worst case', '最坏情况保底'), size=13, color=WHITE, anchor='end', o=0)
    sc.rect('b-wc', X(wc_bias), 178, abs(wc_bias) * scale, 18, fill=YELLOW, rx=3, o=0)
    sc.text('v-wc', X(wc_bias) - 6, 192, f'{wc_bias:.2f}', size=13, color=YELLOW, anchor='end', weight=700, o=0)
    sc.circle('d-un3', xz, 210, 5.0, fill=YELLOW, o=0)
    sc.text('v-un3', xz + 10, 215, bi('Equal 1/3: 0 ✓', '均匀1/3：0 ✓'), size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Step 1: Adaptive bot exploits rock-heavy player (+0.29 vs 0 for uniform random)
    sc.change(bi(f'In this scripted game, against a careless rival playing rock 50% of the time, an adaptive counter-bot wins +{fp_bias:.2f} per round.',
                 f'在这个脚本化的小游戏里，面对 50% 出石头的随意对手，统计历史的适应型程序每轮能赢 +{fp_bias:.2f} 分。'), {
        'hdr': {'o': 1}, 'z-ln': {'o': 1},
        'g1-l': {'o': 1, 'fill': YELLOW},
        'b-fp1': {'o': 1, 'fill': YELLOW}, 'v-fp1': {'o': 1, 'fill': YELLOW},
        'd-un1': {'o': 1}, 'v-un1': {'o': 1},
    })

    # Step 2: Against a code-reading predictor, deterministic adaptive bot loses every round (-1.00)
    sc.change(bi(f'Against a rival that knows its counting rule and predicts each move, the same adaptive bot loses every round ({fp_cnt:.2f}).',
                 f'一旦遇到知道其统计规则并提前反制的对手，同一个适应型程序会每轮必输（{fp_cnt:.2f}）。'), {
        'g1-l': {'fill': WHITE}, 'b-fp1': {'fill': TEAL}, 'v-fp1': {'fill': TEAL},
        'g2-l': {'o': 1, 'fill': YELLOW},
        'b-fp2': {'o': 1, 'fill': YELLOW}, 'v-fp2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Uniform random play stays at 0 against the predictor
    sc.change(bi('An agent mixing rock, paper and scissors equally cannot be predicted, holding the rival to 0.',
                 '三招各按三分之一均匀随机出招无法被预判，面对反制对手仍能稳守 0 分。'), {
        'g2-l': {'fill': WHITE}, 'b-fp2': {'fill': RED}, 'v-fp2': {'fill': RED},
        'd-un2': {'o': 1, 'fill': YELLOW}, 'v-un2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Worst-case floor comparison (-0.30 for biased mix vs 0 for equal 1/3 mix)
    sc.change(bi(f'Any uneven habit leaves a weakness (the 50% rock mix can lose {abs(wc_bias):.2f}); only the equal 1/3 mix guarantees 0.',
                 f'任何有偏习惯都会留下破绽（50% 石头混合最坏输 {abs(wc_bias):.2f}），唯有均匀 1/3 混合保底为 0。'), {
        'd-un2': {'fill': TEAL}, 'v-un2': {'fill': TEAL},
        'g3-l': {'o': 1, 'fill': YELLOW},
        'b-wc': {'o': 1, 'fill': YELLOW}, 'v-wc': {'o': 1, 'fill': YELLOW},
        'd-un3': {'o': 1, 'fill': YELLOW}, 'v-un3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Exploiting one opponent and being safe against all opponents pull apart: adapting fast can also make you predictable.',
                 '“赢过眼前对手”与“对所有对手都安全”彼此拉扯：适应越快，越可能暴露可被反制的规律。'), {
        'g3-l': {'fill': WHITE}, 'b-wc': {'fill': PURPLE}, 'v-wc': {'fill': PURPLE},
        'd-un3': {'fill': TEAL}, 'v-un3': {'fill': TEAL},
    })

    return sc


dims['exploit-vs-safe'] = scene_exploit_vs_safe().write(OUT, 'exploit-vs-safe')
print(json.dumps(dims))
