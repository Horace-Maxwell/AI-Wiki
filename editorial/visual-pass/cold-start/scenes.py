import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('cold-start')
d = ns['demo']()

groups = ['warm/warm', 'new-user/warm', 'warm/new-item', 'new-user/new-item']
id_err = [d['metrics']['id-only'][g]['rmse'] for g in groups]
hyb_err = [d['metrics']['hybrid'][g]['rmse'] for g in groups]
mis_err = [d['missing_user_metadata'][g]['rmse'] for g in groups]

OUT = R / 'public' / 'anim' / 'cold-start'
dims = {}


def scene_missing_metadata_shock():
    sc = Scene(bi('When new-user attributes vanish',
                  '新用户属性缺失时，哪两组误差反弹'), h=284)

    # Top mode banner
    sc.rect('mode-bg', 18, 12, 364, 30, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('mode-txt', 200, 32, bi('1. user and item IDs only (error)', '1. 只用用户和物品编号（误差）'),
            size=13, fill=YELLOW, weight=700, o=0)

    labels = [
        bi('warm / warm', '暖用户 / 暖物品'),
        bi('new user / warm', '新用户 / 暖物品'),
        bi('warm / new item', '暖用户 / 新物品'),
        bi('new / new', '新用户 / 新物品'),
    ]

    x0 = 148
    scale = 370.0  # 0.463 -> ~171 px (ends at 319, room for number)
    ys = [64, 112, 160, 208]
    bh = 28

    for i, (lbl, y) in enumerate(zip(labels, ys)):
        sc.text(f'lbl-{i}', x0 - 10, y + 19, lbl, size=13, fill=WHITE, anchor='end', o=0)
        w = max(4.0, id_err[i] * scale)
        sc.rect(f'bar-{i}', x0, y, w, bh, fill=BLUE, rx=4, o=0)
        sc.text(f'val-{i}', x0 + w + 8, y + 19, f'{id_err[i]:.2f}', size=13, fill=WHITE, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 248, 364, 28, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 267, bi('Missing new-user data hits only new-user groups',
                                 '新用户属性缺失只冲击新用户所在的两组'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Identity-only baseline
    s1 = {'mode-bg': {'o': 1, 'stroke': YELLOW}, 'mode-txt': {'o': 1}}
    for i in range(4):
        s1[f'lbl-{i}'] = {'o': 1}
        s1[f'bar-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'val-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Synthetic test. "Warm" means seen in training. Knowing only IDs, errors run from {id_err[3]:.2f} to {id_err[0]:.2f}.',
                 f'合成测试。“暖”表示训练时见过。只用编号时，各组误差在 {id_err[3]:.2f} 到 {id_err[0]:.2f} 之间。'), s1)

    # Step 2: Add attribute crosses -> all 4 bars shrink sharply
    s2 = {
        'mode-txt': {'text': bi('2. add user and item facts (error)', '2. 加入用户和物品属性（误差）'), 'fill': YELLOW},
    }
    for i in range(4):
        w = max(4.0, hyb_err[i] * scale)
        s2[f'bar-{i}'] = {'width': w, 'fill': YELLOW}
        s2[f'val-{i}'] = {'x': x0 + w + 8, 'text': f'{hyb_err[i]:.2f}', 'fill': YELLOW}
    sc.change(bi('Add facts about users and items, such as their traits: all four errors become very small here.',
                 '再告诉模型用户和物品的属性（特征），在这个例子里四组误差都变得很小。'), s2)

    # Step 3: Remove new-user attributes -> groups 1 & 3 spike back up!
    s3 = {
        'mode-bg': {'stroke': RED},
        'mode-txt': {'text': bi('3. new-user facts missing (error)', '3. 新用户属性丢失（误差）'), 'fill': YELLOW},
    }
    for i in range(4):
        w = max(4.0, mis_err[i] * scale)
        is_hit = i in (1, 3)
        s3[f'bar-{i}'] = {'width': w, 'fill': YELLOW if is_hit else TEAL}
        s3[f'val-{i}'] = {'x': x0 + w + 8, 'text': f'{mis_err[i]:.2f}' + (' ✗' if is_hit else ' ✓'),
                          'fill': YELLOW if is_hit else TEAL}
    sc.change(bi(f'Lose the new users\' facts and their two groups jump back, to {mis_err[1]:.2f} and {mis_err[3]:.2f}. Warm users do not change.',
                 f'拿掉新用户的属性，含新用户的两组误差回升到 {mis_err[1]:.2f} 和 {mis_err[3]:.2f}；暖用户两组不变。'), s3)

    # Step 4: Takeaway
    s4 = {
        'mode-bg': {'stroke': DIM}, 'mode-txt': {'fill': WHITE},
        'bar-1': {'fill': RED}, 'val-1': {'fill': RED},
        'bar-3': {'fill': RED}, 'val-3': {'fill': RED},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    }
    sc.change(bi('In this test, facts about a new user help only if you really have them when you recommend.',
                 '在这个小测试里，只有推荐时真的拿得到新用户的属性，它才帮得上忙。'), s4)

    return sc


dims['missing-metadata-shock'] = scene_missing_metadata_shock().write(OUT, 'missing-metadata-shock')
print(json.dumps(dims))
