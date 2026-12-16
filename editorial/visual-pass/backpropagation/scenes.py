import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('backpropagation')
loss_fn = ns['loss']
w0 = ns['w']                  # 0.5
x0 = ns['x']                  # 2.0
t0 = ns['target']             # 1.0
z0 = w0 * x0                  # 1.0
pred0 = ns['prediction']      # tanh(1.0)
anal = ns['analytical']       # -0.200248...
eps = ns['epsilon']           # 1e-5
num = ns['numerical']         # -0.200248...
diff_an = abs(anal - num)
loss0 = loss_fn(w0, x0, t0)

OUT = R / 'public' / 'anim' / 'backpropagation'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def scene_chain_rule_and_branch_sum():
    sc = Scene(bi('Add every path when working backward',
                  '反向推算时，共享节点的每条路都要加'), h=318)

    # Legend at top
    sc.rect('leg-f', 26, 12, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ft', 40, 21, bi('forward', '正向计算'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-r', 132, 12, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-rt', 146, 21, bi('backward pull', '反向影响'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-m', 268, 12, 10, 10, fill=RED, rx=2, o=0)
    sc.text('leg-mt', 282, 21, bi('missed path', '漏算支路'), size=13, color=RED, weight=700, anchor='start', o=0)

    # Nodes: w (x=36, y=118), u=wx (x=122, y=118), u^2 (x=226, y=72), 3u (x=226, y=164), L (x=338, y=118)
    nodes = [
        ('nw', 14, 100, 48, 36, BLUE, 'w'),
        ('nu', 94, 100, 62, 36, BLUE, 'u = wx'),
        ('na', 194, 54, 62, 36, BLUE, 'a = u²'),
        ('nb', 194, 146, 62, 36, BLUE, 'b = 3u'),
        ('nL', 300, 100, 84, 36, BLUE, 'L = a + b'),
    ]
    for nid, x, y, w, h, col, lbl in nodes:
        sc.rect(nid, x, y, w, h, fill='#172136', stroke=col, sw=1.5, rx=6, o=0)
        sc.text(f'{nid}-t', x + w / 2, y + h / 2 + 5, lbl, size=13, color=WHITE, weight=700, o=0)

    # Forward arrows
    sc.arrow('f-wu', 64, 118, 92, 118, stroke=BLUE, width=1.8, o=0)
    sc.arrow('f-ua', 158, 108, 192, 78, stroke=BLUE, width=1.8, o=0)
    sc.arrow('f-ub', 158, 128, 192, 158, stroke=BLUE, width=1.8, o=0)
    sc.arrow('f-aL', 258, 78, 298, 108, stroke=BLUE, width=1.8, o=0)
    sc.arrow('f-bL', 258, 158, 298, 128, stroke=BLUE, width=1.8, o=0)

    # Reverse sensitivity labels (placed well clear of arrows)
    sc.text('g-L', 342, 90, '∂L/∂L = 1', size=13, color=TEAL, weight=700, o=0)
    sc.text('g-a', 225, 47, '∂L/∂a = 1 → 2u', size=13, color=TEAL, weight=700, o=0)
    sc.text('g-b', 225, 198, '∂L/∂b = 1 → 3', size=13, color=TEAL, weight=700, o=0)
    sc.text('g-u', 125, 154, '2u + 3', size=13, color=TEAL, weight=700, o=0)
    sc.text('g-w', 52, 154, '(2u+3)x', size=13, color=TEAL, weight=700, o=0)

    # Info card for branch sum: (2u+3)x in TEAL, omitted 3x in RED
    sc.rect('card', 16, 210, 368, 36, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('ct1', 112, 210 + 18 + 5,
            bi('Both paths: (2u+3)x', '两路相加：(2u+3)x'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('ct2', 292, 210 + 18 + 5,
            bi('Top alone misses 3x', '只算上路会漏掉 3x'),
            size=13, color=RED, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 10, 256, 380, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('When a value feeds two paths, add both pulls backward',
               '一个中间值分出多条支路时，反向要把各路影响相加'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Forward graph
    s1 = {
        'leg-f': {'o': 1}, 'leg-ft': {'o': 1},
        'nw': {'o': 1, 'stroke': YELLOW}, 'nw-t': {'o': 1},
        'nu': {'o': 1, 'stroke': YELLOW}, 'nu-t': {'o': 1},
        'na': {'o': 1, 'stroke': YELLOW}, 'na-t': {'o': 1},
        'nb': {'o': 1, 'stroke': YELLOW}, 'nb-t': {'o': 1},
        'nL': {'o': 1, 'stroke': YELLOW}, 'nL-t': {'o': 1},
        'f-wu': {'o': 1}, 'f-ua': {'o': 1}, 'f-ub': {'o': 1}, 'f-aL': {'o': 1}, 'f-bL': {'o': 1},
    }
    sc.change(bi('Going forward, the shared value u = wx is computed once, then splits into two branches—a = u² and b = 3u—that add up to L.',
                 '正向计算时，共享中间值 u = wx 只算一次，随后分出 a = u² 和 b = 3u 两条支路，相加得到 L。'), s1)

    # Step 2: Upper branch sends 2u back from ∂L/∂L = 1
    sc.change(bi('Going backward starts with a pull of 1 at L. Following only the top square branch sends a pull of 2u back toward u.',
                 '反向推算从终点 L 处大小为 1 的影响出发。若只走上方平方支路，传回给 u 的影响是 2u。'), {
        'leg-r': {'o': 1}, 'leg-rt': {'o': 1},
        'nw': {'stroke': BLUE}, 'nu': {'stroke': BLUE}, 'na': {'stroke': YELLOW},
        'nb': {'stroke': BLUE}, 'nL': {'stroke': TEAL},
        'g-L': {'o': 1, 'fill': YELLOW}, 'g-a': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Lower branch adds 3 -> ∂L/∂u = 2u + 3 -> ∂L/∂w = (2u+3)x
    sc.change(bi('The bottom branch also pulls on u by 3. Adding both paths gives (2u + 3)x at weight w, whereas using the top alone misses 3x.',
                 '下方支路也对 u 贡献了 3。把两条支路相加才得到 w 处的 (2u + 3)x；只算上路就会漏掉 3x。'), {
        'leg-m': {'o': 1}, 'leg-mt': {'o': 1},
        'na': {'stroke': TEAL}, 'g-L': {'fill': TEAL}, 'g-a': {'fill': TEAL},
        'nb': {'stroke': YELLOW}, 'nu': {'stroke': YELLOW}, 'nw': {'stroke': YELLOW},
        'g-b': {'o': 1, 'fill': YELLOW}, 'g-u': {'o': 1, 'fill': YELLOW}, 'g-w': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ct1': {'o': 1, 'fill': YELLOW}, 'ct2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Backpropagation walks the graph in reverse order and adds every outgoing path whenever an intermediate value is reused.',
                 '反向传播按计算的反方向回退，凡是被多处共用的中间值，都要把各条支路传回的影响加在一起。'), {
        'nb': {'stroke': TEAL}, 'nu': {'stroke': TEAL}, 'nw': {'stroke': TEAL},
        'g-b': {'fill': TEAL}, 'g-u': {'fill': TEAL}, 'g-w': {'fill': TEAL},
        'ct1': {'fill': TEAL}, 'ct2': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_analytical_vs_central_diff():
    sc = Scene(bi('Checking a backward slope with a tiny nudge',
                  '用微小扰动检验反向算出的斜率'), h=318)

    # Legend at top
    sc.rect('leg-c', 22, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ct', 36, 29, bi('loss L(w)', '损失曲线'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-t', 124, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-tt', 138, 29, bi('formula slope', '公式切线'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-s', 252, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-st', 266, 29, bi('nudge w ± ε', '两侧微调点'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=54, w=170, h=124,
              xlim=(0.0, 1.0), ylim=(0.0, 0.55),
              xticks=[0, 0.5, 1], yticks=[0, 0.25, 0.5],
              xlabel='w', ylabel='L(w)', shown=False)

    ws = [k / 60.0 for k in range(61)]
    ls = [loss_fn(w, x0, t0) for w in ws]
    sc.polyline('curve', ax.pts(ws, ls), color=BLUE, sw=2.3, o=0)

    # Tangent segment at w0 = 0.5, clipped cleanly at the x-axis (y = 0)
    w_zero = w0 - loss0 / anal
    tws = [0.22, w_zero]
    tls = [loss0 + anal * (tws[0] - w0), 0.0]
    sc.line('tang', ax.X(tws[0]), ax.Y(tls[0]), ax.X(tws[1]), ax.Y(tls[1]),
            color=TEAL, sw=2.0, dash='4 3', o=0)

    # Point at w0 = 0.5 and schematic w +/- eps dots with explicit enlarged-for-visibility label
    sc.circle('p0', ax.X(w0), ax.Y(loss0), 4.6, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.circle('pm', ax.X(w0 - 0.14), ax.Y(loss_fn(w0 - 0.14, x0, t0)), 3.6, fill=PURPLE, stroke=WHITE, sw=0.9, o=0)
    sc.circle('pp', ax.X(w0 + 0.14), ax.Y(loss_fn(w0 + 0.14, x0, t0)), 3.6, fill=PURPLE, stroke=WHITE, sw=0.9, o=0)
    sc.text('p0-l', ax.X(w0) + 10, ax.Y(loss0) - 10, 'w=0.5', size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('eps-l', ax.X(0.98), ax.Y(0.47), bi('nudge ε drawn wider', '图中 ε 已放大示意'), size=13, color=PURPLE, weight=700, anchor='end', o=0)

    # Right summary card
    sc.rect('card', 224, 48, 168, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 68, bi('w=0.5, x=2, goal 1', 'w=0.5, x=2, 目标 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 94, bi(f'Output ≈ {pred0:.4f}', f'预测输出 ≈ {pred0:.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 308, 118, bi(f'Formula ≈ {sminus(f"{anal:.6f}")}', f'公式斜率 ≈ {sminus(f"{anal:.6f}")}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 308, 142, bi(f'Nudge ≈ {sminus(f"{num:.6f}")}', f'微调斜率 ≈ {sminus(f"{num:.6f}")}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 308, 166, bi('Gap < 1e−8', '差值 < 1e−8'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 308, 190, bi('Test away from corners', '检验时避开尖角拐点'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Check backward slopes with a small two-sided nudge',
               '在平滑点用左右微小扰动核对反向传播斜率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Forward evaluation at w=0.5
    s1 = ax.show(1)
    s1.update({
        'leg-c': {'o': 1}, 'leg-ct': {'o': 1},
        'curve': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'p0': {'o': 1, 'fill': YELLOW}, 'p0-l': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this worked example at weight w = 0.5, the model outputs about {pred0:.4f}, giving a loss of about {loss0:.4f} on the curve.',
                 f'在这个算例中，权重 w = 0.5 时模型输出约为 {pred0:.4f}，对应曲线上的损失约为 {loss0:.4f}。'), s1)

    # Step 2: Analytical chain-rule gradient
    sc.change(bi(f'Multiplying local slopes backward gives a tangent slope of about {sminus(f"{anal:.6f}")} at w = 0.5—tilting down, so a small raise in w lowers loss.',
                 f'把各步局部斜率反向相乘，得到 w = 0.5 处的切线斜率约为 {sminus(f"{anal:.6f}")}，说明把 w 稍微增大会降低损失。'), {
        'leg-t': {'o': 1}, 'leg-tt': {'o': 1},
        'p0': {'fill': TEAL}, 'p0-l': {'fill': TEAL}, 'r1': {'fill': BLUE},
        'tang': {'o': 1, 'stroke': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Central difference at eps = 1e-5 agrees within 1e-8
    sc.change(bi(f'Nudging w up and down by {eps:.5f} estimates a slope of about {sminus(f"{num:.6f}")}, matching the backward formula within 1e−8.',
                 f'把 w 左右微调 {eps:.5f} 测出的斜率约为 {sminus(f"{num:.6f}")}，与反向公式的差距小于 1e−8。'), {
        'leg-s': {'o': 1}, 'leg-st': {'o': 1},
        'tang': {'stroke': TEAL}, 'r2': {'fill': TEAL},
        'pm': {'o': 1, 'fill': YELLOW}, 'pp': {'o': 1, 'fill': YELLOW}, 'eps-l': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Nondifferentiable kink caveat + takeaway
    sc.change(bi('Tiny nudges lose accuracy if made too small, and sharp corners like ReLU at zero have no single slope—so run checks on smooth inputs.',
                 '扰动太小反而受舍入误差影响，且 ReLU 零点等尖角处没有唯一斜率，因此应在平滑输入点做核对。'), {
        'pm': {'fill': PURPLE}, 'pp': {'fill': PURPLE}, 'eps-l': {'fill': PURPLE},
        'r3': {'fill': PURPLE}, 'r4': {'fill': TEAL},
        'r5': {'o': 1, 'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('chain-rule-and-branch-sum', scene_chain_rule_and_branch_sum),
                 ('analytical-vs-central-diff', scene_analytical_vs_central_diff)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
