import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('cost-sensitive-learning')
decide = ns['decide']
weighted_probability = ns['weighted_probability']

binary = ((0, 9), (1, 0))
with_review = binary + ((F(3, 10), F(3, 10)),)

d_low = decide((F(49, 50), F(1, 50)), with_review)   # action 0, risk 9/50
d_tie = decide((F(9, 10), F(1, 10)), binary)         # minimizers (0, 1), risk 9/10
d_mid = decide((F(4, 5), F(1, 5)), with_review)      # action 2, risk 3/10
d_mid_bin = decide((F(4, 5), F(1, 5)), binary)       # action 1, risks (9/5, 4/5)
d_hi = decide((F(1, 5), F(4, 5)), with_review)       # action 1, risk 1/5

p_ex = F(1, 20)
q_ex = weighted_probability(p_ex, 1, 9)              # 9/28
rest_ex = weighted_probability(q_ex, 1, 9, inverse=True)  # 1/20
dec_p = decide((1 - p_ex, p_ex), binary)             # action 0, risks (9/20, 19/20)
dec_q = decide((1 - q_ex, q_ex), binary)             # action 1

OUT = R / 'public' / 'anim' / 'cost-sensitive-learning'
dims = {}


def scene_action_risks_and_review_interval():
    sc = Scene(bi('Expected risk vs defect probability p',
                  '各行动期望风险随不合格概率 p 的变化'), h=308)

    sc.text('ch', 200, 26, bi('pass 0,9 · flag 1,0 · review 3/10', '放行 0,9 · 标记 1,0 · 复核 3/10'), size=13, color=GREY, weight=700, o=0)

    ax = Axes(sc, 'ax', x=44, y=62, w=156, h=118,
              xlim=(0.0, 1.0), ylim=(0.0, 2.0),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1, 1.5, 2],
              xlabel='p', ylabel=bi('risk r(a|p)', '期望风险'), shown=False)

    # Risk lines clipped to ylim <= 2.0: r(0) = 9p hits 2.0 at p = 2/9
    sc.line('l-pass', ax.X(0.0), ax.Y(0.0), ax.X(2 / 9), ax.Y(2.0), color=RED, sw=2.3, o=0)
    sc.line('l-flag', ax.X(0.0), ax.Y(1.0), ax.X(1.0), ax.Y(0.0), color=BLUE, sw=2.3, o=0)
    sc.line('l-rev', ax.X(0.0), ax.Y(0.3), ax.X(1.0), ax.Y(0.3), color=TEAL, sw=2.3, o=0)

    # Highlighted review interval (1/30, 7/10) along r = 3/10
    sc.line('rev-seg', ax.X(1 / 30), ax.Y(0.3), ax.X(0.7), ax.Y(0.3), color=YELLOW, sw=3.5, o=0)

    # Key points: tie at (1/10, 9/10), binary p=1/5 points (1/5, 9/5) & (1/5, 4/5), review (1/5, 3/10), low, hi
    sc.circle('pt-tie', ax.X(0.1), ax.Y(float(d_tie['minimum'])), 4.2, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('pt-p5', ax.X(0.2), ax.Y(float(d_mid_bin['risks'][0])), 4.4, fill=RED, stroke=WHITE, sw=1.0, o=0)
    sc.circle('pt-f5', ax.X(0.2), ax.Y(float(d_mid_bin['risks'][1])), 4.4, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('pt-mid', ax.X(0.2), ax.Y(float(d_mid['minimum'])), 4.5, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
    sc.circle('pt-low', ax.X(1 / 50), ax.Y(float(d_low['minimum'])), 4.2, fill=RED, stroke=WHITE, sw=1.0, o=0)
    sc.circle('pt-hi', ax.X(0.8), ax.Y(float(d_hi['minimum'])), 4.5, fill=BLUE, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 210, 56, 182, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('r1', 301, 80, bi(f'Tie p=1/10: r={d_tie["minimum"]}', f'平局 p=1/10: {d_tie["minimum"]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 301, 106, bi('Review: (1/30, 7/10)', '复核区间 (1/30,7/10)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 301, 132, bi(f'p=1/5 → act {d_mid["action"]} ({d_mid["minimum"]})', f'p=1/5 选复核 ({d_mid["minimum"]})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 301, 158, bi(f'p=1/50 → pass ({d_low["minimum"]})', f'p=1/50 放行 ({d_low["minimum"]})'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 301, 184, bi(f'p=4/5 → flag ({d_hi["minimum"]})', f'p=4/5 标记 ({d_hi["minimum"]})'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Threshold follows cost ratio; review adds a middle band',
               '阈值由代价决定而非 1/2；复核开辟中间最优区间'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Binary threshold p = 1/10 (tie 9/10); at p = 1/5, flag (4/5) beats pass (9/5)
    s1 = ax.show(1)
    s1.update({
        'l-pass': {'o': 1, 'stroke': YELLOW}, 'l-flag': {'o': 1, 'stroke': YELLOW},
        'pt-tie': {'o': 1, 'fill': YELLOW},
        'pt-p5': {'o': 1, 'fill': YELLOW}, 'pt-f5': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Without review, pass (9p) and flag (1−p) tie at p = 1/10 (risk {d_tie["minimum"]}); at p = 1/5, flagging ({d_mid_bin["risks"][1]}) beats passing ({d_mid_bin["risks"][0]}).',
                 f'无复核时，放行（9p）与标记（1−p）在 p = 1/10 处平局（风险 {d_tie["minimum"]}）；p = 1/5 时标记（{d_mid_bin["risks"][1]}）优于放行（{d_mid_bin["risks"][0]}）。'), s1)

    # Step 2: Review row (3/10) wins strictly on (1/30, 7/10); p = 1/5 chooses action 2
    sc.change(bi(f'Adding a constant review cost 3/10 opens (1/30, 7/10) where review strictly wins: at p = 1/5 it picks action {d_mid["action"]} with risk {d_mid["minimum"]}.',
                 f'加入恒定代价 3/10 的复核后，在 (1/30, 7/10) 内复核严格最优：p = 1/5 时选行动 {d_mid["action"]}，风险 {d_mid["minimum"]}。'), {
        'l-pass': {'stroke': RED}, 'l-flag': {'stroke': BLUE},
        'pt-tie': {'fill': PURPLE}, 'pt-p5': {'fill': RED}, 'pt-f5': {'fill': BLUE},
        'r1': {'fill': PURPLE},
        'l-rev': {'o': 1}, 'rev-seg': {'o': 1},
        'pt-mid': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Endpoints outside review band: p = 1/50 -> pass (9/50), p = 4/5 -> flag (1/5)
    sc.change(bi(f'Outside (1/30, 7/10), p = 1/50 picks pass ({d_low["minimum"]} < 3/10) and p = 4/5 picks flag ({d_hi["minimum"]} < 3/10).',
                 f'在区间外，p = 1/50 选放行（{d_low["minimum"]} < 3/10），p = 4/5 选标记（{d_hi["minimum"]} < 3/10）。'), {
        'rev-seg': {'o': 0}, 'pt-mid': {'fill': TEAL}, 'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'pt-low': {'o': 1, 'fill': YELLOW}, 'pt-hi': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Minimum expected risk compares every row of the cost matrix at p; adding a review option changes the optimal action set.',
                 '最小期望风险按概率 p 对代价矩阵逐行比较；增加复核行会直接改变最优行动集合。'), {
        'pt-low': {'fill': RED}, 'pt-hi': {'fill': BLUE},
        'r4': {'fill': RED}, 'r5': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_double_counting_class_weights():
    sc = Scene(bi('Weighting trap: p = 1/20 vs q = 9/28',
                  '加权陷阱：真实 p = 1/20 与加权分数 q = 9/28'), h=308)

    ax = Axes(sc, 'ax', x=44, y=54, w=146, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.55),
              xticks=[], yticks=[0, 0.25, 0.5],
              xlabel='', ylabel=bi('score / prob', '概率 / 分数'), shown=False)

    # Dashed 1/10 binary cost threshold line; legend sits cleanly in top-right open area above bar 2
    sc.line('th10', ax.X(-0.5), ax.Y(0.1), ax.X(2.5), ax.Y(0.1), color=GREY, sw=1.3, dash='4 3', o=0)
    sc.line('th10-sw', 114, 62, 130, 62, color=GREY, sw=1.4, dash='4 3', o=0)
    sc.text('th10-l', 134, 66, bi('th 1/10', '阈值 1/10'), size=13, color=GREY, weight=700, anchor='start', o=0)

    bars = [
        (0, bi('true p', '真实 p'), float(p_ex), f'{p_ex}', TEAL),
        (1, bi('weighted q', '加权 q'), float(q_ex), f'{q_ex}', RED),
        (2, bi('restored', '逆变换'), float(rest_ex), f'{rest_ex}', BLUE),
    ]
    for i, lbl, val, txt, col in bars:
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + (16 if i != 1 else 30), lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        sc.rect(f'b-{i}', cx - 14, yv, 28, ax.Y(0) - yv,
                fill=col, fill_opacity=0.80, stroke=col, sw=1.2, rx=2, o=0)
        ly = min(yv - 6, ax.Y(0.1) - 6)
        sc.text(f'l-{i}', cx, ly, txt, size=13, color=col, weight=700, o=0)

    # Right summary card (widened for comfortable margin on "Ideal only; check calibration")
    sc.rect('card', 196, 48, 198, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 295, 68, bi('w₁=9, w₀=1 transform', 'w₁=9, w₀=1 变换'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 295, 94, bi(f'p={p_ex} → act {dec_p["action"]} (pass)', f'p={p_ex} 选 {dec_p["action"]} (放行)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 295, 118, f'r=({dec_p["risks"][0]}, {dec_p["risks"][1]})', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 295, 144, bi(f'q*={q_ex} → act {dec_q["action"]} (flag!)', f'q*={q_ex} 错选 {dec_q["action"]}!'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 295, 168, bi(f'Inverse → {rest_ex}', f'逆变换恢复 {rest_ex}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 295, 188, bi('Ideal only; check calibration', '仅理想情况；需检查校准'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi("Don't apply the 9:1 weights and 9:1 threshold twice",
               '不要同时叠加 9:1 训练权重与 9:1 代价阈值'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: True p = 1/20 < 1/10 -> pass (action 0, risks 9/20 vs 19/20)
    s1 = ax.show(1)
    s1.update({
        'th10': {'o': 1}, 'th10-sw': {'o': 1}, 'th10-l': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At true p = {p_ex} (below the 1/10 binary threshold), risks are {dec_p["risks"][0]} vs {dec_p["risks"][1]}, so passing (action {dec_p["action"]}) wins.',
                 f'真实概率 p = {p_ex} 低于 1/10 阈值，两项风险为 {dec_p["risks"][0]} 对 {dec_p["risks"][1]}，应选放行（行动 {dec_p["action"]}）。'), s1)

    # Step 2: Ideal 9:1 weighted log-loss shifts p = 1/20 to q* = 9/28 -> wrongly flips to flag
    sc.change(bi(f'Under ideal 9:1 class-weighted log loss, p = {p_ex} shifts to q* = {q_ex} (> 1/10); feeding q* into the 9:1 cost matrix double-counts asymmetry and flips to flag ({dec_q["action"]}).',
                 f'理想 9:1 加权对数损失把 p = {p_ex} 推升为 q* = {q_ex}（> 1/10）；再套 9:1 代价矩阵会重复计算不对称性，错翻为标记（{dec_q["action"]}）。'), {
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL}, 'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Inverse ideal transform restores 1/20 (caveat: real fitted scores need calibration checks)
    sc.change(bi(f'Inverting the ideal transform restores {rest_ex}, but real finite or regularized models need calibration checks rather than assuming the ideal formula holds.',
                 f'逆转理想变换可恢复 {rest_ex}，但有限数据或正则化模型未必达到理想最优，实际分数仍需独立检验校准。'), {
        'b-1': {'stroke': RED}, 'l-1': {'fill': RED}, 'r3': {'fill': RED},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (exact batch-48 condition restored)
    sc.change(bi('Keep probability estimation and action selection distinct. If a threshold is selected empirically, tune it on validation data, and never double-count class weights.',
                 '分清概率估计与行动决策两个阶段。若阈值通过经验选定，应在验证数据上调整，避免把类别权重与代价阈值叠加两遍。'), {
        'b-2': {'stroke': BLUE}, 'l-2': {'fill': BLUE}, 'r4': {'fill': BLUE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('action-risks-and-review-interval', scene_action_risks_and_review_interval),
                 ('double-counting-class-weights', scene_double_counting_class_weights)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
