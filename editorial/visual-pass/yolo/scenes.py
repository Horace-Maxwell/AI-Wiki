import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('yolo')
decode = ns['decode']
assign = ns['assign']
objective = ns['objective']
linear_head = ns['linear_head']

p = ns['p']
plan = ns['plan']
val_before = round(float(ns['value']), 2)
val_after = round(float(objective(ns['next_p'], plan)[0]), 3)
scores_c0 = np.round(decode(p)[1][0, 0, :, 0], 2).tolist()
winner = plan[0][2]

assert winner == 0 and val_before == 0.19 and val_after == 0.125 and scores_c0 == [0.56, 0.16]
conf_win, conf_other = 0.7, 0.2
cls_pref = 0.8

OUT = R / 'public' / 'anim' / 'yolo'
dims = {}


def scene_grid_responsibility_and_scores():
    sc = Scene(bi('Grid cell responsibility and shared classes',
                  '中心格承担责任与同格共享类别'), h=246)

    # Left: 3x3 image grid illustrating an object spanning cells whose CENTER picks the middle cell
    gx0, gy0, cs = 22, 42, 44
    for r in range(3):
        for c in range(3):
            is_mid = (r == 1 and c == 1)
            sc.rect(f'g-{r}{c}', gx0 + c * cs, gy0 + r * cs, cs, cs,
                    fill='#1b2e4b' if is_mid else '#131c2e',
                    stroke=BLUE if is_mid else DIM, sw=1.4 if is_mid else 1.0, rx=2, o=0)

    # True object spanning across cells, with center dot inside (1, 1)
    sc.rect('gt-b', gx0 + 18, gy0 + 36, 96, 60, fill='none', stroke=TEAL, sw=1.8, dash='4 3', rx=4, o=0)
    sc.circle('gt-c', gx0 + 66, gy0 + 66, 4.8, fill=YELLOW, o=0)

    # Two candidate predictor boxes from center cell: Box 0 (matches well, conf 0.7) and Box 1 (small/off, conf 0.2)
    sc.rect('b0', gx0 + 20, gy0 + 38, 92, 56, fill='none', stroke=TEAL, sw=2.2, rx=4, o=0)
    sc.rect('b1', gx0 + 52, gy0 + 48, 34, 46, fill='none', stroke=RED, sw=1.8, rx=3, o=0)

    # Right: Cell output breakdown (2 box confidences * 1 shared class vector = coupled scores)
    sc.rect('card', 176, 36, 206, 144, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('c-hd', 279, 58, bi('center cell outputs', '中心格子的预测槽'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('c-r1', 279, 90, bi(f'✓ box 1 conf = {conf_win}', f'✓ 负责框 1 置信 = {conf_win}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('c-r2', 279, 118, bi(f'✗ box 2 conf = {conf_other} (no-obj)', f'✗ 非负责框 2 置信 = {conf_other}'),
            size=13, color=RED, weight=600, o=0)
    sc.text('c-r3', 279, 148, bi(f'shared class {cls_pref} → {scores_c0[0]}, {scores_c0[1]}',
                                 f'乘共享类别 {cls_pref} → {scores_c0[0]}, {scores_c0[1]}'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom loss update banner
    sc.rect('ban', 18, 198, 364, 34, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('ban-t', 200, 198 + 17 + 5,
            bi(f'1 update step lowers cell loss: {val_before} → {val_after}',
               f'1 步梯度更新将格子总损失从 {val_before} 降至 {val_after}'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Object spans multiple cells, but the cell containing its center takes responsibility
    s1 = {'gt-b': {'o': 1, 'stroke': YELLOW}, 'gt-c': {'o': 1, 'fill': YELLOW}}
    for r in range(3):
        for c in range(3):
            is_mid = (r == 1 and c == 1)
            s1[f'g-{r}{c}'] = {'o': 1, 'stroke': YELLOW if is_mid else DIM}
    sc.change(bi('In this hand-made example, an object may cross several grid cells, yet only the cell holding its center is responsible.',
                 '在这个手工设定的例子里，一个物体可能横跨多个格子，但只有包含其中心点的那个格子承担预测责任。'), s1)

    # Step 2: Among the 2 predictors in that cell, the higher-IoU box wins responsibility
    sc.change(bi(f'That center cell predicts 2 boxes: box 1 overlaps better and wins responsibility (confidence {conf_win}).',
                 f'该中心格预测 2 个候选框：框 1 重叠更高，赢得训练责任（当前置信值 {conf_win}）。'), {
        'gt-b': {'stroke': TEAL}, 'gt-c': {'fill': TEAL}, 'g-11': {'stroke': BLUE},
        'b0': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'c-hd': {'o': 1},
        'c-r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Non-responsible box in the SAME occupied cell still gets the no-object penalty!
    sc.change(bi(f'Box 2 sits in the same occupied cell, yet gets penalized toward 0 confidence from {conf_other}.',
                 f'框 2 虽在同一个有物体的格子里，因未承担责任，置信值 {conf_other} 仍受“无物体”惩罚压向 0。'), {
        'b0': {'stroke': TEAL}, 'c-r1': {'fill': TEAL},
        'b1': {'o': 1, 'stroke': YELLOW},
        'c-r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Both boxes multiply the ONE shared class vector (0.7*0.8=0.56, 0.2*0.8=0.16)
    sc.change(bi(f'Both boxes multiply the cell’s 1 shared class score {cls_pref}, giving {scores_c0[0]} and {scores_c0[1]}.',
                 f'同格两框共用同 1 组类别值 {cls_pref}，相乘得分数 {scores_c0[0]} 与 {scores_c0[1]}，无法各自选不同类别。'), {
        'b1': {'stroke': RED}, 'c-r2': {'fill': RED},
        'c-r3': {'o': 1, 'fill': YELLOW},
        'ban': {'o': 1, 'stroke': YELLOW}, 'ban-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('The original YOLO shares one class vector per cell; YOLOv2 predicts classes for each anchor instead.',
                 '初版 YOLO 每个格子只有一组共享的类别值；YOLOv2 改为每个锚框各自预测类别。'), {
        'c-r3': {'fill': PURPLE},
        'ban': {'stroke': TEAL, 'fill': '#142c2e'},
        'ban-t': {'fill': TEAL},
    })

    return sc


dims['grid-responsibility-and-scores'] = scene_grid_responsibility_and_scores().write(OUT, 'grid-responsibility-and-scores')
print(json.dumps(dims))
