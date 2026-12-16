import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('id3-c45')
audit = ns['audit']

labels = ('ok',) * 10 + ('fault',) * 10
columns = (
    ('serial', tuple('unit-' + str(i) for i in range(20))),
    ('signal', tuple('low' if i < 9 or i == 10 else 'high' for i in range(20))),
    ('rare', tuple('flag' if i == 0 else 'ordinary' for i in range(20))),
)
res = audit(columns, labels)
by_name = {s['name']: s for s in res['scores']}
avg1 = res['average_gain']

weak = ('weak', tuple('low' if i < 7 or 10 <= i < 13 else 'high' for i in range(20)))
contrast = audit((weak, columns[2]), labels)
c_by_name = {s['name']: s for s in contrast['scores']}
avg2 = contrast['average_gain']

no_rare = audit(columns[:2], labels)
avg3 = no_rare['average_gain']
min2 = audit(columns, labels, min_branch=2)

OUT = R / 'public' / 'anim' / 'id3-c45'
dims = {}


def scene_gain_vs_gated_ratio_audit():
    sc = Scene(bi('How a two-step rule stops a unique-ID split',
                  '两步筛选如何拦住按唯一编号切分'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.6, 2.6), ylim=(0.0, 1.16),
              xticks=[], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('candidate feature', '候选特征'),
              ylabel=bi('score', '评分'), shown=False)

    order = [('serial', bi('serial ID', '唯一编号')),
             ('signal', bi('sensor', '传感器')),
             ('rare', bi('1-item flag', '孤例标记'))]
    for i, (name, lbl) in enumerate(order):
        s = by_name[name]
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)

        yg = ax.Y(s['gain'])
        sc.rect(f'bg-{i}', cx - 30, yg, 20, ax.Y(0) - yg,
                fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'lg-{i}', cx - 20, yg - 6, f'{s["gain"]:.3f}', size=13, color=BLUE, weight=700, o=0)

        yr = ax.Y(s['ratio'])
        sc.rect(f'br-{i}', cx + 10, yr, 20, ax.Y(0) - yr,
                fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'lr-{i}', cx + 20, yr - 6, f'{s["ratio"]:.3f}', size=13, color=TEAL, weight=700, o=0)

    # Average gain gate line
    ya = ax.Y(avg1)
    sc.line('avg-l', ax.X(-0.55), ya, ax.X(2.55), ya, color=RED, sw=1.6, dash='5 3', o=0)
    sc.text('avg-t', ax.X(2.52), ya - 8, bi(f'avg = {avg1:.3f}', f'均值 {avg1:.3f}'),
            size=13, color=RED, weight=700, anchor='end', o=0)

    # Legend with anchor='start'
    sc.rect('lg1', 88, 41, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 103, 50, bi('raw gain', '信息增益'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 198, 41, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 213, 50, bi('gain ratio', '增益率'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi('Raw gain picks the ID; two-step rule picks sensor',
               '单看增益选唯一编号；两步规则选出传感器'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Keep above-average gain first, then compare gain ratio',
               '先留住增益不低于平均值的特征，再比较增益率'),
            size=13, color=GREY, o=0)

    # Step 1: Information gain bars -> serial wins 1.000
    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bg-{i}'] = {'o': 1}
        s1[f'lg-{i}'] = {'o': 1}
    s1['bg-0'] = {'o': 1, 'stroke': YELLOW}
    s1['lg-0'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this made-up 20-device table, splitting by unique serial ID makes pure 1-item groups (gain {by_name["serial"]["gain"]:.3f}), beating the sensor ({by_name["signal"]["gain"]:.3f}).',
                 f'在这个 20 台设备的虚构表里，按唯一编号切分每组仅 1 台（增益 {by_name["serial"]["gain"]:.3f}），压过传感器（{by_name["signal"]["gain"]:.3f}）。'), s1)

    # Step 2: Average-gain gate excludes rare
    sc.change(bi(f'Step one filters out below-average gain (under {avg1:.3f}): the 1-item flag ({by_name["rare"]["gain"]:.3f}) drops out, while ID and sensor stay.',
                 f'第一步先淘汰低于平均增益（{avg1:.3f}）的候选：孤例标记（{by_name["rare"]["gain"]:.3f}）出局，编号与传感器过关。'), {
        'bg-0': {'stroke': BLUE}, 'lg-0': {'fill': BLUE},
        'bg-2': {'stroke': YELLOW}, 'lg-2': {'fill': YELLOW},
        'avg-l': {'o': 1, 'stroke': YELLOW}, 'avg-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Gain ratio among eligible candidates picks signal
    s3 = {'bg-2': {'stroke': BLUE}, 'lg-2': {'fill': BLUE},
          'avg-l': {'stroke': RED}, 'avg-t': {'fill': RED},
          'lg2': {'o': 1}, 'lg2t': {'o': 1}}
    for i in range(3):
        s3[f'br-{i}'] = {'o': 1}
        s3[f'lr-{i}'] = {'o': 1}
    s3['br-0'] = {'o': 1, 'stroke': YELLOW}
    s3['lr-0'] = {'o': 1, 'fill': YELLOW}
    s3['br-1'] = {'o': 1, 'stroke': YELLOW}
    s3['lr-1'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Step two divides gain by split complexity (gain ratio), penalizing 20 tiny branches: ID drops to {by_name["serial"]["ratio"]:.3f}, so sensor ({by_name["signal"]["ratio"]:.3f}) wins.',
                 f'第二步除以分支复杂度（增益率）会惩罚 20 个碎分支：编号跌至 {by_name["serial"]["ratio"]:.3f}，传感器以 {by_name["signal"]["ratio"]:.3f} 胜出。'), s3)

    # Step 4: Takeaway
    sc.change(bi('In this small example, dividing by split cost lets the sensor beat the serial ID; the average filter only drops the 1-item flag.',
                 '在这个小例子里，除以分支代价让传感器胜过唯一编号；平均增益门槛只是淘汰了孤例标记。'), {
        'br-0': {'stroke': TEAL}, 'lr-0': {'fill': TEAL},
        'br-1': {'stroke': TEAL}, 'lr-1': {'fill': TEAL},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_candidate_family_flips_gate():
    sc = Scene(bi('Changing candidate rules changes the winner',
                  '增删候选特征会改变最终胜出者'), h=308)

    rows = [
        ('wr', 48, bi('weak vs flag', '弱传感对孤例'),
         bi(f'avg {avg2:.3f}', f'均值 {avg2:.3f}'),
         bi('filter picks weak', '过门槛后选弱传感'),
         TEAL),
        ('nr', 104, bi('drop flag', '删去孤例标记'),
         bi(f'avg {avg3:.3f}', f'均值 {avg3:.3f}'),
         bi('only ID passes', '仅唯一编号过门槛'),
         RED),
        ('m2', 160, bi('2+ per branch', '两支各 ≥ 2 例'),
         bi('size rule', '分支人数门槛'),
         bi('only sensor left', '仅传感器合格'),
         BLUE),
    ]

    for key, y0, tag, c1, c2, col in rows:
        cy = y0 + 23
        sc.rect(f'box-{key}', 16, y0, 368, 46, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
        sc.text(f't-{key}', 74, cy + 5, tag, size=13, color=col, weight=700, o=0)
        sc.text(f'c1-{key}', 176, cy + 5, c1, size=13, color=WHITE, weight=700, o=0)
        sc.text(f'c2-{key}', 302, cy + 5, c2, size=13, color=col, weight=700, o=0)

    sc.rect('bar', 16, 224, 368, 56, fill='#172136', stroke=YELLOW, sw=1.3, rx=8, o=0)
    sc.text('bt1', 200, 246,
            bi('The average filter does not always block unique IDs',
               '平均增益门槛并非总能拦住唯一编号'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 268,
            bi('Training-split scores only, not new-device accuracy',
               '这里只比较训练切分得分，不代表新设备准确率'),
            size=13, color=GREY, o=0)

    def show_row(key, col, hl=True):
        st = YELLOW if hl else col
        return {
            f'box-{key}': {'o': 1, 'stroke': YELLOW if hl else DIM},
            f't-{key}': {'o': 1, 'fill': st},
            f'c1-{key}': {'o': 1},
            f'c2-{key}': {'o': 1, 'fill': st},
        }

    sc.change(bi(f'In a made-up pair, the 1-item flag beats a weak sensor on raw ratio ({c_by_name["rare"]["ratio"]:.3f} vs. {c_by_name["weak"]["ratio"]:.3f}), yet the {avg2:.3f} average filter picks weak.',
                 f'在虚构双特征对比中，孤例标记的增益率高于弱传感器（{c_by_name["rare"]["ratio"]:.3f} 对 {c_by_name["weak"]["ratio"]:.3f}），但 {avg2:.3f} 均值门槛会改选弱传感器。'),
              show_row('wr', TEAL, hl=True))

    s2 = show_row('wr', TEAL, hl=False)
    s2.update(show_row('nr', RED, hl=True))
    sc.change(bi(f'Dropping the flag from our 3-feature list raises average gain to {avg3:.3f}, shutting out the sensor ({by_name["signal"]["gain"]:.3f}) so serial ID wins.',
                 f'若从原三特征里删去孤例标记，平均增益升至 {avg3:.3f}，反而把传感器（{by_name["signal"]["gain"]:.3f}）挡在门外，让唯一编号胜出。'), s2)

    s3 = show_row('nr', RED, hl=False)
    s3.update(show_row('m2', BLUE, hl=True))
    sc.change(bi('Requiring at least 2 branches with 2 or more devices disqualifies both the serial ID and the 1-item flag, leaving only the sensor.',
                 '若规定至少两个分支各有 2 台以上设备，唯一编号与孤例标记在评分前就失去资格，只剩传感器。'), s3)

    s4 = show_row('m2', BLUE, hl=False)
    s4.update({'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1}})
    sc.change(bi('In this small example, which features enter the list moves the cutoff; these are training split scores, not accuracy on new devices.',
                 '在这个小例子里，候选名单一变门槛就跟着变；这些只是训练集切分评分，不代表新设备上的准确率。'), s4)

    return sc


for name, fn in [('gain-vs-gated-ratio-audit', scene_gain_vs_gated_ratio_audit),
                 ('candidate-family-flips-gate', scene_candidate_family_flips_gate)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
