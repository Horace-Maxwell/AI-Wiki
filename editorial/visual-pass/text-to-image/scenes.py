import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('text-to-image')
d = ns['demo']()

p_init = ns['next_probability']([], 'horizontal')       # 0.25
p_h2 = ns['next_probability']([1], 'horizontal')        # 1.0
p_v2 = ns['next_probability']([1], 'vertical')          # 0.0
ind_mass = d['independent_valid_mass']                  # 0.0004949...

OUT = R / 'public' / 'anim' / 'text-to-image'


def scene_pixel_dependence_vs_independent_marginals():
    sc = Scene(bi('One lit pixel tells a lot about the others',
                  '亮了一个像素，就能知道别的很多'), h=304)

    # Left: 4x4 pixel grid (each cell 34x34 -> 136x136 at x=24..160, y=46..182)
    GX, GY, CS = 24, 46, 34
    sc.text('g-hdr', GX + 68, 28, bi('4×4 picture: chance lit', '4×4 图：点亮机会'),
            size=13, fill=GREY, weight=700, o=0)

    for r in range(4):
        for c in range(4):
            sc.rect(f'px-{r}-{c}', GX + c * CS + 2, GY + r * CS + 2, CS - 4, CS - 4,
                    fill=BLUE, fill_opacity=0.25, stroke=DIM, sw=1.2, rx=4, o=0)

    sc.text('g-sub', GX + 68, 202, bi('Prompt: horizontal', '提示：水平线'),
            size=13, fill=BLUE, weight=700, o=0)

    # Right: Two live probability bars: P(pixel 2 = 1 | pixel 1 = 1) and Valid-image probability
    RX, RW = 186, 186
    sc.text('b1-hdr', RX, 56, bi('Chance pixel 2 is lit', '第 2 个像素点亮的机会'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)
    sc.rect('b1-tr', RX, 66, RW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b1-bar', RX, 66, RW * p_init, 22, fill=BLUE, rx=4, o=0)
    sc.text('b1-val', RX + RW / 2, 106, f'{p_init:.2f}', size=13, fill=BLUE, weight=700, o=0)

    sc.text('b2-hdr', RX, 134, bi('Chance of a whole clean line', '画出完整直线的机会'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)
    sc.rect('b2-tr', RX, 144, RW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b2-bar', RX, 144, RW, 22, fill=TEAL, rx=4, o=0)
    sc.text('b2-val', RX + RW / 2, 184, '1.00', size=13, fill=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('Pixels drawn alone lose the shape',
               '像素各画各的，形状就丢了'),
            size=13, fill=YELLOW, weight=700, o=0)

    def set_grid(probs_fn, hi_cell=None):
        u = {}
        for r in range(4):
            for c in range(4):
                p = probs_fn(r, c)
                is_hi = hi_cell == (r, c)
                col = YELLOW if is_hi else (TEAL if p >= 0.99 else BLUE)
                op = 0.95 if p >= 0.99 else (0.28 if p > 0.01 else 0.06)
                u[f'px-{r}-{c}'] = {'o': 1, 'fill': col, 'fill_opacity': op,
                                    'stroke': YELLOW if is_hi else (TEAL if p >= 0.99 else DIM)}
        return u

    # Step 1: Under "horizontal", before any pixel is drawn, every pixel has marginal P = 0.25
    s1 = {
        'g-hdr': {'o': 1}, 'g-sub': {'o': 1},
        'b1-hdr': {'o': 1}, 'b1-tr': {'o': 1}, 'b1-bar': {'o': 1, 'width': RW * p_init, 'fill': YELLOW},
        'b1-val': {'o': 1, 'text': f'{p_init:.2f}', 'fill': YELLOW},
            }
    s1.update(set_grid(lambda r, c: p_init))
    sc.change(
        bi(f'Made-up world of 8 pictures, each one straight line. Asked for a flat line, every pixel starts with a {p_init:.2f} chance.',
           f'虚构世界只有 8 张图，每张是一条直线。要求画横线时，每个像素起初的点亮机会都是 {p_init:.2f}。'),
        s1,
    )

    # Step 2: Observe pixel (0,0) = ON -> conditional law locks row 0 to 1.00, rows 1..3 to 0.00!
    s2 = set_grid(lambda r, c: 1.0 if r == 0 else 0.0, hi_cell=(0, 0))
    s2.update({
        'b1-bar': {'width': RW * p_h2, 'fill': YELLOW},
        'b1-val': {'text': f'{p_h2:.2f}', 'fill': YELLOW},
    })
    sc.change(
        bi(f'Pixel 1 comes out lit. Only the top row fits, so pixel 2 jumps from {p_init:.2f} to {p_h2:.2f}.',
           f'第 1 个像素亮了，只剩最上面那一行符合，第 2 个像素的机会从 {p_init:.2f} 跳到 {p_h2:.2f}。'),
        s2,
    )

    # Step 3: Switch prompt to "vertical" with SAME pixel (0,0) = ON -> col 0 locks to 1.00, pixel 2 drops to 0.00!
    s3 = set_grid(lambda r, c: 1.0 if c == 0 else 0.0, hi_cell=(0, 0))
    s3.update({
        'g-sub': {'text': bi('Prompt: vertical', '提示：垂直线'), 'fill': PURPLE},
        'b1-bar': {'width': max(3.0, RW * p_v2), 'fill': YELLOW},
        'b1-val': {'text': f'{p_v2:.2f}', 'fill': YELLOW},
    })
    sc.change(
        bi(f'Ask for an upright line instead: the same lit pixel now means the left column, and pixel 2 falls to {p_v2:.2f}.',
           f'改要竖线：同一个亮像素就意味着最左一列，第 2 个像素的机会降到 {p_v2:.2f}。'),
        s3,
    )

    # Step 4: Independent-pixel baseline (each pixel stays 0.25 independently) -> valid-image mass collapses to 0.0005!
    s4 = set_grid(lambda r, c: p_init)
    s4.update({
        'g-sub': {'text': bi('Independent (0.25)', '独立抽样 (0.25)'), 'fill': RED},
        'b1-bar': {'width': RW * p_init, 'fill': BLUE}, 'b1-val': {'text': f'{p_init:.2f}', 'fill': BLUE},
        'b2-hdr': {'o': 1}, 'b2-tr': {'o': 1},
        'b2-bar': {'o': 1, 'width': 3.0, 'fill': YELLOW},
        'b2-val': {'o': 1, 'text': f'{ind_mass:.4f}', 'fill': YELLOW},
    })
    sc.change(
        bi(f'Now draw each pixel on its own at {p_init:.2f}. Each looks right alone, but a clean line almost never appears.',
           f'让每个像素各按 {p_init:.2f} 单独决定：单看都没错，完整的直线却几乎画不出来。'),
        s4,
    )

    # Step 5: Takeaway
    s5 = set_grid(lambda r, c: 1.0 if r == 0 else 0.0)
    s5.update({
        'g-sub': {'text': bi('Each pixel follows the last', '逐个参照前面的像素'), 'fill': TEAL},
        'b1-bar': {'width': RW * p_h2, 'fill': TEAL}, 'b1-val': {'text': f'{p_h2:.2f}', 'fill': TEAL},
        'b2-bar': {'width': RW, 'fill': TEAL}, 'b2-val': {'text': '1.00', 'fill': TEAL},
        'take-box': {'o': 1}, 'take-txt': {'o': 1},
    })
    sc.change(
        bi('In this small model, letting each pixel depend on the ones before gives a clean line every time.',
           '在这个小模型里，让每个像素参照前面的像素，每次都能画出干净的直线。'),
        s5,
    )

    return sc


dims = {'pixel-dependence-vs-independent-marginals': scene_pixel_dependence_vs_independent_marginals().write(OUT, 'pixel-dependence-vs-independent-marginals')}
print(json.dumps(dims))
