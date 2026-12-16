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

    sc.text('ch', 200, 26, bi('pass costs 0 or 9; flag 1 or 0; review 3/10', '放行代价 0 或 9；标记 1 或 0；复核 3/10'), size=13, color=GREY, weight=700, o=0)

    ax = Axes(sc, 'ax', x=44, y=62, w=156, h=118,
              xlim=(0.0, 1.0), ylim=(0.0, 2.0),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1, 1.5, 2],
              xlabel='p', ylabel=bi('expected risk', '期望风险'), shown=False)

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
    sc.text('r1', 301, 80, bi(f'Tie p = 1/10 (risk {d_tie["minimum"]})', f'平局 p = 1/10（风险 {d_tie["minimum"]}）'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 301, 106, bi('Review wins: (1/30, 7/10)', '复核最优: (1/30, 7/10)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 301, 132, bi(f'p = 1/5 → review ({d_mid["minimum"]})', f'p = 1/5 → 选复核 ({d_mid["minimum"]})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 301, 158, bi(f'p = 1/50 → pass ({d_low["minimum"]})', f'p = 1/50 → 选放行 ({d_low["minimum"]})'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 301, 184, bi(f'p = 4/5 → flag ({d_hi["minimum"]})', f'p = 4/5 → 选标记 ({d_hi["minimum"]})'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 246, 372, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Threshold follows cost ratio; review opens a middle band',
               '决策阈值由代价比例决定；复核选项开辟中间最优区间'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Binary threshold p = 1/10 (tie 9/10); at p = 1/5, flag (4/5) beats pass (9/5)
    s1 = ax.show(1)
    s1.update({
        'l-pass': {'o': 1, 'stroke': YELLOW}, 'l-flag': {'o': 1, 'stroke': YELLOW},
        'pt-tie': {'o': 1, 'fill': YELLOW},
        'pt-p5': {'o': 1, 'fill': YELLOW}, 'pt-f5': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In a toy inspection, a missed defect costs nine, a false alarm one: pass and flag tie at p = 1/10; at p = 1/5, flag ({d_mid_bin["risks"][1]}) beats pass ({d_mid_bin["risks"][0]}).',
                 f'在这个示意性质检里，漏检罚九分、误报罚一分：放行与标记在 p = 1/10 平局；在 p = 1/5 时标记（{d_mid_bin["risks"][1]}）优于放行（{d_mid_bin["risks"][0]}）。'), s1)

    # Step 2: Review row (3/10) wins strictly on (1/30, 7/10); p = 1/5 chooses action 2
    sc.change(bi('Adding a human review option with flat cost 3/10 opens middle band (1/30, 7/10) where review beats both—including at p = 1/5.',
                 '再加入固定代价为 3/10 的人工复核选项后，在中间区间 (1/30, 7/10) 内复核严格最优（含 p = 1/5 处）。'), {
        'l-pass': {'stroke': RED}, 'l-flag': {'stroke': BLUE},
        'pt-tie': {'fill': PURPLE}, 'pt-p5': {'fill': RED}, 'pt-f5': {'fill': BLUE},
        'r1': {'fill': PURPLE},
        'l-rev': {'o': 1}, 'rev-seg': {'o': 1, 'stroke': YELLOW},
        'pt-mid': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Endpoints outside review band: p = 1/50 -> pass (9/50), p = 4/5 -> flag (1/5)
    sc.change(bi(f'Outside that middle band, tiny risk p = 1/50 chooses pass (expected cost {d_low["minimum"]}), while high risk p = 4/5 chooses flag (cost {d_hi["minimum"]}).',
                 f'落在该区间之外时，极低概率 p = 1/50 应选放行（期望代价 {d_low["minimum"]}），高概率 p = 4/5 应选标记（代价 {d_hi["minimum"]}）。'), {
        'rev-seg': {'o': 0}, 'pt-mid': {'fill': TEAL}, 'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'pt-low': {'o': 1, 'fill': YELLOW}, 'pt-hi': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The best action is the one with the lowest expected cost at p; a new option changes the choice, not the probability.',
                 '最优行动是在 p 下期望代价最低的那个；多一个选项会改变选择，不改变概率本身。'), {
        'pt-low': {'fill': RED}, 'pt-hi': {'fill': BLUE},
        'r4': {'fill': RED}, 'r5': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_double_counting_class_weights():
    sc = Scene(bi('Weighting trap: p = 1/20 vs q = 9/28',
                  '重复加权：p=1/20 与 q=9/28'), h=308)

    ax = Axes(sc, 'ax', x=44, y=54, w=146, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.55),
              xticks=[], yticks=[0, 0.25, 0.5],
              xlabel='', ylabel=bi('chance / score', '概率 / 分数'), shown=False)

    # Dashed 1/10 binary cost threshold line; legend sits cleanly in top-right open area above bar 2
    sc.line('th10', ax.X(-0.5), ax.Y(0.1), ax.X(2.5), ax.Y(0.1), color=GREY, sw=1.3, dash='4 3', o=0)
    sc.line('th10-sw', 96, 62, 110, 62, color=GREY, sw=1.4, dash='4 3', o=0)
    sc.text('th10-l', 114, 66, bi('cutoff 1/10', '阈值 1/10'), size=13, color=GREY, weight=700, anchor='start', o=0)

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
    sc.text('ch', 295, 68, bi('class weights 9 : 1', '类别权重 9 : 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 295, 94, bi(f'p = {p_ex} → pass wins', f'p = {p_ex} → 应选放行'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 295, 118, bi(f'pass {dec_p["risks"][0]} vs flag {dec_p["risks"][1]}', f'放行 {dec_p["risks"][0]} 对 标记 {dec_p["risks"][1]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 295, 144, bi(f'q* = {q_ex} → flips to flag!', f'q* = {q_ex} → 错翻为标记!'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 295, 168, bi(f'Inverse restores {rest_ex}', f'逆变换恢复 {rest_ex}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 295, 188, bi('Ideal only; check calibration', '仅理想情况；须核查校准'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi("Don't apply 9:1 weights and a 9:1 cutoff twice",
               '不要把 9:1 训练类别权重与 9:1 代价阈值叠加两遍'),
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
    sc.change(bi(f'At true defect chance p = {p_ex} (below the 1/10 cutoff), expected costs are {dec_p["risks"][0]} for pass vs {dec_p["risks"][1]} for flag, so passing wins.',
                 f'当真实不合格率 p = {p_ex}（低于 1/10 阈值）时，放行期望代价 {dec_p["risks"][0]} 低于标记的 {dec_p["risks"][1]}，应当放行。'), s1)

    # Step 2: Ideal 9:1 weighted log-loss shifts p = 1/20 to q* = 9/28 -> wrongly flips to flag
    sc.change(bi(f'Training with nine-to-one class weights pushes ideal score q* from {p_ex} to {q_ex} (above 1/10); applying the cost cutoff again wrongly flags.',
                 f'按九比一做类别加权训练会把理想分数从 {p_ex} 推高到 q* = {q_ex}（高于 1/10）；再套代价阈值会重复加权并错选标记。'), {
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL}, 'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Inverse ideal transform restores 1/20 (caveat: real fitted scores need calibration checks)
    sc.change(bi(f'Inverting that ideal formula restores {rest_ex}, though real finite or regularized models still need calibration checks before use.',
                 f'用理想逆公式虽能恢复 {rest_ex}，但有限样本或带正则化的实际模型未必达到理想解，仍须单独检查概率校准。'), {
        'b-1': {'stroke': RED}, 'l-1': {'fill': RED}, 'r3': {'fill': RED},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (exact batch-48 condition restored)
    sc.change(bi('Keep probability estimation separate from action costs: tune empirical cutoffs on validation data, and never apply class weights twice.',
                 '把概率估计与代价决策分开：经验阈值应在验证集上调节，切勿把九比一的类别权重与代价阈值叠加两遍。'), {
        'b-2': {'stroke': BLUE}, 'l-2': {'fill': BLUE}, 'r4': {'fill': BLUE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('action-risks-and-review-interval', scene_action_risks_and_review_interval),
                 ('double-counting-class-weights', scene_double_counting_class_weights)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
