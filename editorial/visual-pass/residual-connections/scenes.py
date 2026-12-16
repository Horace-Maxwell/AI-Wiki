import ast, json, re, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('residual-connections')
merge = ns['merge']
fit = ns['fit']
loss_grad = ns['loss_grad']

tr_fixed = fit()
tr_match = ns['matched']
tr_zero = ns['zero']
lr = (tr_fixed[1][1] - tr_fixed[0][1]) / (-loss_grad(F(0), F(1))[1])

# Extract the projection example arguments directly from the article's Python block
_mdx = (R / 'src' / 'content' / 'articles' / 'en' / 'residual-connections.mdx').read_text()
_code = re.search(r'```python\n(.*?)```', _mdx, re.S).group(1)
_mcall = next(
    n for n in ast.walk(ast.parse(_code))
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'merge' and len(n.args) == 3
)
x_in, branch, proj = [eval(compile(ast.Expression(a), '<article>', 'eval'), ns) for a in _mcall.args]
sx = merge(x_in, tuple(F(0) for _ in branch), proj)
merged = merge(x_in, branch, proj)


def fmt_frac(v):
    return str(v).replace('-', '−')


def fmt_vec(vec):
    return '(' + ', '.join(fmt_frac(v) for v in vec) + ')'


def fmt_f(v, n=3):
    return f'{float(v):.{n}f}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'residual-connections'
dims = {}


