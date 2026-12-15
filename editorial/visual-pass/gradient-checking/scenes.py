import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('gradient-checking')
loss_fn = ns['loss']
grad_fn = ns['gradient']
central = ns['central']
agrees = ns['agrees']
relu_diff = ns['relu_difference']  # 0.5

theta0 = [0.7, -0.4]
g_true = grad_fn(theta0)
g_num5 = central(loss_fn, theta0, 1e-5)
g_wrong = [g_true[0], g_true[1] + 0.1]
ok_true = agrees(g_num5, g_true)
ok_wrong = agrees(g_num5, g_wrong)
assert ok_true and (not ok_wrong)

dir_v = [0.6, 0.8]
h5 = 1e-5
dir_plus = [x + h5 * v for x, v in zip(theta0, dir_v)]
dir_minus = [x - h5 * v for x, v in zip(theta0, dir_v)]
dir_num = (loss_fn(dir_plus) - loss_fn(dir_minus)) / (2 * h5)
dir_ana = sum(g * v for g, v in zip(g_true, dir_v))
ok_dir = agrees([dir_num], [dir_ana])
assert ok_dir

# Sweep h = 10^(-k) for k = 1..13
exps = list(range(-1, -14, -1))
errs = []
for e in exps:
    h = 10.0 ** e
    gn = central(loss_fn, theta0, h)
    err = max(abs(a - b) for a, b in zip(gn, g_true))
    errs.append(err)
log_errs = [math.log10(max(e, 1e-16)) for e in errs]

err_1 = errs[0]     # h = 1e-1
err_5 = errs[4]     # h = 1e-5
err_13 = errs[12]   # h = 1e-13

