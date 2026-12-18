import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('image-classification')
train_x, train_y = ns['stripes']([1, 2], seed=1)
val_x, val_y = ns['stripes']([1, 2], seed=2)
sh_x, sh_y = ns['stripes']([5, 6], seed=3)
model = ns['fit'](train_x, train_y)

acc_val = ns['measure'](val_y, ns['probabilities'](val_x, model))['accuracy'] * 100
acc_sh = ns['measure'](sh_y, ns['probabilities'](sh_x, model))['accuracy'] * 100
acc_rule = float((ns['orientation_rule'](sh_x) == sh_y).mean()) * 100

OUT = R / 'public' / 'anim' / 'image-classification'
dims = {}


def scene_pixel_weights_shift():
    sc = Scene(bi('Why pixel weights flip on a moved stripe',
                  '条纹移位后像素权重为何完全判反'), h=308)

    # Left: 8x8 pixel grid showing learned weight regions (rows 1-2 negative, cols 1-2 positive)
    gx, gy, cell = 32, 54, 18
    sc.text('glbl', gx + 4 * cell, 42, bi('8×8 pixel grid', '8×8 像素网格'), size=13, color=GREY, weight=700, o=0)
    sc.rect('grid-bg', gx, gy, 8 * cell, 8 * cell, fill='#172136', stroke=DIM, sw=1.4, rx=4, o=0)

    # Learned negative row band (rows 1,2) and positive col band (cols 1,2)
    sc.rect('w-row', gx, gy + cell, 8 * cell, 2 * cell, fill=RED, fill_opacity=0.35, rx=2, o=0)
    sc.rect('w-col', gx + cell, gy, 2 * cell, 8 * cell, fill=TEAL, fill_opacity=0.35, rx=2, o=0)

    # Moving horizontal stripe (starts at row 1, slides down to row 5!)
    sc.rect('stripe', gx + 2, gy + cell + 3, 8 * cell - 4, cell - 6, fill=BLUE, stroke=WHITE, sw=1.5, rx=3, o=0)

    # Right side: Accuracy comparison meters (same-pos val, shifted linear, shifted orientation rule)
    rx, rw = 210, 134
    sc.text('rlbl', rx + rw / 2, 42, bi('Accuracy', '准确率'), size=13, color=GREY, weight=700, o=0)

    rows = [
        ('m1', 72, bi('Linear (pos 1–2)', '线性（原位置）'), BLUE),
        ('m2', 124, bi('Linear (pos 5–6)', '线性（移位后）'), RED),
        ('m3', 176, bi('Local edge rule', '局部方向规则'), TEAL),
    ]
    for k, y, lbl, col in rows:
        sc.text(f'{k}-l', rx, y - 6, lbl, size=13, color=WHITE, anchor='start', o=0)
        sc.rect(f'{k}-bg', rx, y, rw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
        sc.rect(f'{k}-b', rx, y, 2, 16, fill=col, rx=4, o=0)
        sc.text(f'{k}-v', rx + rw + 6, y + 13, '', size=13, color=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 238, 364, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bt', 200, 238 + 21 + 5,
            bi('Fixed pixel weights memorize location, not orientation',
               '固定像素权重记住的是位置，不是真正的方向'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show learned pixel weights (rows 1-2 favor horizontal, cols 1-2 favor vertical)
    sc.change(bi('In this synthetic 8×8 task, linear training only sees stripes at positions 1–2, tying weights to those rows and columns.',
                 '在这个 8×8 合成任务里，线性模型只在位置 1–2 见过条纹，于是把权重死绑在这些行和列上。'), {
        'glbl': {'o': 1}, 'grid-bg': {'o': 1},
        'w-row': {'o': 1, 'fill': YELLOW}, 'w-col': {'o': 1, 'fill': TEAL},
        'rlbl': {'o': 1},
    })

    # Step 2: Familiar horizontal stripe at row 1 -> 100% validation accuracy
    sc.change(bi(f'At familiar row 1, a horizontal stripe lands on its trained row weights, reaching {acc_val:.0f}% validation accuracy.',
                 f'在熟悉位置第 1 行，横条纹正好落在训练过的行权重上，验证准确率达到 {acc_val:.0f}%。'), {
        'w-row': {'fill': RED},
        'stripe': {'o': 1, 'fill': YELLOW},
        'm1-l': {'o': 1}, 'm1-bg': {'o': 1},
        'm1-b': {'o': 1, 'width': acc_val / 100 * rw, 'fill': YELLOW},
        'm1-v': {'o': 1, 'text': f'{acc_val:.0f}%', 'fill': YELLOW},
    })

    # Step 3: Slide horizontal stripe down to row 5 -> hits only the vertical column weights -> 0% accuracy!
    sc.change(bi(f'Moving the stripe to row 5 misses the trained rows and crosses the vertical columns, flipping shifted accuracy to {acc_sh:.0f}%.',
                 f'把横条纹移到第 5 行后，它避开了训练行却穿过竖条纹列，移位测试准确率直接翻成 {acc_sh:.0f}%。'), {
        'm1-b': {'fill': BLUE}, 'm1-v': {'fill': BLUE},
        'stripe': {'y': gy + 5 * cell + 3, 'fill': YELLOW},
        'm2-l': {'o': 1}, 'm2-bg': {'o': 1},
        'm2-b': {'o': 1, 'width': 4, 'fill': YELLOW},
        'm2-v': {'o': 1, 'text': f'{acc_sh:.0f}%', 'fill': YELLOW},
    })

    # Step 4: Nonlearned local orientation rule stays at 100% on shifted stripes
    sc.change(bi(f'A simple rule comparing local horizontal and vertical pixel differences ignores position and scores {acc_rule:.0f}% on shifted stripes.',
                 f'改用比较局部水平与竖直像素差的方向规则，不受位置影响，移位测试保持 {acc_rule:.0f}% 准确率。'), {
        'stripe': {'fill': BLUE},
        'm2-b': {'fill': RED}, 'm2-v': {'fill': RED},
        'm3-l': {'o': 1}, 'm3-bg': {'o': 1},
        'm3-b': {'o': 1, 'width': acc_rule / 100 * rw, 'fill': YELLOW},
        'm3-v': {'o': 1, 'text': f'{acc_rule:.0f}%', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small experiment, 100% same-position validation never tests shift invariance; fixed pixel weights fail once objects move.',
                 '在这个小实验里，同位置 100% 验证无法检验平移不变性，物体一移位，固定像素权重就会失效。'), {
        'm3-b': {'fill': TEAL}, 'm3-v': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


name = 'pixel-weights-shift-failure'
dims[name] = scene_pixel_weights_shift().write(OUT, name)
print(json.dumps(dims))
