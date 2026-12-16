import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

img_a = [[1, 0, 0], [1, 0, 0], [1, 0, 0]]
img_b = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
n_bright = sum(sum(r) for r in img_a)
n_dark = 9 - n_bright
reg_a_side = 1
reg_b_side = 3
reg_b_diag = 1

OUT = R / 'public' / 'anim' / 'computer-vision-history'
dims = {}


def scene_representation_and_connectivity():
    sc = Scene(bi('What an image summary keeps or loses',
                  '图像表示保留什么、丢弃什么'), h=242)

    cell, step = 26, 30
    xa0, xb0, y0 = 38, 276, 46

    sc.text('hdr-a', xa0 + 43, 32, bi('Image A', '图像 A'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('hdr-b', xb0 + 43, 32, bi('Image B', '图像 B'), size=13, fill=WHITE, weight=700, o=0)

    for tag, x0, grid in (('a', xa0, img_a), ('b', xb0, img_b)):
        for r in range(3):
            for c in range(3):
                v = grid[r][c]
                sc.rect(f'{tag}-{r}-{c}', x0 + c * step, y0 + r * step, cell, cell,
                        fill=BLUE if v else '#152036', stroke=BLUE if v else DIM, sw=1.4, rx=3, o=0)

    # Center histogram (3 bright, 6 dark)
    yb = 116
    sc.line('hbase', 164, yb, 236, yb, stroke=GREY, width=1.3, o=0)
    sc.rect('hbar-1', 174, yb, 20, 0, fill=BLUE, rx=2, o=0)
    sc.rect('hbar-0', 206, yb, 20, 0, fill=DIM, stroke=GREY, sw=1.2, rx=2, o=0)
    sc.text('hlbl', 200, 136,
            bi(f'Both: {n_bright} bright, {n_dark} dark', f'同为：{n_bright} 亮，{n_dark} 暗'),
            size=13, fill=GREY, weight=700, o=0)

    # Connectivity links
    ax_c = xa0 + cell / 2
    sc.line('la-1', ax_c, y0 + cell / 2, ax_c, y0 + step + cell / 2, stroke=TEAL, width=4, o=0)
    sc.line('la-2', ax_c, y0 + step + cell / 2, ax_c, y0 + 2 * step + cell / 2, stroke=TEAL, width=4, o=0)

    sc.line('lb-1', xb0 + cell / 2, y0 + cell / 2, xb0 + step + cell / 2, y0 + step + cell / 2,
            stroke=PURPLE, width=3.2, dash='4 3', o=0)
    sc.line('lb-2', xb0 + step + cell / 2, y0 + step + cell / 2, xb0 + 2 * step + cell / 2, y0 + 2 * step + cell / 2,
            stroke=PURPLE, width=3.2, dash='4 3', o=0)

    sc.text('ra-side', xa0 + 43, 168,
            bi(f'Sides: {reg_a_side} region', f'共享边：{reg_a_side} 个区域'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('rb-side', xb0 + 43, 168,
            bi(f'Sides: {reg_b_side} regions', f'共享边：{reg_b_side} 个区域'),
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('rb-diag', xb0 + 43, 196,
            bi(f'Diagonals: {reg_b_diag} region', f'含对角：{reg_b_diag} 个区域'),
            size=13, fill=PURPLE, weight=700, o=0)

    # Step 1: Show two 3x3 binary images A and B
    s1 = {'hdr-a': {'o': 1}, 'hdr-b': {'o': 1}}
    for tag, grid in (('a', img_a), ('b', img_b)):
        for r in range(3):
            for c in range(3):
                v = grid[r][c]
                s1[f'{tag}-{r}-{c}'] = {'o': 1, 'fill': YELLOW if v else '#152036',
                                        'stroke': YELLOW if v else DIM}
    sc.change(bi(f'In this made-up example, two 3×3 images A and B each have {n_bright} bright pixels in different places.',
                 f'在这个虚构例子里，两幅 3×3 图像 A 和 B 各有 {n_bright} 个位置不同的亮像素。'), s1)

    # Step 2: Brightness histogram sees identical 3 bright, 6 dark
    s2 = {
        'hbase': {'o': 1},
        'hbar-1': {'o': 1, 'y': yb - n_bright * 10, 'height': n_bright * 10, 'fill': YELLOW},
        'hbar-0': {'o': 1, 'y': yb - n_dark * 10, 'height': n_dark * 10, 'stroke': YELLOW},
        'hlbl': {'o': 1, 'fill': YELLOW},
    }
    for tag, grid in (('a', img_a), ('b', img_b)):
        for r in range(3):
            for c in range(3):
                if grid[r][c]:
                    s2[f'{tag}-{r}-{c}'] = {'fill': BLUE, 'stroke': BLUE}
    sc.change(bi(f'Counting only bright and dark pixels gives {n_bright} bright and {n_dark} dark for both images, so the layout is lost.',
                 f'只数亮像素和暗像素，两幅图都是 {n_bright} 亮、{n_dark} 暗，位置排列就丢掉了。'), s2)

    # Step 3: Side-sharing connectivity -> A has 1 region, B has 3 regions
    sc.change(bi(f'Count groups of bright pixels touching side to side. A is {reg_a_side} group; B is {reg_b_side} separate ones.',
                 f'数一数边挨边相连的亮像素有几组：A 是 {reg_a_side} 组，B 是 {reg_b_side} 组，彼此分开。'), {
        'hbar-1': {'fill': BLUE},
        'hbar-0': {'stroke': GREY},
        'hlbl': {'fill': GREY},
        'la-1': {'o': 1, 'stroke': YELLOW},
        'la-2': {'o': 1, 'stroke': YELLOW},
        'ra-side': {'o': 1, 'fill': YELLOW},
        'rb-side': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Allowing diagonal contact merges B into 1 region
    sc.change(bi(f'If touching at a corner counts too, B becomes {reg_b_diag} group as well. The counting rule changes the answer.',
                 f'如果只在角上碰到也算相连，B 也变成 {reg_b_diag} 组。数法不同，答案就不同。'), {
        'la-1': {'stroke': TEAL},
        'la-2': {'stroke': TEAL},
        'ra-side': {'fill': TEAL},
        'rb-side': {'fill': BLUE},
        'lb-1': {'o': 1, 'stroke': YELLOW},
        'lb-2': {'o': 1, 'stroke': YELLOW},
        'rb-diag': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, what a summary keeps, and what we count as touching, decide which images can be told apart.',
                 '在这个小例子里，一种概括保留了什么，以及怎样算“相连”，决定了哪些图像能被区分开。'), {
        'lb-1': {'stroke': PURPLE},
        'lb-2': {'stroke': PURPLE},
        'rb-diag': {'fill': PURPLE},
    })

    return sc


dims['representation-and-connectivity'] = scene_representation_and_connectivity().write(
    OUT, 'representation-and-connectivity')
print(json.dumps(dims))
