import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

n_all = 2 * 2 * 2
n_rule = 6
n_circles = 2
n_exhib = 2

OUT = R / 'public' / 'anim' / 'ai-art-history'
dims = {}


def scene_rules_sampling_and_selection():
    sc = Scene(bi('Rules, machine choices, and curation',
                  '绘图规则、采样与人工筛选'), h=256)

    # 2 rows (red, blue) x 4 cols (circle-L, circle-R, square-L, square-R)
    cw, ch = 72, 42
    xs = [24 + c * 92 for c in range(4)]
    ys = [46, 102]
    colors = [RED, BLUE]

    sc.text('status', 200, 28,
            bi(f'All combinations: {n_all} instructions', f'全部组合：{n_all} 条绘图指令'),
            size=13, fill=WHITE, weight=700, o=0)

    for r in range(2):
        col = colors[r]
        for c in range(4):
            x, y = xs[c], ys[r]
            cid = f'c-{r}-{c}'
            sc.rect(cid, x, y, cw, ch, fill='#162238', stroke=GREY, sw=1.5, rx=5, o=0)
            sx = x + (21 if c in (0, 2) else 51)
            sy = y + ch / 2
            if c in (0, 1):
                sc.circle(f's-{r}-{c}', sx, sy, 9, fill=col, o=0)
            else:
                sc.rect(f's-{r}-{c}', sx - 9, sy - 9, 18, 18, fill=col, rx=2, o=0)

        # Cross-out X for col 1 (circle on right)
        x1, y1 = xs[1], ys[r]
        sc.line(f'x1-{r}', x1 + 8, y1 + 7, x1 + cw - 8, y1 + ch - 7, stroke=RED, width=2.2, o=0)
        sc.line(f'x2-{r}', x1 + cw - 8, y1 + 7, x1 + 8, y1 + ch - 7, stroke=RED, width=2.2, o=0)

    sc.text('cut-lbl', xs[1] + cw / 2, 162,
            bi('Circle-right cut ✗', '右侧圆形被删 ✗'),
            size=13, fill=RED, weight=700, o=0)

    # Gallery / exhibition wall at bottom
    sc.rect('gal', 24, 182, 352, 54, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)
    sc.text('gal-lbl', 40, 214,
            bi(f'Exhibited ({n_exhib} chosen ✓):', f'参展作品（人工选 {n_exhib} 幅 ✓）：'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    for r in range(2):
        gx = 214 + r * 78
        sc.rect(f'ec-{r}', xs[0], ys[r], 64, 36, fill='#162238', stroke=TEAL, sw=1.6, rx=5, o=0)
        sc.circle(f'es-{r}', xs[0] + 19, ys[r] + 18, 8, fill=colors[r], o=0)

    # Step 1: 8 possible instructions
    s1 = {'status': {'o': 1, 'fill': YELLOW}}
    for r in range(2):
        for c in range(4):
            s1[f'c-{r}-{c}'] = {'o': 1, 'stroke': YELLOW}
            s1[f's-{r}-{c}'] = {'o': 1}
    sc.change(bi(f'In this made-up example, 2 colours, 2 shapes, and 2 sides create {n_all} drawing instructions.',
                 f'在这个虚构例子里，2 种颜色、2 种形状与 2 个位置共组成 {n_all} 条绘图指令。'), s1)

    # Step 2: Rule forbids circles on the right -> 6 remain
    s2 = {
        'status': {'text': bi(f'Rule keeps {n_rule} of {n_all}', f'规则保留 {n_all} 条中的 {n_rule} 条'), 'fill': YELLOW},
        'cut-lbl': {'o': 1, 'fill': YELLOW},
    }
    for r in range(2):
        for c in range(4):
            s2[f'c-{r}-{c}'] = {'stroke': GREY, 'o': 0.3 if c == 1 else 1}
            if c == 1:
                s2[f's-{r}-{c}'] = {'o': 0.3}
        s2[f'x1-{r}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'x2-{r}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'A rule keeps circles on the left only, crossing out 2 options and leaving {n_rule}.',
                 f'加上“圆只能在左边”的规则后，删去 2 种右侧圆形，剩下 {n_rule} 条指令。'), s2)

    # Step 3: Uniform chance of a circle among the 6 valid options is 2/6
    s3 = {
        'status': {'text': bi(f'Allowed: {n_circles}/{n_rule} are circles', f'合法指令中：圆占 {n_circles}/{n_rule}'),
                   'fill': YELLOW},
        'cut-lbl': {'fill': RED},
    }
    for r in range(2):
        s3[f'x1-{r}'] = {'stroke': RED}
        s3[f'x2-{r}'] = {'stroke': RED}
        s3[f'c-{r}-0'] = {'stroke': YELLOW}
    sc.change(bi(f'If the machine picked one of the {n_rule} allowed instructions at random, only {n_circles} of them are circles. The other 4 are squares.',
                 f'如果机器从 {n_rule} 条合法指令里随机挑一条，只有 {n_circles} 条是圆，另外 4 条是方。'), s3)

    # Step 4: Artist curates 2 works (both circles) onto the exhibition wall
    s4 = {
        'status': {'fill': WHITE},
        'gal': {'o': 1, 'stroke': YELLOW},
        'gal-lbl': {'o': 1, 'fill': YELLOW},
    }
    for r in range(2):
        s4[f'c-{r}-0'] = {'stroke': GREY}
        gx = 218 + r * 76
        s4[f'ec-{r}'] = {'o': 1, 'x': gx, 'y': 191, 'stroke': YELLOW}
        s4[f'es-{r}'] = {'o': 1, 'cx': gx + 19, 'cy': 209}
    sc.change(bi(f'The artist then picks both circle pictures ({n_exhib} works) to show. Viewers see only circles, though squares were more common.',
                 f'艺术家再挑出两幅圆形作品（共 {n_exhib} 幅）展出。观众只看到圆，虽然方形其实更常见。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this small example, the rule, the machine drawing and the person choosing are three separate acts. Nothing learns from old pictures.',
                 '在这个小例子里，定规则、机器作画和人来挑选是三个不同的环节，没有哪一步从旧画中学习。'), {
        'gal': {'stroke': TEAL},
        'gal-lbl': {'fill': TEAL},
        'ec-0': {'stroke': TEAL},
        'ec-1': {'stroke': TEAL},
    })

    return sc


dims['rules-sampling-and-selection'] = scene_rules_sampling_and_selection().write(
    OUT, 'rules-sampling-and-selection')
print(json.dumps(dims))