OUT = R / 'public' / 'anim' / 'gradient-checking'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def scene_step_size_tradeoff_and_error():
    sc = Scene(bi('Central-difference error vs step size h',
                  '中心差分误差随扰动步长 h 的变化'), h=318)

    # Legend at top
    sc.rect('leg-t', 10, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-tt', 24, 29, bi('O(h²) truncation', 'O(h²) 截断'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-s', 162, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-st', 176, 29, bi('sweet spot', '最佳区间'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-r', 266, 20, 10, 10, fill=RED, rx=2, o=0)
    sc.text('leg-rt', 280, 29, bi('rounding error', '舍入误差'), size=13, color=RED, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=172, h=124,
              xlim=(-13.6, -0.4), ylim=(-14.5, -1.5),
              xticks=[-12, -8, -4], yticks=[-12, -8, -4],
              xlabel='log₁₀(h)', ylabel=bi('log₁₀(err)', 'log₁₀ 误差'), shown=False)

    min_i = min(range(len(log_errs)), key=lambda i: log_errs[i])
    sc.polyline('curve-t', ax.pts(exps[:min_i + 1], log_errs[:min_i + 1]), color=BLUE, sw=2.2, o=0)
    sc.polyline('curve-r', ax.pts(exps[min_i:], log_errs[min_i:]), color=RED, sw=2.2, o=0)

    # Highlighted points: h=1e-1 (idx 0), h=1e-5 (idx 4), h=1e-13 (idx 12)
    sc.circle('p1', ax.X(exps[0]), ax.Y(log_errs[0]), 4.5, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p5', ax.X(exps[4]), ax.Y(log_errs[4]), 4.8, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.circle('p13', ax.X(exps[12]), ax.Y(log_errs[12]), 4.5, fill=RED, stroke=WHITE, sw=1.0, o=0)

    sc.text('l1', ax.X(exps[0]) - 8, ax.Y(log_errs[0]) + 4, '1e−1', size=13, color=BLUE, weight=700, anchor='end', o=0)
    sc.text('l5', ax.X(exps[4]), ax.Y(log_errs[4]) + 18, '1e−5', size=13, color=TEAL, weight=700, o=0)
    sc.text('l13', ax.X(exps[12]) + 8, ax.Y(log_errs[12]) + 4, '1e−13', size=13, color=RED, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 228, 48, 164, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 310, 68, bi('θ = (0.7, −0.4)', 'θ = (0.7, −0.4)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 310, 94, f'h=1e−1: ≈{sminus(f"{err_1:.1e}")}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 310, 118, f'h=1e−5: ≈{sminus(f"{err_5:.1e}")}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 310, 142, f'h=1e−13: ≈{sminus(f"{err_13:.1e}")}', size=13, color=RED, weight=700, o=0)
    sc.text('r4', 310, 166, bi('atol=1e−8, rtol=1e−6', '绝对1e−8 相对1e−6'), size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 310, 190, bi('Smaller h ≠ better', '步长并非越小越好'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Balance O(h²) truncation against floating-point error',
               '在 O(h²) 截断误差与浮点舍入误差之间取平衡'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Large h = 1e-1 -> truncation error dominates
    s1 = ax.show(1)
    s1.update({
        'leg-t': {'o': 1}, 'leg-tt': {'o': 1},
        'curve-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'p1': {'o': 1, 'fill': YELLOW}, 'l1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At θ = (0.7, −0.4), large step h = 1e−1 leaves O(h²) truncation error ≈ {sminus(f"{err_1:.1e}")}.',
                 f'在 θ = (0.7, −0.4) 处，较大步长 h = 1e−1 留下约 {sminus(f"{err_1:.1e}")} 的 O(h²) 截断误差。'), s1)

    # Step 2: Sweet spot h = 1e-5
    sc.change(bi(f'Shrinking h to 1e−5 drops the error to ≈ {sminus(f"{err_5:.1e}")}, well inside atol = 1e−8 and rtol = 1e−6.',
                 f'把步长缩小到 h = 1e−5 后误差降至约 {sminus(f"{err_5:.1e}")}，轻松落在容差 1e−8 与 1e−6 内。'), {
        'p1': {'fill': BLUE}, 'l1': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'leg-s': {'o': 1}, 'leg-st': {'o': 1},
        'p5': {'o': 1, 'fill': YELLOW}, 'l5': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Tiny h = 1e-13 -> rounding error climbs back up
    sc.change(bi(f'Shrinking further to h = 1e−13 amplifies floating-point cancellation, pushing error back up to ≈ {sminus(f"{err_13:.1e}")}.',
                 f'继续缩到 h = 1e−13 会放大浮点相消误差，使偏差重新回升到约 {sminus(f"{err_13:.1e}")}。'), {
        'p5': {'fill': TEAL}, 'l5': {'fill': TEAL}, 'r2': {'fill': TEAL}, 'r4': {'fill': GREY},
        'leg-r': {'o': 1}, 'leg-rt': {'o': 1}, 'curve-r': {'o': 1},
        'p13': {'o': 1, 'fill': YELLOW}, 'l13': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Try several step sizes in float64 and inspect actual differences; one fixed tolerance is not a proof for every function and dtype.',
                 '在双精度下试几个步长并查看实际差值；单一固定容差也不能证明对每个函数和数据类型都成立。'), {
        'p13': {'fill': RED}, 'l13': {'fill': RED}, 'r3': {'fill': RED}, 'r5': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_coordinate_wrong_and_relu_kink():
    sc = Scene(bi('Pass true grad, reject wrong, spot ReLU kink',
                  '通过正确梯度、拒绝错误梯度、识别拐点'), h=318)

    # Legend at top (includes blue num y bar)
    sc.rect('leg-a', 14, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-at', 28, 29, bi('ana y', '解析 y'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-n', 102, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-nt', 116, 29, bi('num y', '差分 y'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-w', 194, 20, 10, 10, fill=RED, rx=2, o=0)
    sc.text('leg-wt', 208, 29, bi('wrong', '错导数'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.rect('leg-k', 286, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-kt', 300, 29, bi('kink', '拐点'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=44, y=56, w=176, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 1.85),
              xticks=[], yticks=[0, 0.75, 1.5],
              xlabel='', ylabel=bi('derivative', '导数值'), shown=False)
    sc.text('xl-t', 132, ax.Y(0) + 46, bi('check', '检查项'), size=13, color=GREY, o=0)

    bars = [
        (0, bi('ana y', '解析 y'), g_true[1], f'≈{g_true[1]:.2f}', TEAL, 16),
        (1, bi('num y', '差分 y'), g_num5[1], f'≈{g_num5[1]:.2f}', BLUE, 30),
        (2, bi('+0.1', '错+0.1'), g_wrong[1], f'≈{g_wrong[1]:.2f}', RED, 16),
        (3, bi('ReLU 0', 'ReLU 0 '), relu_diff, f'{relu_diff:.1f}', PURPLE, 30),
    ]
    for i, lbl, val, txt, col, yoff in bars:
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + yoff, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        sc.rect(f'b-{i}', cx - 12, yv, 24, ax.Y(0) - yv,
                fill=col, fill_opacity=0.80, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 6, txt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 226, 48, 166, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 309, 68, bi('Check outcomes', '检查结果对照'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 94, bi('True grad: pass', '正确梯度：通过'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 309, 118, bi('Wrong +0.1: fail', '改错 +0.1：拒绝'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 309, 142, bi(f'Dir (0.6,0.8) ≈ {dir_ana:.2f}', f'方向 (0.6,0.8) ≈ {dir_ana:.2f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 309, 166, bi('ReLU(0): 0.5 vs 0', 'ReLU(0): 0.5 对 0'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 309, 190, bi('Kink ≠ bug', '不可微点 ≠ 代码错误'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Confirm the test fails on bugs and respects kink rules',
               '确认测试能拒真错，并把不可微拐点与代码错误分开'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: True analytic vs central difference agree (reveal bars 0 & 1 and their ticks)
    s1 = ax.show(1)
    s1.update({
        'leg-a': {'o': 1}, 'leg-at': {'o': 1},
        'leg-n': {'o': 1}, 'leg-nt': {'o': 1},
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At θ = (0.7, −0.4), analytic ∂f/∂y ≈ {g_true[1]:.4f} matches central difference ≈ {g_num5[1]:.4f}, so the check passes.',
                 f'在 θ = (0.7, −0.4) 处，解析 ∂f/∂y ≈ {g_true[1]:.4f} 与中心差分 ≈ {g_num5[1]:.4f} 相符，核对通过。'), s1)

    # Step 2: Corrupted +0.1 is rejected + directional check agrees
    sc.change(bi(f'Corrupting ∂f/∂y by +0.1 (to ≈ {g_wrong[1]:.4f}) fails the check; the directional derivative along (0.6, 0.8) agrees at ≈ {dir_ana:.4f}.',
                 f'把 ∂f/∂y 改错 +0.1（约 {g_wrong[1]:.4f}）后核对失败；沿 (0.6, 0.8) 的方向导数在约 {dir_ana:.4f} 处一致。'), {
        'leg-w': {'o': 1}, 'leg-wt': {'o': 1},
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL},
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE}, 'r1': {'fill': TEAL},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: ReLU kink at 0 gives 0.5 vs common backward 0
    sc.change(bi(f'At a ReLU kink x = 0, central difference returns {relu_diff} while a common backward convention returns 0 — disagreement here does not prove a bug.',
                 f'在 ReLU 拐点 x = 0 处，中心差分得 {relu_diff} 而常见反向约定返回 0——此处不一致并不证明代码有错。'), {
        'leg-k': {'o': 1}, 'leg-kt': {'o': 1},
        'b-2': {'stroke': RED}, 'l-2': {'fill': RED}, 'r2': {'fill': RED}, 'r3': {'fill': BLUE},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (exact wording from batch-53.md)
    sc.change(bi('Confirm the checker rejects a known wrong gradient, and test smooth points or explicitly account for the convention.',
                 '确认检查程序能拒绝已知错误梯度，并在光滑点测试或明确说明不可微处的导数约定。'), {
        'b-3': {'stroke': PURPLE}, 'l-3': {'fill': PURPLE},
        'r4': {'fill': PURPLE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('step-size-tradeoff-and-error', scene_step_size_tradeoff_and_error),
                 ('coordinate-wrong-and-relu-kink', scene_coordinate_wrong_and_relu_kink)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
