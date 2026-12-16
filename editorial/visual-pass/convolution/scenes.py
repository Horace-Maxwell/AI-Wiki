import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('convolution')
output_size = ns['output_size']
correlate2d = ns['correlate2d']

H_PLAIN, K_PLAIN, P_PLAIN, S_PLAIN, D_PLAIN = 5, 3, 0, 1, 1
H_DIL, K_DIL, P_DIL, S_DIL, D_DIL = 7, 3, 1, 2, 2

OUT_PLAIN = output_size(H_PLAIN, K_PLAIN, padding=P_PLAIN, stride=S_PLAIN, dilation=D_PLAIN)
OUT_DIL = output_size(H_DIL, K_DIL, padding=P_DIL, stride=S_DIL, dilation=D_DIL)
EFF_DIL = D_DIL * (K_DIL - 1) + 1
PAD_LEN = H_DIL + 2 * P_DIL
STARTS_PLAIN = [i * S_PLAIN for i in range(OUT_PLAIN)]
STARTS_DIL = [i * S_DIL for i in range(OUT_DIL)]

X2 = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
K2 = [[1, 0], [0, -1]]
Y2 = correlate2d(X2, K2)
Y1_CORR = correlate2d([[1, 3, 8]], [[1, -1]])[0]
Y1_REV = correlate2d([[1, 3, 8]], [[-1, 1]])[0]

ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'convolution'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def fmt_list(vals, sep=', '):
    return sep.join(sminus(v) for v in vals)


