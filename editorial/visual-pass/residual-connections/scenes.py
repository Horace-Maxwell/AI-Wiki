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

# Shared colour convention across both scenes (one colour per meaning):
# BLUE = b₀=1 trajectory (fixed / matched learned), PURPLE = zero-start b₀=0 trajectory,
# TEAL = projected skip Sx, WHITE = branch F(x)


def scene_projection_merge_shapes():
    xv = fmt_vec(x_in)
    sxv = fmt_vec(sx)
    bv = fmt_vec(branch)
    mv = fmt_vec(merged)

    sc = Scene(bi(f'Projection S aligns {xv} with 3D branch',
                  f'投影矩阵 S 将 {xv} 对齐到三维分支'), h=320)

    # Legend
    sc.rect('lg1-b', 16, 30, 11, 11, fill=TEAL, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 32, 40, bi('projected Sx', '投影 Sx'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 136, 30, 11, 11, fill=WHITE, stroke=GREY, sw=0.7, rx=2, o=0)
    sc.text('lg2-t', 152, 40, bi('branch F(x)', '分支 F(x)'), size=13, color=WHITE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=164, h=124,
              xlim=(0.4, 3.6), ylim=(-1.5, 2.5),
              xticks=[], yticks=[-1, 0, 1, 2],
              xlabel=bi('coordinate', '坐标'), ylabel=bi('coord value', '坐标值'), shown=False)

    y0 = ax.Y(0.0)
    y_bot = ax.Y(-1.5)
    sc.line('z0-h', ax.X(0.4), y0, ax.X(3.6), y0, color=DIM, sw=1.1, dash='3 3', o=0)

    bw = 18
    for i in range(len(branch)):
        cx = ax.X(i + 1)
        sc.line(f'xtk-{i}', cx, y_bot, cx, y_bot + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y_bot + 16, f'c{i + 1}', size=13, color=GREY, weight=700, o=0)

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
    sc.text('ch', 307, 72, bi(f'{len(x_in)}D input → {len(branch)}D merge', f'{len(x_in)} 维输入 → {len(branch)} 维合并'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 96, f'x = {xv}', size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 307, 120, f'Sx = {sxv}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 307, 144, f'F = {bv}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 307, 172, f'H = {mv}', size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 307, 198, bi('Not an identity path', '投影跳连非恒等路径'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar (2 lines for clean fit and parity with step 4)
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Identity skip needs matching dimensions;',
               '恒等跳连需要维度一致，否则须经映射；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('projected skip Sx is no longer an identity path',
               '加入投影 S 后便不再是恒等路径'),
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
    sc.change(bi(f'Projection S maps 2-coordinate input x = {xv} to 3-coordinate skip Sx = {sxv}.',
                 f'投影矩阵 S 先把二维输入 x = {xv} 映射到三维跳连向量 Sx = {sxv}。'), s1)

    # Step 2: 3-coordinate branch F(x)
    sc.change(bi(f'The branch outputs 3 coordinates F(x) = {bv}, which now match the projected skip shape.',
                 f'分支输出三维向量 F(x) = {bv}，现在与投影后的跳连形状兼容。'), {
        'bs-0': {'fill': TEAL}, 'bs-1': {'fill': TEAL}, 'bs-2': {'fill': TEAL},
        'r1': {'fill': GREY}, 'r2': {'fill': TEAL},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'bb-0': {'o': 1, 'fill': YELLOW}, 'bb-1': {'o': 1, 'fill': YELLOW}, 'bb-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Coordinate-wise sum H(x)
    sc.change(bi(f'Adding Sx + F(x) coordinate-wise produces H(x) = {mv}.',
                 f'将 Sx 与 F(x) 逐坐标相加，得到合并输出 H(x) = {mv}。'), {
        'bb-0': {'fill': WHITE}, 'bb-1': {'fill': WHITE}, 'bb-2': {'fill': WHITE},
        'r3': {'fill': WHITE},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (matches bar)
    sc.change(bi('A 2-coordinate identity skip cannot be added to a 3-coordinate branch without a mapping, and once projected through S it is no longer an identity path.',
                 '二维恒等跳连无法不经映射直接与三维分支相加，而加入投影 S 后它就不再是恒等路径。'), {
        'r4': {'fill': GREY},
        'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_residual_correction_trajectory():
    lrs = fmt_frac(lr)
    sc = Scene(bi('5-step loss: fixed/matched b₀=1 vs b₀=0',
                  '5 步损失：固定/匹配 b₀=1 与零起点 b₀=0'), h=320)

    # Legend (step 1: b=1 (fixed); step 2: b₀=1 (learned); step 3: b₀=0 (learned))
    sc.line('lg1-l', 14, 36, 30, 36, color=BLUE, sw=2.4, o=0)
    sc.text('lg1-t', 35, 40, bi('b=1 (fixed)', 'b=1 (固定)'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 124, 36, 140, 36, color=BLUE, sw=2.2, dash='4 2', o=0)
    sc.text('lg2-t', 145, 40, bi('b₀=1 (learned)', 'b₀=1 (可学)'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg3-l', 262, 36, 278, 36, color=PURPLE, sw=2.4, o=0)
    sc.text('lg3-t', 283, 40, bi('b₀=0 (learned)', 'b₀=0 (可学)'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=162, h=124,
              xlim=(0.0, 5.0), ylim=(0.0, 1.6),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 0.4, 0.8, 1.2, 1.6],
              xlabel=bi('step t', '步数 t'), ylabel=bi('loss L', '损失 L'), shown=False)

    ts = [r[0] for r in tr_fixed]
    lf = [float(r[3]) for r in tr_fixed]
    lz = [float(r[3]) for r in tr_zero]

    sc.polyline('c-fix', ax.pts(ts, lf), color=BLUE, sw=2.4, o=0)
    sc.polyline('c-match', ax.pts(ts, lf), color=BLUE, sw=2.2, dash='4 3', o=0)
    sc.polyline('c-zero', ax.pts(ts, lz), color=PURPLE, sw=2.3, o=0)
    sc.circle('df5', ax.X(5), ax.Y(lf[-1]), 4.4, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('dz5', ax.X(5), ax.Y(lz[-1]), 4.4, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card (no L₀ ≈ 1.516!)
    sc.rect('card', 220, 54, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 72, bi(f'η={lrs}, target x+x²/4', f'η={lrs}, 目标 x+x²/4'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 98, f't=0: L = {fmt_frac(tr_fixed[0][3])}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 306, 120, f't=5: a={fmt_frac(tr_fixed[-1][1])}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 306, 140, f'L = {fmt_frac(tr_fixed[-1][3])}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 306, 168, bi('b₀=1 learned: identical', 'b₀=1 可学: 轨迹重合'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 306, 198, bi(f'b₀=0 t=5: L≈{fmt_f(tr_zero[-1][3])}', f'b₀=0 5步: L≈{fmt_f(tr_zero[-1][3])}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar (2 lines matching step 4)
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('The b₀=0 vs b₀=1 gap alone cannot prove',
               '仅凭 b₀=0 与 b₀=1 的差异，不能证明'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('a universal optimization advantage',
               '残差连接有普遍优化优势'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Fixed identity skip (b=1)
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'c-fix': {'o': 1, 'stroke': YELLOW}, 'df5': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With fixed identity skip (b = 1) and η = {lrs}, a moves from 0 to {fmt_frac(tr_fixed[-1][1])} in 5 steps as loss drops from {fmt_frac(tr_fixed[0][3])} to {fmt_frac(tr_fixed[-1][3])}.',
                 f'固定恒等跳连 (b = 1)、η = {lrs} 时，5 步后 a 从 0 到达 {fmt_frac(tr_fixed[-1][1])}，损失从 {fmt_frac(tr_fixed[0][3])} 降至 {fmt_frac(tr_fixed[-1][3])}。'), s1)

    # Step 2: Matched learned skip (b0=1)
    sc.change(bi('Allowing b to be learned from b₀ = 1 keeps its gradient at 0 by symmetry, so the learned-skip trajectory matches fixed skip identically.',
                 '若允许 b 从 b₀ = 1 起学习，对称数据使其梯度始终为 0，整个轨迹与固定跳连完全重合。'), {
        'c-fix': {'stroke': BLUE}, 'df5': {'fill': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'c-match': {'o': 1, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Zero-start learned skip (b0=0) — no L₀ ≈ 1.516!
    sc.change(bi(f'Starting b₀ = 0 changes the initial function and follows a different curve, ending at loss ≈ {fmt_f(tr_zero[-1][3], 9)} after 5 steps.',
                 f'若令 b₀ = 0，初始函数已经不同，轨迹也随之改变，5 步后终值损失约为 {fmt_f(tr_zero[-1][3], 9)}。'), {
        'c-match': {'stroke': BLUE},
        'r4': {'fill': BLUE},
        'lg3-l': {'o': 1}, 'lg3-t': {'o': 1},
        'c-zero': {'o': 1, 'stroke': YELLOW}, 'dz5': {'o': 1},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope caveat (matches bar)
    sc.change(bi('The difference between b₀ = 0 and b₀ = 1 alone cannot prove a universal optimization advantage of residual connections.',
                 '仅凭 b₀ = 0 与 b₀ = 1 初始函数不同所造成的差异，不能证明残差连接有普遍优化优势。'), {
        'c-zero': {'stroke': PURPLE}, 'dz5': {'fill': PURPLE},
        'r5': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('projection-merge-shapes', scene_projection_merge_shapes),
                 ('residual-correction-trajectory', scene_residual_correction_trajectory)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
