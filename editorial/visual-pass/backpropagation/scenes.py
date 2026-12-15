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
    sc = Scene(bi('Reverse accumulation across a shared node',
                  '共享节点上的反向敏感度累加'), h=318)

    # Legend at top
    sc.rect('leg-f', 36, 12, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ft', 50, 21, bi('forward', '前向值'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-r', 148, 12, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-rt', 162, 21, bi('reverse grad', '反向敏感度'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-m', 274, 12, 10, 10, fill=RED, rx=2, o=0)
    sc.text('leg-mt', 288, 21, bi('omitted', '漏算分支'), size=13, color=RED, weight=700, anchor='start', o=0)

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
    sc.text('ct1', 118, 210 + 18 + 5,
            bi('Sum at w: (2u+3)x', '两路相加：(2u+3)x'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('ct2', 294, 210 + 18 + 5,
            bi('square only omits 3x', '仅平方漏 3x'),
            size=13, color=RED, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Reverse pass sums every branch leaving a shared node',
               '反向遍历须累加共享节点流出的每一条分支贡献'),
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
    sc.change(bi('Forward pass computes u = wx once, then feeds u into both branches a = u² and b = 3u to form L = u² + 3u.',
                 '前向传播先算一次 u = wx，再把 u 分别送入 a = u² 与 b = 3u 两条分支，相加得到 L = u² + 3u。'), s1)

    # Step 2: Upper branch sends 2u back from ∂L/∂L = 1
    sc.change(bi('Reverse traversal starts at ∂L/∂L = 1; differentiating only the square branch sends local contribution 2u back to u.',
                 '反向遍历从 ∂L/∂L = 1 出发；仅沿平方分支回传会给 u 送回局部贡献 2u。'), {
        'leg-r': {'o': 1}, 'leg-rt': {'o': 1},
        'nw': {'stroke': BLUE}, 'nu': {'stroke': BLUE}, 'na': {'stroke': YELLOW},
        'nb': {'stroke': BLUE}, 'nL': {'stroke': TEAL},
        'g-L': {'o': 1, 'fill': YELLOW}, 'g-a': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Lower branch adds 3 -> ∂L/∂u = 2u + 3 -> ∂L/∂w = (2u+3)x
    sc.change(bi('Adding the lower branch contribution 3 gives ∂L/∂u = 2u + 3 and ∂L/∂w = (2u + 3)x; omitting it drops 3x.',
                 '再累加下分支的贡献 3，才得到 ∂L/∂u = 2u + 3 与 ∂L/∂w = (2u + 3)x；漏掉它就会少掉 3x。'), {
        'leg-m': {'o': 1}, 'leg-mt': {'o': 1},
        'na': {'stroke': TEAL}, 'g-L': {'fill': TEAL}, 'g-a': {'fill': TEAL},
        'nb': {'stroke': YELLOW}, 'nu': {'stroke': YELLOW}, 'nw': {'stroke': YELLOW},
        'g-b': {'o': 1, 'fill': YELLOW}, 'g-u': {'o': 1, 'fill': YELLOW}, 'g-w': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ct1': {'o': 1, 'fill': YELLOW}, 'ct2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Backpropagation visits operations in reverse topological order and accumulates all incoming sensitivities at shared operands.',
                 '反向传播按逆拓扑顺序访问运算，并在共享操作数处把全部分支敏感度累加起来。'), {
        'nb': {'stroke': TEAL}, 'nu': {'stroke': TEAL}, 'nw': {'stroke': TEAL},
        'g-b': {'fill': TEAL}, 'g-u': {'fill': TEAL}, 'g-w': {'fill': TEAL},
        'ct1': {'fill': TEAL}, 'ct2': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_analytical_vs_central_diff():
    sc = Scene(bi('Chain-rule slope vs central finite difference',
                  '链式法则导数与中心有限差分对照'), h=318)

    # Legend at top
    sc.rect('leg-c', 26, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ct', 40, 29, bi('L(w)', '损失 L(w)'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-t', 132, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-tt', 146, 29, bi('tangent', '切线斜率'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-s', 252, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-st', 266, 29, bi('w ± ε', '中心差分点'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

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
    sc.text('eps-l', ax.X(0.98), ax.Y(0.47), bi('ε enlarged for visibility', 'ε 已放大以便观察'), size=13, color=PURPLE, weight=700, anchor='end', o=0)

    # Right summary card
    sc.rect('card', 224, 48, 168, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 68, bi('w=0.5, x=2, y=1', 'w=0.5, x=2, y=1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 94, bi(f'tanh(1) ≈ {pred0:.4f}', f'预测 ≈ {pred0:.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 308, 118, bi(f'Analytic ≈ {sminus(f"{anal:.6f}")}', f'解析 ≈ {sminus(f"{anal:.6f}")}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 308, 142, bi(f'Central ≈ {sminus(f"{num:.6f}")}', f'差分 ≈ {sminus(f"{num:.6f}")}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 308, 166, bi('|diff| < 1e−8', '|差值| < 1e−8'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 308, 190, bi('Avoid ReLU kinks', '避开 ReLU 拐点'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Check backprop with central diffs on smooth inputs',
               '在光滑输入上用中心差分验证反向传播梯度'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Forward evaluation at w=0.5
    s1 = ax.show(1)
    s1.update({
        'leg-c': {'o': 1}, 'leg-ct': {'o': 1},
        'curve': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'p0': {'o': 1, 'fill': YELLOW}, 'p0-l': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At w = 0.5, x = 2, target = 1: z = 1, prediction = tanh(1) ≈ {pred0:.4f}, and L(0.5) ≈ {loss0:.4f}.',
                 f'在 w = 0.5、x = 2、目标为 1 处：z = 1，预测 tanh(1) ≈ {pred0:.4f}，损失 L(0.5) ≈ {loss0:.4f}。'), s1)

    # Step 2: Analytical chain-rule gradient
    sc.change(bi(f'Chain rule gives ∂L/∂w = (pred − 1)(1 − pred²)·x ≈ {sminus(f"{anal:.6f}")}, setting the tangent slope at w = 0.5.',
                 f'链式法则得 ∂L/∂w = (pred − 1)(1 − pred²)·x ≈ {sminus(f"{anal:.6f}")}，即 w = 0.5 处的切线斜率。'), {
        'leg-t': {'o': 1}, 'leg-tt': {'o': 1},
        'p0': {'fill': TEAL}, 'p0-l': {'fill': TEAL}, 'r1': {'fill': BLUE},
        'tang': {'o': 1, 'stroke': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Central difference at eps = 1e-5 agrees within 1e-8
    sc.change(bi(f'Central difference with ε = 1e−5 gives ≈ {sminus(f"{num:.6f}")}, agreeing with the analytical gradient within 1e−8.',
                 f'步长 ε = 1e−5 的中心差分得 ≈ {sminus(f"{num:.6f}")}，与解析梯度偏差小于 1e−8。'), {
        'leg-s': {'o': 1}, 'leg-st': {'o': 1},
        'tang': {'stroke': TEAL}, 'r2': {'fill': TEAL},
        'pm': {'o': 1, 'fill': YELLOW}, 'pp': {'o': 1, 'fill': YELLOW}, 'eps-l': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Nondifferentiable kink caveat + takeaway
    sc.change(bi('Smaller ε is not always better, and kinks such as ReLU at 0 can disagree with subgradients; test smooth deterministic inputs.',
                 '步长并非越小越好，且 ReLU 零点等不可微处可能与次梯度不同；应在确定光滑点做检查。'), {
        'pm': {'fill': PURPLE}, 'pp': {'fill': PURPLE}, 'eps-l': {'fill': PURPLE},
        'r3': {'fill': PURPLE}, 'r4': {'fill': TEAL},
        'r5': {'o': 1, 'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('chain-rule-and-branch-sum', scene_chain_rule_and_branch_sum),
                 ('analytical-vs-central-diff', scene_analytical_vs_central_diff)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