def scene_output_shape_stride_dilation():
    st_p = fmt_list(STARTS_PLAIN, ',')
    st_d = fmt_list(STARTS_DIL, ', ')
    st_d_zh = fmt_list(STARTS_DIL, '、')

    sc = Scene(bi('Output size: plain vs padded dilated',
                  '输出大小：普通配置与填充膨胀配置'), h=320)

    # Legend: BLUE = plain, TEAL = padded dilated (zh keeps k=3!)
    sc.rect('leg-p', 12, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-pt', 26, 29, bi('plain: step 1', '普通：步幅 1'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-d', 156, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-dt', 170, 29, bi('padded, spaced taps, step 2', '填充、拉开采样点、步幅 2'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Top row: plain H = 5 square cells (28x28)
    sc.text('p-lbl', 24, 60, bi(f'Plain input ({H_PLAIN})', f'普通输入 ({H_PLAIN})'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    for i in range(H_PLAIN):
        cx = 24 + i * 32
        sc.rect(f'pc-{i}', cx, 70, 28, 28, fill='#172136', stroke=BLUE, sw=1.3, rx=4, o=0)
        sc.text(f'pt-{i}', cx + 14, 89, str(i), size=13, color=WHITE, weight=700, o=0)
    sc.rect('p-win', 22, 68, 96, 32, fill='none', stroke=YELLOW, sw=1.8, rx=5, o=0)
    sc.text('p-out', 200, 89, bi(f'starts {st_p} → {OUT_PLAIN}', f'起点 {st_p} → 输出 {OUT_PLAIN}'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    # Bottom row: H = 7 with p = 1 -> 9 square cells (30x30)
    sc.text('d-lbl', 24, 130, bi(f'Padded input ({H_DIL} + 2×{P_DIL} = {PAD_LEN})', f'填充后输入 ({H_DIL} + 2×{P_DIL} = {PAD_LEN})'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)
    for i in range(PAD_LEN):
        cx = 24 + i * 35
        is_pad = (i == 0 or i == PAD_LEN - 1)
        sc.rect(f'dc-{i}', cx, 140, 30, 30,
                fill='#172136' if not is_pad else 'none',
                stroke=GREY if is_pad else TEAL,
                sw=1.2, dash='3 2' if is_pad else None, rx=4, o=0)

    for idx, slot in enumerate((0, 2, 4)):
        cx = 24 + slot * 35
        sc.rect(f'dtap-{idx}', cx, 140, 30, 30, fill=TEAL, fill_opacity=0.35, stroke=YELLOW, sw=1.8, rx=4, o=0)

    for i in range(PAD_LEN):
        cx = 24 + i * 35
        is_pad = (i == 0 or i == PAD_LEN - 1)
        lbl = bi('pad', '填充') if is_pad else str(i - 1)
        sc.text(f'dt-{i}', cx + 15, 160, lbl, size=13, color=GREY if is_pad else WHITE, weight=700, o=0)

    sc.line('eff-l', 24, 180, 24 + 4 * 35 + 30, 180, color=YELLOW, sw=1.6, o=0)
    sc.text('eff-t', 24 + 2 * 35 + 15, 196,
            bi(f'span = {D_DIL}({K_DIL}−1)+1 = {EFF_DIL}', f'有效跨度 = {D_DIL}({K_DIL}−1)+1 = {EFF_DIL}'),
            size=13, color=YELLOW, weight=700, o=0)

    sc.text('d-out', 24, 224,
            bi(f'stride {S_DIL} starts: {st_d} → output = ⌊({PAD_LEN}−{EFF_DIL})/{S_DIL}⌋ + 1 = {OUT_DIL}',
               f'步幅 {S_DIL} 起点: {st_d} → 输出长度 = ⌊({PAD_LEN}−{EFF_DIL})/{S_DIL}⌋ + 1 = {OUT_DIL}'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Valid starts 0, s, 2s… set output length',
               '合法起点 0, s, 2s… 的个数决定输出长度'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plain H=5, k=3
    s1 = {'leg-p': {'o': 1}, 'leg-pt': {'o': 1}, 'p-lbl': {'o': 1},
          'p-win': {'o': 1, 'stroke': YELLOW}, 'p-out': {'o': 1, 'fill': YELLOW}}
    for i in range(H_PLAIN):
        s1[f'pc-{i}'] = {'o': 1}
        s1[f'pt-{i}'] = {'o': 1}
    sc.change(bi(f'Slide a width-{K_PLAIN} window across a {H_PLAIN}-cell row with no padding and unit step: valid starts zero, one, and two give output length {OUT_PLAIN}.',
                 f'在长 {H_PLAIN} 的输入上滑动宽 {K_PLAIN} 的窗口（无填充、步幅一）：合法起点零、一、二共给出输出长度 {OUT_PLAIN}。'), s1)

    # Step 2: Padded H=7, p=1 -> 9 slots + dilated kernel k_eff = 5
    s2 = {'p-win': {'stroke': BLUE}, 'p-out': {'fill': BLUE},
          'leg-d': {'o': 1}, 'leg-dt': {'o': 1}, 'd-lbl': {'o': 1},
          'eff-l': {'o': 1, 'stroke': YELLOW}, 'eff-t': {'o': 1, 'fill': YELLOW}}
    for i in range(PAD_LEN):
        s2[f'dc-{i}'] = {'o': 1}
        s2[f'dt-{i}'] = {'o': 1}
    for idx in range(3):
        s2[f'dtap-{idx}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Padding a {H_DIL}-cell input by one cell per end gives {PAD_LEN} slots; spacing three taps {D_DIL} apart (dilation) makes the kernel span {EFF_DIL}.',
                 f'给长 {H_DIL} 的输入两端各补一格填充，共 {PAD_LEN} 格；把三个采样点间隔拉开到 {D_DIL}（膨胀），核的有效跨度变为 {EFF_DIL}。'), s2)

    # Step 3: Stride 2 starts 0, 2, 4 -> output 3
    s3 = {'eff-l': {'stroke': TEAL}, 'eff-t': {'fill': TEAL},
          'd-out': {'o': 1, 'fill': YELLOW}}
    for idx in range(3):
        s3[f'dtap-{idx}'] = {'stroke': TEAL}
    sc.change(bi(f'Jumping by stride s = {S_DIL} fits that width-{EFF_DIL} span at starts zero, two, and four—again giving output length {OUT_DIL}.',
                 f'按步幅 s = {S_DIL} 跳跃时，宽 {EFF_DIL} 的有效窗口可落在起点零、二、四，同样得到输出长度 {OUT_DIL}。'), s3)

    # Step 4: Takeaway (matches bar text)
    sc.change(bi('Once the effective kernel span fits inside the padded input, counting valid starts 0, s, 2s… determines the output size.',
                 '只要有效核跨度能放进填充后的输入，数清合法起点 0, s, 2s… 的个数就能确定输出长度。'), {
        'd-out': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_correlate2d_and_kernel_reversal():
    sc = Scene(bi('Shared 2×2 weights and kernel flipping',
                  '共享 2×2 核权重与翻转约定对比'), h=322)

    # Legend: BLUE = cross-correlation (no flip), TEAL = shared 2x2 kernel, ORANGE = reversed kernel
    sc.rect('leg-b', 18, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-bt', 32, 29, bi('no flip', '不翻转核'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-k', 124, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-kt', 138, 29, bi('2×2 kernel', '2×2 共享核'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-r', 238, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-rt', 252, 29, bi('flipped kernel', '翻转核'), size=13, color=ORANGE, weight=700, anchor='start', o=0)

    # Left: 3x3 input X2 (square 26x26 cells)
    sc.text('x-lbl', 66, 56, bi('Input X (3×3)', '输入 X (3×3)'), size=13, color=BLUE, weight=700, o=0)
    for r in range(3):
        for c in range(3):
            cx = 22 + c * 30
            cy = 66 + r * 30
            sc.rect(f'x-{r}-{c}', cx, cy, 26, 26, fill='#172136', stroke=BLUE, sw=1.2, rx=4, o=0)
            sc.text(f'xt-{r}-{c}', cx + 13, cy + 18, str(X2[r][c]), size=13, color=WHITE, weight=700, o=0)
    sc.rect('win0', 20, 64, 60, 60, fill='none', stroke=YELLOW, sw=1.8, rx=5, o=0)

    # Middle: 2x2 kernel K2 (square 26x26 cells)
    sc.text('k-lbl', 158, 56, bi('Kernel K', '核 K'), size=13, color=TEAL, weight=700, o=0)
    for r in range(2):
        for c in range(2):
            cx = 130 + c * 30
            cy = 80 + r * 30
            sc.rect(f'k-{r}-{c}', cx, cy, 26, 26, fill='#172136', stroke=TEAL, sw=1.2, rx=4, o=0)
            sc.text(f'kt-{r}-{c}', cx + 13, cy + 18, sminus(K2[r][c]), size=13, color=TEAL, weight=700, o=0)

    # Right: 2x2 output Y2 (square 26x26 cells)
    sc.text('y-lbl', 242, 56, bi('Output Y', '输出 Y'), size=13, color=BLUE, weight=700, o=0)
    for r in range(2):
        for c in range(2):
            cx = 214 + c * 30
            cy = 80 + r * 30
            sc.rect(f'y-{r}-{c}', cx, cy, 26, 26, fill='#172136', stroke=BLUE, sw=1.2, rx=4, o=0)
            sc.text(f'yt-{r}-{c}', cx + 13, cy + 18, sminus(Y2[r][c]), size=13, color=WHITE, weight=700, o=0)

    # Far right card: 1D reversal check on [1, 3, 8]
    sc.rect('card', 284, 52, 104, 114, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c-h', 336, 72, '[1, 3, 8]', size=13, color=GREY, weight=700, o=0)
    sc.text('c-1', 336, 98, '[1, −1]:', size=13, color=BLUE, weight=700, o=0)
    sc.text('c-2', 336, 116, f'[{sminus(Y1_CORR[0])}, {sminus(Y1_CORR[1])}]', size=13, color=BLUE, weight=700, o=0)
    sc.text('c-3', 336, 140, '[−1, 1]:', size=13, color=ORANGE, weight=700, o=0)
    sc.text('c-4', 336, 158, f'[{Y1_REV[0]}, {Y1_REV[1]}]', size=13, color=ORANGE, weight=700, o=0)

    # Detail lines under grids (factual fix per batch-59!)
    sc.text('eq-line', 200, 194,
            bi('top-left: 1·1 + 2·0 + 4·0 + 5·(−1) = −4',
               '左上窗口: 1×1 + 2×0 + 4×0 + 5×(−1) = −4'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('eq-line2', 200, 222,
            bi(f'here, flipping [1, −1] gives [{Y1_REV[0]}, {Y1_REV[1]}] instead of [{sminus(Y1_CORR[0])}, {sminus(Y1_CORR[1])}]',
               f'这里翻转 [1, −1] 得到 [{Y1_REV[0]}, {Y1_REV[1]}] 而不是 [{sminus(Y1_CORR[0])}, {sminus(Y1_CORR[1])}]'),
            size=13, color=WHITE, weight=700, o=0)

    # Takeaway bar (2 lines, exact wording per batch-59!)
    sc.rect('bar', 16, 252, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 271,
            bi('Keep one convention: here, flipping [1, −1]',
               '手算须保持约定一致：这里翻转 [1, −1]'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 289,
            bi(f'gives [{Y1_REV[0]}, {Y1_REV[1]}] instead of [{sminus(Y1_CORR[0])}, {sminus(Y1_CORR[1])}]',
               f'得到 [{Y1_REV[0]}, {Y1_REV[1]}] 而不是 [{sminus(Y1_CORR[0])}, {sminus(Y1_CORR[1])}]'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Top-left 2x2 window -> -4
    s1 = {'leg-b': {'o': 1}, 'leg-bt': {'o': 1}, 'leg-k': {'o': 1}, 'leg-kt': {'o': 1},
          'x-lbl': {'o': 1}, 'k-lbl': {'o': 1}, 'y-lbl': {'o': 1},
          'win0': {'o': 1}, 'y-0-0': {'o': 1, 'stroke': YELLOW}, 'yt-0-0': {'o': 1, 'fill': YELLOW},
          'eq-line': {'o': 1}}
    for r in range(3):
        for c in range(3):
            s1[f'x-{r}-{c}'] = {'o': 1}
            s1[f'xt-{r}-{c}'] = {'o': 1}
    for r in range(2):
        for c in range(2):
            s1[f'k-{r}-{c}'] = {'o': 1}
            s1[f'kt-{r}-{c}'] = {'o': 1}
    sc.change(bi('Multiply matching cells of the top-left two-by-two window and the shared kernel without flipping, then add: 1 − 5 = −4.',
                 '把左上角二乘二窗口与共享核按对应位置相乘求和（不翻转核，即互相关）：1 − 5 = −4。'), s1)

    # Step 2: All four windows produce -4
    s2 = {'win0': {'stroke': BLUE}, 'y-0-0': {'stroke': BLUE}, 'yt-0-0': {'fill': WHITE},
          'eq-line': {'fill': GREY}}
    for r, c in ((0, 1), (1, 0), (1, 1)):
        s2[f'y-{r}-{c}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'yt-{r}-{c}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Sliding that same two-by-two kernel across all four window positions reuses the same weights and outputs −4 in every cell.',
                 '把同一个二乘二共享核滑过全部四个窗口位置，复用同一组权重，四个输出格全都得到 −4。'), s2)

    # Step 3: 1D reversal on [1, 3, 8]
    s3 = {'leg-r': {'o': 1}, 'leg-rt': {'o': 1},
          'card': {'o': 1}, 'c-h': {'o': 1},
          'c-1': {'o': 1, 'fill': YELLOW}, 'c-2': {'o': 1, 'fill': YELLOW},
          'c-3': {'o': 1, 'fill': YELLOW}, 'c-4': {'o': 1, 'fill': YELLOW},
          'eq-line2': {'o': 1, 'fill': YELLOW}}
    for r, c in ((0, 1), (1, 0), (1, 1)):
        s3[f'y-{r}-{c}'] = {'stroke': BLUE}
        s3[f'yt-{r}-{c}'] = {'fill': WHITE}
    sc.change(bi(f'On the card’s three-number row, weights one and minus one give [{sminus(Y1_CORR[0])}, {sminus(Y1_CORR[1])}] unflipped, whereas flipping them gives [{Y1_REV[0]}, {Y1_REV[1]}].',
                 f'在右侧三数序列上，不翻转一和负一的核（互相关）得 [{sminus(Y1_CORR[0])}, {sminus(Y1_CORR[1])}]，翻转核（严格数学卷积）则得 [{Y1_REV[0]}, {Y1_REV[1]}]。'), s3)

    # Step 4: Takeaway (factual fix matching bar text)
    sc.change(bi(f'Frameworks usually skip flipping, so keep one convention in hand checks: flipping that kernel here gives [{Y1_REV[0]}, {Y1_REV[1]}] instead of [{sminus(Y1_CORR[0])}, {sminus(Y1_CORR[1])}].',
                 f'深度学习框架通常不翻转核，手算对照公式时须统一约定：此处翻转核会得 [{Y1_REV[0]}, {Y1_REV[1]}] 而非 [{sminus(Y1_CORR[0])}, {sminus(Y1_CORR[1])}]。'), {
        'c-1': {'fill': BLUE}, 'c-2': {'fill': BLUE},
        'c-3': {'fill': ORANGE}, 'c-4': {'fill': ORANGE},
        'eq-line2': {'fill': WHITE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('output-shape-stride-dilation', scene_output_shape_stride_dilation),
                 ('correlate2d-and-kernel-reversal', scene_correlate2d_and_kernel_reversal)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
