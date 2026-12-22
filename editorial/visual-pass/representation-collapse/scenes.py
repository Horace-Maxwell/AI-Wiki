import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *
import numpy as np

R = Path(__file__).resolve().parents[3]
ns = article_ns('representation-collapse')
views = ns['views']
objective = ns['objective']
diagnostics = ns['diagnostics']

a, _ = views()
w = np.eye(3)
ckpts = (0, 10, 40, 150, 400)
snaps = {}
for step in range(401):
    if step in ckpts:
        loss, _ = objective(w)
        var_sum = float(diagnostics(a @ w)['variances'].sum())
        snaps[step] = (float(loss), var_sum, [float(x) for x in np.diag(w)])
    if step < 400:
        _, g = objective(w)
        w -= 0.1 * g

OUT = R / 'public' / 'anim' / 'representation-collapse'
dims = {}


def scene_alignment_collapse():
    sc = Scene(bi('When a lower loss means lost information',
                  '损失变小，信息却丢了'), h=304)

    sc.text('st-lbl', 24, 24, bi('Step 0', '第 0 步'), size=14, color=YELLOW, anchor='start', weight=700, o=0)
    sc.text('ls-lbl', 376, 24, bi(f'Loss = {snaps[0][0]:.3f}', f'损失 = {snaps[0][0]:.3f}'),
            size=13, color=RED, anchor='end', weight=700, o=0)

    # 3 vertical bars for encoder weights w1, w2, w3 (height 0..1.0) + right card for total feature variance
    base_y = 200
    top_y = 60
    max_h = base_y - top_y
    sc.line('base', 24, base_y, 246, base_y, color=GREY, sw=1.5, o=0)

    bw = 50
    xs = [36, 110, 184]
    cols = [BLUE, PURPLE, RED]
    lbls = [bi('weight 1', '权重 1'), bi('weight 2', '权重 2'), bi('weight 3', '权重 3')]
    for i in range(3):
        sc.rect(f'b-{i}', xs[i], top_y, bw, max_h, fill=cols[i], rx=4, o=0)
        sc.text(f'v-{i}', xs[i] + bw / 2, top_y - 8, '1.00', size=13, color=WHITE, weight=700, o=0)
        sc.text(f'l-{i}', xs[i] + bw / 2, base_y + 20, lbls[i], size=13, color=GREY, weight=700, o=0)

    # Right card: Total feature variance meter (starts at 3.43 -> shrinks to ~0)
    sc.rect('card', 260, 56, 124, 152, fill='#172136', stroke=DIM, sw=1.2, rx=8, o=0)
    sc.text('vh', 322, 78, bi('Output spread', '输出分散度'), size=13, color=GREY, weight=700, o=0)
    sc.text('vv', 322, 110, f'{snaps[0][1]:.2f}', size=18, color=YELLOW, weight=700, o=0)
    sc.text('lh', 322, 146, bi('Loss', '损失'), size=13, color=GREY, o=0)
    sc.text('lv', 322, 174, f'{snaps[0][0]:.3f}', size=15, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 250, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 250 + 19 + 5,
            bi('A low loss can hide outputs that barely differ',
               '损失很低，输出却可能几乎没有区别'),
            size=13, color=YELLOW, weight=700, o=0)

    def frame(step_n, hl_idx, final=False):
        loss, vsum, diag = snaps[step_n]
        ch = {
            'st-lbl': {'o': 1, 'text': bi(f'Step {step_n}', f'第 {step_n} 步'), 'fill': RED if final else YELLOW},
            'ls-lbl': {'o': 1, 'text': bi(f'Loss = {loss:.3f}', f'损失 = {loss:.3f}'), 'fill': TEAL},
            'vv': {'o': 1, 'text': f'{vsum:.2f}', 'fill': RED if final else YELLOW},
            'lv': {'o': 1, 'text': f'{loss:.3f}', 'fill': TEAL},
        }
        for i, val in enumerate(diag):
            h = max(2, max_h * val)
            c = YELLOW if (not final and i in hl_idx) else cols[i]
            ch[f'b-{i}'] = {'o': 1, 'y': base_y - h, 'height': h, 'fill': c}
            ch[f'v-{i}'] = {'o': 1, 'y': base_y - h - 8, 'text': f'{val:.2f}',
                            'fill': c if c == YELLOW else WHITE}
        return ch

    s1 = {'base': {'o': 1}, 'card': {'o': 1}, 'vh': {'o': 1}, 'lh': {'o': 1},
          'l-0': {'o': 1}, 'l-1': {'o': 1}, 'l-2': {'o': 1}}
    s1.update(frame(0, (0, 1, 2)))
    sc.change(bi("Made-up example: a model should give two versions of the same data one output. Its 3 weights start at 1.00; the loss (mismatch) is 0.725.",
           "虚构例子：模型应让同一数据的两个版本得到相同输出。三个权重从 1.00 起步，损失（两者差异）为 0.725。"), s1)

    sc.change(bi(f"Training only shrinks that mismatch. By step 10, weight 3, where the versions differ most, is down to {snaps[10][2][2]:.2f} and the loss falls.",
           f"训练只为缩小差异。到第 10 步，两版本差别最大的权重 3 降到 {snaps[10][2][2]:.2f}，损失也下降。"),
              frame(10, (2,)))

    sc.change(bi(f"By step 40, the third weight is almost zero and the second is down to {snaps[40][2][1]:.2f}. The outputs' spread has shrunk to {snaps[40][1]:.2f}.",
           f"到第 40 步，第三个权重几乎为零，第二个降到 {snaps[40][2][1]:.2f}，输出分散度缩到 {snaps[40][1]:.2f}。"),
              frame(40, (1, 2)))

    sc.change(bi(f"By step 150, only the first weight is clearly above zero ({snaps[150][2][0]:.2f}). The loss is tiny, and the outputs now differ very little.",
           f"到第 150 步，只有权重 1 还明显大于零（{snaps[150][2][0]:.2f}）。损失很小，输出之间的差别也很小了。"),
              frame(150, (0,)))

    s5 = frame(400, (), final=True)
    s5.update({'tbar': {'o': 1}, 'ttxt': {'o': 1}})
    sc.change(bi(f"By step 400 in this small example, the loss shows {snaps[400][0]:.3f} only because the weights shrank to near zero: all outputs are almost alike.",
           f"在这个小例子的第 400 步，损失显示 {snaps[400][0]:.3f}，只因权重缩到接近零：所有输出几乎一样。"), s5)

    return sc


dims['alignment-collapse'] = scene_alignment_collapse().write(OUT, 'alignment-collapse')
print(json.dumps(dims))
