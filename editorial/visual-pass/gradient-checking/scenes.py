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

err_1 = errs[0]     # h = 10^-1
err_5 = errs[4]     # h = 10^-5
err_13 = errs[12]   # h = 10^-13

_SUP = str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹')


def sup10(e):
    return f'10{str(e).translate(_SUP)}'


def sci_parts(v):
    exp10 = math.floor(math.log10(v))
    return v / (10.0 ** exp10), exp10


m1, e1 = sci_parts(err_1)
m5, e5 = sci_parts(err_5)
m13, e13 = sci_parts(err_13)

OUT = R / 'public' / 'anim' / 'gradient-checking'
dims = {}


def scene_step_size_tradeoff_and_error():
    sc = Scene(bi('Why tiny nudge steps can backfire',
                  '为什么数值微扰步长不是越小越好'), h=318)

    # Legend at top
    sc.rect('leg-t', 10, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-tt', 24, 29, bi('curve-bend error', '近似截断误差'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-s', 154, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-st', 168, 29, bi('sweet spot', '最佳步长区'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-r', 268, 20, 10, 10, fill=RED, rx=2, o=0)
    sc.text('leg-rt', 282, 29, bi('rounding noise', '浮点舍入噪声'), size=13, color=RED, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=170, h=124,
              xlim=(-13.6, -0.4), ylim=(-14.5, -1.5),
              xticks=[-12, -8, -4], yticks=[-12, -8, -4],
              xlabel=bi('step power (log₁₀)', '步长幂次 (log₁₀)'),
              ylabel=bi('error (log₁₀)', '误差幂次'), shown=False)

    min_i = min(range(len(log_errs)), key=lambda i: log_errs[i])
    sc.polyline('curve-t', ax.pts(exps[:min_i + 1], log_errs[:min_i + 1]), color=BLUE, sw=2.2, o=0)
    sc.polyline('curve-r', ax.pts(exps[min_i:], log_errs[min_i:]), color=RED, sw=2.2, o=0)

    # Highlighted points: h=10^-1 (idx 0), h=10^-5 (idx 4), h=10^-13 (idx 12)
    sc.circle('p1', ax.X(exps[0]), ax.Y(log_errs[0]), 4.5, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p5', ax.X(exps[4]), ax.Y(log_errs[4]), 4.8, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.circle('p13', ax.X(exps[12]), ax.Y(log_errs[12]), 4.5, fill=RED, stroke=WHITE, sw=1.0, o=0)

    sc.text('l1', ax.X(exps[0]) - 8, ax.Y(log_errs[0]) + 4, '10⁻¹', size=13, color=BLUE, weight=700, anchor='end', o=0)
    sc.text('l5', ax.X(exps[4]), ax.Y(log_errs[4]) + 18, '10⁻⁵', size=13, color=TEAL, weight=700, o=0)
    sc.text('l13', ax.X(exps[12]) + 8, ax.Y(log_errs[12]) + 4, '10⁻¹³', size=13, color=RED, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 226, 48, 166, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 309, 68, bi('Point (0.7, −0.4)', '测试点 (0.7, −0.4)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 94, bi(f'step 10⁻¹: {m1:.1f}×{sup10(e1)}', f'步长 10⁻¹：{m1:.1f}×{sup10(e1)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 309, 118, bi(f'step 10⁻⁵: {m5:.1f}×{sup10(e5)}', f'步长 10⁻⁵：{m5:.1f}×{sup10(e5)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 309, 142, bi(f'step 10⁻¹³: {m13:.1f}×{sup10(e13)}', f'步长 10⁻¹³：{m13:.1f}×{sup10(e13)}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 309, 166, bi('tolerances: 10⁻⁸, 10⁻⁶', '容差：10⁻⁸ 与 10⁻⁶'), size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 309, 190, bi('Smaller step ≠ better', '步长过小反而失真'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Balance curve-bend error against rounding noise',
               '在近似截断误差与计算机舍入噪声之间取平衡'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Large h = 10^-1 -> truncation error dominates
    s1 = ax.show(1)
    s1.update({
        'leg-t': {'o': 1}, 'leg-tt': {'o': 1},
        'curve-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'p1': {'o': 1, 'fill': YELLOW}, 'l1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this test example, nudging the input by a wide step of 10⁻¹ leaves curve-bending error near {m1:.1f}×{sup10(e1)}.',
                 f'在这个测试例子里，用较大的微扰步长 10⁻¹ 估算斜率，会留下约 {m1:.1f}×{sup10(e1)} 的曲线截断误差。'), s1)

    # Step 2: Sweet spot h = 10^-5
    sc.change(bi(f'Shrinking the nudge to 10⁻⁵ drops the gap to {m5:.1f}×{sup10(e5)}, comfortably inside the 10⁻⁸ absolute tolerance.',
                 f'把微扰步长缩到最佳区 10⁻⁵ 后，误差降至约 {m5:.1f}×{sup10(e5)}，远小于 10⁻⁸ 的绝对容差。'), {
        'p1': {'fill': BLUE}, 'l1': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'leg-s': {'o': 1}, 'leg-st': {'o': 1},
        'p5': {'o': 1, 'fill': YELLOW}, 'l5': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Tiny h = 10^-13 -> rounding error climbs back up
    sc.change(bi(f'Shrinking too far to 10⁻¹³ subtracts two nearly identical numbers, so rounding noise pushes error back up to {m13:.1f}×{sup10(e13)}.',
                 f'继续缩得过小到 10⁻¹³ 时，两个极相近的数相减放大了舍入噪声，误差回升至约 {m13:.1f}×{sup10(e13)}。'), {
        'p5': {'fill': TEAL}, 'l5': {'fill': TEAL}, 'r2': {'fill': TEAL}, 'r4': {'fill': GREY},
        'leg-r': {'o': 1}, 'leg-rt': {'o': 1}, 'curve-r': {'o': 1},
        'p13': {'o': 1, 'fill': YELLOW}, 'l13': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In double precision, test several step sizes and inspect the gaps; no single fixed tolerance proves every function or number format.',
                 '在双精度下应尝试几种步长并查看实际差值；单一固定容差不能证明适用于一切函数与数值格式。'), {
        'p13': {'fill': RED}, 'l13': {'fill': RED}, 'r3': {'fill': RED}, 'r5': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_coordinate_wrong_and_relu_kink():
    sc = Scene(bi('Catch real bugs, not sharp corners',
                  '揪出真错误，并区分尖角拐点'), h=318)

    # Legend at top
    sc.rect('leg-a', 12, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-at', 26, 29, bi('formula', '公式斜率'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-n', 102, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-nt', 116, 29, bi('nudge', '微扰斜率'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-w', 186, 20, 10, 10, fill=RED, rx=2, o=0)
    sc.text('leg-wt', 200, 29, bi('bug +0.1', '人为改错'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.rect('leg-k', 288, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-kt', 302, 29, bi('corner', '尖角拐点'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=44, y=56, w=174, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 1.85),
              xticks=[], yticks=[0, 0.75, 1.5],
              xlabel='', ylabel=bi('slope value', '斜率数值'), shown=False)
    sc.text('xl-t', 131, ax.Y(0) + 46, bi('slope check', '斜率核对项'), size=13, color=GREY, o=0)

    bars = [
        (0, bi('formula', '公式'), g_true[1], f'≈{g_true[1]:.2f}', TEAL, 16),
        (1, bi('nudge', '微扰'), g_num5[1], f'≈{g_num5[1]:.2f}', BLUE, 30),
        (2, bi('bug +0.1', '错+0.1'), g_wrong[1], f'≈{g_wrong[1]:.2f}', RED, 16),
        (3, bi('corner 0', '零点尖角'), relu_diff, f'{relu_diff:.1f}', PURPLE, 30),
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
    sc.text('ch', 309, 68, bi('Checker outcomes', '检查结果对照'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 94, bi('True slope: pass', '正确斜率：通过'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 309, 118, bi('Buggy +0.1: reject', '加错 0.1：拒绝'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 309, 142, bi(f'Slanted check ≈ {dir_ana:.2f}', f'斜向检查 ≈ {dir_ana:.2f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 309, 166, bi('ReLU corner: 0.5 vs 0', '零点尖角：0.5 对 0'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 309, 190, bi('Corner ≠ code bug', '尖角差异 ≠ 代码错误'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Verify bugs fail; test smooth points or corners',
               '确认检查能拒绝真错，并在光滑点测试或说明拐点约定'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: True analytic vs central difference agree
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
    sc.change(bi(f'At our smooth test point, the y-slope formula gives {g_true[1]:.4f} and the small-nudge check gives {g_num5[1]:.4f}, so the test passes.',
                 f'在光滑测试点上，公式算出的 y 方向斜率为 {g_true[1]:.4f}，微扰估算为 {g_num5[1]:.4f}，两者一致，核对通过。'), s1)

    # Step 2: Corrupted +0.1 is rejected + directional check agrees
    sc.change(bi(f'Adding a deliberate 0.1 bug raises the slope to {g_wrong[1]:.4f} and gets rejected; a slanted direction check also matches at {dir_ana:.4f}.',
                 f'人为加错 0.1 使斜率变成 {g_wrong[1]:.4f} 并被果断拒绝；沿斜向的方向斜率也在 {dir_ana:.4f} 处相符。'), {
        'leg-w': {'o': 1}, 'leg-wt': {'o': 1},
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL},
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE}, 'r1': {'fill': TEAL},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: ReLU kink at 0 gives 0.5 vs common backward 0
    sc.change(bi(f'Right at the sharp ReLU corner at 0, straddling both sides gives {relu_diff} while a common rule outputs 0—not by itself a bug.',
                 f'在零点的 ReLU 尖角处，跨两侧微扰得出 {relu_diff}，而常见反向规则约定输出 0——这本身不代表代码有错。'), {
        'leg-k': {'o': 1}, 'leg-kt': {'o': 1},
        'b-2': {'stroke': RED}, 'l-2': {'fill': RED}, 'r2': {'fill': RED}, 'r3': {'fill': BLUE},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Always verify that your checker rejects a known wrong slope, and test at smooth inputs or account for sharp-corner rules.',
                 '务必确认检查程序能拒绝已知错误斜率，并尽量在光滑点测试，或明确考虑尖角处的斜率约定。'), {
        'b-3': {'stroke': PURPLE}, 'l-3': {'fill': PURPLE},
        'r4': {'fill': PURPLE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('step-size-tradeoff-and-error', scene_step_size_tradeoff_and_error),
                 ('coordinate-wrong-and-relu-kink', scene_coordinate_wrong_and_relu_kink)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
