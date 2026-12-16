import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Worked dependency / simultaneous-failure calculation from the article
n_apps = 3
p_fail = 0.1
pct_each = int(round(p_fail * 100))               # 10%
pct_indep = round((p_fail ** n_apps) * 100, 1)    # 0.1%
pct_corr = pct_each                               # 10%
ratio = int(round(pct_corr / pct_indep))          # 100
assert (pct_each, pct_indep, pct_corr, ratio) == (10, 0.1, 10, 100)

OUT = R / 'public' / 'anim' / 'foundation-models-history'
dims = {}


def scene_shared_base_correlated_risk():
    sc = Scene(bi('One shared base can link downstream failures',
                  '共享同一底座会放大同时失败的风险'), h=258)

    # Top shared base feeding 3 downstream applications
    sc.rect('base-box', 124, 14, 152, 32, fill='#172136', stroke=PURPLE, sw=1.8, rx=7, o=0)
    sc.text('base-txt', 200, 14 + 16 + 5,
            bi('shared base model', '同一预训练底座'), size=13, color=PURPLE, weight=700, o=0)

    app_xs = [24, 148, 272]
    app_w, app_y, app_h = 104, 82, 32
    app_names = [
        bi(f'sentiment {pct_each}%', f'情感 {pct_each}%'),
        bi(f'Q&A {pct_each}%', f'问答 {pct_each}%'),
        bi(f'search {pct_each}%', f'搜索 {pct_each}%'),
    ]
    for i, (ax_x, lbl) in enumerate(zip(app_xs, app_names)):
        cx = ax_x + app_w / 2
        sc.arrow(f'arr-{i}', 170 + i * 30, 48, cx, app_y - 4, color=GREY, width=1.8, o=0)
        sc.rect(f'app-{i}', ax_x, app_y, app_w, app_h, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
        sc.text(f'app-t-{i}', cx, app_y + 16 + 5, lbl, size=13, color=BLUE, weight=700, o=0)

    # Bottom comparison bars: probability all 3 fail together (0%..10% mapped to 172 px)
    bx, bw = 114, 172
    bh = 24
    w_indep = max(3.0, round(bw * (pct_indep / pct_corr), 2))

    sc.text('ind-lbl', bx - 8, 156 + 17, bi('independent', '假定独立'),
            size=13, color=GREY, anchor='end', weight=600, o=0)
    sc.rect('ind-bg', bx, 156, bw, bh, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('ind-bar', bx, 156, w_indep, bh, fill=TEAL, rx=2, o=0)
    sc.text('ind-val', bx + w_indep + 8, 156 + 17, f'{pct_indep}%',
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    sc.text('cor-lbl', bx - 8, 198 + 17, bi('correlated', '完全相关'),
            size=13, color=GREY, anchor='end', weight=600, o=0)
    sc.rect('cor-bg', bx, 198, bw, bh, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('cor-bar', bx, 198, 3, bh, fill=RED, rx=4, o=0)
    sc.text('cor-val', bx + bw + 8, 198 + 17,
            bi(f'{pct_corr}% ({ratio}×)', f'{pct_corr}%（{ratio}倍）'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Step 1: 3 downstream apps built on one shared base, each failing 10% on a query class
    s1 = {'base-box': {'o': 1}, 'base-txt': {'o': 1}}
    for i in range(n_apps):
        s1[f'arr-{i}'] = {'o': 1}
        s1[f'app-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'app-t-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Teaching example: {n_apps} apps are built from one shared base model. Each fails {pct_each}% of the time on one kind of question.',
                 f'教学例子：{n_apps} 个应用都建立在同一个底座模型上，各自遇到某类问题时有 {pct_each}% 的概率出错。'), s1)

    # Step 2: Under independence, simultaneous failure is 0.1^3 = 0.1%
    s2 = {f'app-{i}': {'stroke': BLUE} for i in range(n_apps)}
    s2.update({f'app-t-{i}': {'fill': BLUE} for i in range(n_apps)})
    s2.update({
        'ind-lbl': {'o': 1, 'fill': YELLOW},
        'ind-bg': {'o': 1},
        'ind-bar': {'o': 1, 'fill': YELLOW},
        'ind-val': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'If the failures were independent, one app failing says nothing about the others. Then all {n_apps} fail together only {pct_indep}% of the time.',
                 f'如果出错互相独立，一个应用出错并不影响其他应用，那么 {n_apps} 个同时出错的概率只有 {pct_indep}%。'), s2)

    # Step 3: Under perfect correlation from a shared upstream flaw, simultaneous failure is 10% (100x!)
    s3 = {
        'ind-lbl': {'fill': GREY}, 'ind-bar': {'fill': TEAL}, 'ind-val': {'fill': TEAL},
        'base-box': {'stroke': YELLOW}, 'base-txt': {'fill': YELLOW},
        'cor-lbl': {'o': 1, 'fill': YELLOW}, 'cor-bg': {'o': 1},
        'cor-bar': {'o': 1, 'width': bw, 'fill': YELLOW},
        'cor-val': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_apps):
        s3[f'arr-{i}'] = {'stroke': YELLOW}
    sc.change(bi(f'If one flaw in the shared base made them always fail together, all {n_apps} would fail {pct_corr}% of the time: {ratio} times more.',
                 f'如果底座里的同一个缺陷让它们总是一起出错，{n_apps} 个同时出错的概率就是 {pct_corr}%，高出 {ratio} 倍。'), s3)

    # Step 4: Qualification — neither extreme is automatic; tests must check actual correlation
    s4 = {
        'cor-lbl': {'fill': GREY}, 'cor-bar': {'fill': RED}, 'cor-val': {'fill': RED},
        'base-box': {'stroke': YELLOW},
        'base-txt': {'text': bi('test shared risks ✓', '需实测共同风险 ✓'), 'fill': YELLOW},
    }
    for i in range(n_apps):
        s4[f'arr-{i}'] = {'stroke': GREY}
    sc.change(bi(f'Neither extreme is automatic. A shared base does not force {pct_corr}%, and different product names do not guarantee {pct_indep}%.',
                 f'两种极端都不会自动成立。共用底座不一定就是 {pct_corr}%，产品名称不同也不保证是 {pct_indep}%。'), s4)

    # Step 5: Final takeaway frame
    sc.step(bi('In this teaching calculation, apps on one shared base may fail together, so test for that instead of assuming independence.',
               '在这个教学计算里，共用底座的应用可能一起出错，所以要专门测试共同的失败，不能默认它们互不相关。'),
            base__box={'stroke': PURPLE},
            base__txt={'text': bi('shared base model', '同一预训练底座'), 'fill': PURPLE})

    return sc


dims['shared-base-correlated-risk'] = scene_shared_base_correlated_risk().write(
    OUT, 'shared-base-correlated-risk')
print(json.dumps(dims))