def scene_projection_merge_shapes():
    xv = fmt_vec(x_in)
    sxv = fmt_vec(sx)
    bv = fmt_vec(branch)
    mv = fmt_vec(merged)

    sc = Scene(bi('Mapping a 2-slot shortcut to a 3-slot branch',
                  '把两维捷径映成三维，才能与分支逐项相加'), h=320)

    # Legend
    sc.rect('lg1-b', 16, 30, 11, 11, fill=TEAL, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 32, 40, bi('mapped shortcut Sx', '映射捷径 Sx'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 182, 30, 11, 11, fill=WHITE, stroke=GREY, sw=0.7, rx=2, o=0)
    sc.text('lg2-t', 198, 40, bi('branch F(x)', '分支变化 F(x)'), size=13, color=WHITE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=164, h=124,
              xlim=(0.4, 3.6), ylim=(-1.5, 2.5),
              xticks=[], yticks=[-1, 0, 1, 2],
              xlabel=bi('slot', '位置'), ylabel=bi('value', '数值'), shown=False)

    y0 = ax.Y(0.0)
    y_bot = ax.Y(-1.5)
    sc.line('z0-h', ax.X(0.4), y0, ax.X(3.6), y0, color=DIM, sw=1.1, dash='3 3', o=0)

    bw = 18
    for i in range(len(branch)):
        cx = ax.X(i + 1)
        sc.line(f'xtk-{i}', cx, y_bot, cx, y_bot + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y_bot + 16, f'c_{i + 1}', size=13, color=GREY, weight=700, o=0)

        ys = ax.Y(float(sx[i]))
        if sx[i] >= 0:
            sc.rect(f'bs-{i}', cx - bw - 1, ys, bw, y0 - ys, fill=TEAL, stroke=WHITE, sw=0.8, rx=2, o=0)
        else:
            sc.rect(f'bs-{i}', cx - bw - 1, y0, bw, ys - y0, fill=TEAL, stroke=WHITE, sw=0.8, rx=2, o=0)

        yb = ax.Y(float(branch[i]))
        if branch[i] >= 0:
            sc.rect(f'bb-{i}', cx + 1, yb, bw, y0 - yb, fill=WHITE, stroke=GREY, sw=0.8, rx=2, o=0)
        else:
            sc.rect(f'bb-{i}', cx + 1, y0, bw, yb - y0, fill=WHITE, stroke=GREY, sw=0.8, rx=2, o=0)

    # Right summary card
    sc.rect('card', 222, 54, 170, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 72, bi('2 slots → 3 slots', '两维输入 → 三维合并'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 96, f'x = {xv}', size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 307, 120, f'Sx = {sxv}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 307, 144, f'F = {bv}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 307, 172, f'H = {mv}', size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 307, 198, bi('Mapped, not unchanged', '经映射后不再原样直通'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Unchanged pass-through needs matching sizes;',
               '原样直通的捷径要求两边长度一致；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('mapping through S aligns sizes, not unchanged x',
               '经过矩阵 S 对齐后，捷径便不再是原样输入'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Project x through S
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'z0-h': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'bs-0': {'o': 1, 'fill': YELLOW}, 'bs-1': {'o': 1, 'fill': YELLOW}, 'bs-2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up example, two-number input {xv} cannot add straight onto a three-number branch, so matrix S maps it to three slots first.',
                 f'在这个虚构例子里，两维输入 {xv} 不能直接加到三维分支上，先由矩阵 S 把它映成三个位置。'), s1)

    # Step 2: 3-coordinate branch F(x)
    sc.change(bi(f'Now the mapped shortcut Sx and the branch change {bv} both have three slots, side by side.',
                 f'现在映射后的捷径 Sx 与分支输出 {bv} 都是三个位置，正好一一对齐。'), {
        'bs-0': {'fill': TEAL}, 'bs-1': {'fill': TEAL}, 'bs-2': {'fill': TEAL},
        'r1': {'fill': GREY}, 'r2': {'fill': TEAL},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'bb-0': {'o': 1, 'fill': YELLOW}, 'bb-1': {'o': 1, 'fill': YELLOW}, 'bb-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Coordinate-wise sum H(x)
    sc.change(bi(f'Adding the two bars in each slot gives the combined output H(x) = {mv}.',
                 f'把每个位置上的两项相加，就得到合并后的总输出 H(x) = {mv}。'), {
        'bb-0': {'fill': WHITE}, 'bb-1': {'fill': WHITE}, 'bb-2': {'fill': WHITE},
        'r3': {'fill': WHITE},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('A pure pass-through shortcut works only when input and branch have the same size; once mapped by S, the shortcut transforms x too.',
                 '原样直通的捷径只在输入与分支维度相同时成立；一旦加上映射 S，捷径本身也在改变输入。'), {
        'r4': {'fill': GREY},
        'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_residual_correction_trajectory():
    lrs = fmt_frac(lr)
    sc = Scene(bi('Learning a small add-on vs starting from zero',
                  '在直通基线上学微调，与从零起步的对比'), h=320)

    # Legend
    sc.line('lg1-l', 14, 36, 30, 36, color=BLUE, sw=2.4, o=0)
    sc.text('lg1-t', 35, 40, bi('b=1 (locked)', 'b=1 (固定)'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 132, 36, 148, 36, color=BLUE, sw=2.2, dash='4 2', o=0)
    sc.text('lg2-t', 153, 40, bi('b₀=1 (free)', 'b₀=1 (可调)'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg3-l', 258, 36, 274, 36, color=PURPLE, sw=2.4, o=0)
    sc.text('lg3-t', 279, 40, bi('b₀=0 (free)', 'b₀=0 (可调)'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=162, h=124,
              xlim=(0.0, 5.0), ylim=(0.0, 1.6),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 0.4, 0.8, 1.2, 1.6],
              xlabel=bi('step t', '步数 t'), ylabel=bi('error L', '误差 L'), shown=False)

    ts = [r[0] for r in tr_fixed]
    lf = [float(r[3]) for r in tr_fixed]
    lz = [float(r[3]) for r in tr_zero]

    sc.polyline('c-fix', ax.pts(ts, lf), color=BLUE, sw=2.4, o=0)
    sc.polyline('c-match', ax.pts(ts, lf), color=BLUE, sw=2.2, dash='4 3', o=0)
    sc.polyline('c-zero', ax.pts(ts, lz), color=PURPLE, sw=2.3, o=0)
    sc.circle('df5', ax.X(5), ax.Y(lf[-1]), 4.4, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('dz5', ax.X(5), ax.Y(lz[-1]), 4.4, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 220, 54, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 72, bi(f'step {lrs}, goal x+x²/4', f'步长 {lrs}，目标 x+x²/4'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 98, bi(f't=0: err = {fmt_frac(tr_fixed[0][3])}', f'起点: 误差 = {fmt_frac(tr_fixed[0][3])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 306, 120, bi(f't=5: a = {fmt_frac(tr_fixed[-1][1])}', f'5步: a = {fmt_frac(tr_fixed[-1][1])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 306, 140, bi(f'err = {fmt_frac(tr_fixed[-1][3])}', f'误差 = {fmt_frac(tr_fixed[-1][3])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 306, 168, bi('b₀=1 free: same curve', 'b₀=1 可调: 曲线重合'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 306, 198, bi(f'b₀=0 at t=5: ≈{fmt_f(tr_zero[-1][3])}', f'b₀=0 走5步: ≈{fmt_f(tr_zero[-1][3])}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('In this small run, b₀=0 vs b₀=1 starts differently',
               '在此小例子里，b₀=0 与 b₀=1 起点函数本就不同'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('and alone does not prove a universal advantage',
               '仅凭这一差距并不能证明普遍的优化优势'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Fixed identity skip (b=1)
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'c-fix': {'o': 1, 'stroke': YELLOW}, 'df5': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this toy fit for x + x²/4, a pass-through x leaves only ax² to learn: in 5 steps, a reaches {fmt_frac(tr_fixed[-1][1])} and error drops to {fmt_frac(tr_fixed[-1][3])}.',
                 f'在这个拟合 x + x²/4 的小例子里，直通项已给出 x，只需学 ax²：5 步后 a 到 {fmt_frac(tr_fixed[-1][1])}，误差降至 {fmt_frac(tr_fixed[-1][3])}。'), s1)

    # Step 2: Matched learned skip (b0=1)
    sc.change(bi('Letting shortcut weight b move too—while still starting at b₀ = 1—keeps b’s pull at 0 on symmetric inputs, tracing the exact same curve.',
                 '就算允许捷径系数 b 跟着学，只要从 b₀ = 1 起步，对称输入下它的推力恒为 0，整条曲线完全重合。'), {
        'c-fix': {'stroke': BLUE}, 'df5': {'fill': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'c-match': {'o': 1, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Zero-start learned skip (b0=0)
    sc.change(bi(f'Starting b₀ = 0 instead begins from an all-zero curve rather than x, finishing 5 steps much higher at error about {fmt_f(tr_zero[-1][3])}.',
                 f'若改从 b₀ = 0 起步，一开始连基线 x 都没有，走完 5 步后误差还停在约 {fmt_f(tr_zero[-1][3])}。'), {
        'c-match': {'stroke': BLUE},
        'r4': {'fill': BLUE},
        'lg3-l': {'o': 1}, 'lg3-t': {'o': 1},
        'c-zero': {'o': 1, 'stroke': YELLOW}, 'dz5': {'o': 1, 'fill': YELLOW},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope caveat
    sc.change(bi('In this small run, b₀ = 0 and b₀ = 1 start at different functions, so their gap alone cannot prove residual blocks always train faster.',
                 '在这个小例子里，b₀ = 0 与 b₀ = 1 初始函数本就不同，仅凭这一差距不能证明捷径在所有模型里都更好训。'), {
        'c-zero': {'stroke': PURPLE}, 'dz5': {'fill': PURPLE},
        'r5': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('projection-merge-shapes', scene_projection_merge_shapes),
                 ('residual-correction-trajectory', scene_residual_correction_trajectory)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
