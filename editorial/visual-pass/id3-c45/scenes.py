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
    sc = Scene(bi('Information gain vs gated gain ratio',
                  '信息增益与带门槛增益率的候选审计'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.6, 2.6), ylim=(0.0, 1.16),
              xticks=[], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('candidate feature', '候选特征'),
              ylabel=bi('score', '评分'), shown=False)

    order = [('serial', bi('serial', 'serial 列')), ('signal', bi('signal', 'signal 列')), ('rare', bi('rare', 'rare 列'))]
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
    sc.text('avg-t', ax.X(2.52), ya - 8, bi(f'avg = {avg1:.3f}', f'均增益 {avg1:.3f}'),
            size=13, color=RED, weight=700, anchor='end', o=0)

    # Legend with anchor='start'
    sc.rect('lg1', 96, 41, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 111, 50, bi('gain (bits)', '信息增益'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 206, 41, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 221, 50, bi('gain ratio', '增益率'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'Gain picks {res["id3_gain"]}; gated ratio picks {res["gated_ratio"]}',
               '增益选 serial；带门槛增益率选 signal'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Quinlan’s rule filters gain ≥ avg before maximizing ratio',
               'Quinlan 规则先筛增益 ≥ 平均值，再最大化增益率'),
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
    sc.change(bi(f'Parent entropy is {res["entropy"]:.0f} bit: serial gets gain {by_name["serial"]["gain"]:.3f} (20 pure leaves), beating signal ({by_name["signal"]["gain"]:.3f}) and rare ({by_name["rare"]["gain"]:.3f}).',
                 f'父节点熵为 {res["entropy"]:.0f} 比特：serial 增益达 {by_name["serial"]["gain"]:.3f}（20 个纯叶），高于 signal（{by_name["signal"]["gain"]:.3f}）与 rare（{by_name["rare"]["gain"]:.3f}）。'), s1)

    # Step 2: Average-gain gate excludes rare
    sc.change(bi(f'The average gain across the 3 candidates is {avg1:.3f}: serial and signal pass the gate, while rare ({by_name["rare"]["gain"]:.3f}) is excluded.',
                 f'三个候选的平均增益为 {avg1:.3f}：serial 与 signal 通过门槛，rare（{by_name["rare"]["gain"]:.3f}）被排除。'), {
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
    sc.change(bi(f'Dividing by split info drops serial to {by_name["serial"]["ratio"]:.3f} (log₂20 bits spent); among eligible tests, signal wins at {by_name["signal"]["ratio"]:.3f}.',
                 f'除以分裂信息后 serial 降至 {by_name["serial"]["ratio"]:.3f}（耗费 log₂20 比特）；合格候选中 signal 以 {by_name["signal"]["ratio"]:.3f} 胜出。'), s3)

    # Step 4: Takeaway
    sc.change(bi('“C4.5 divides gain by another entropy” omits the average-gain filter; both the denominator and the gate shape the choice.',
                 '“C4.5 把增益除以另一个熵”漏掉了平均增益门槛；分母与筛选步骤共同决定结果。'), {
        'br-0': {'stroke': TEAL}, 'lr-0': {'fill': TEAL},
        'br-1': {'stroke': TEAL}, 'lr-1': {'fill': TEAL},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_candidate_family_flips_gate():
    sc = Scene(bi('How candidate rules change the gated winner',
                  '候选族与最小分支规则如何改变胜者'), h=308)

    rows = [
        ('wr', 48, bi('weak vs rare', 'weak 对 rare'),
         bi(f'avg {avg2:.3f}', f'均值 {avg2:.3f}'),
         bi(f'raw {contrast["raw_ratio"]} → gated {contrast["gated_ratio"]}',
            f'无门槛 {contrast["raw_ratio"]} → 筛选 {contrast["gated_ratio"]}'),
         TEAL),
        ('nr', 104, bi('drop rare', '删去 rare'),
         bi(f'avg {avg3:.3f}', f'均值 {avg3:.3f}'),
         bi(f'only {no_rare["gated_ratio"]} passes',
            f'仅 {no_rare["gated_ratio"]} 通过'),
         RED),
        ('m2', 160, bi('min_branch=2', 'min_branch=2'),
         bi('≥2 of size≥2', '≥2 分支≥2 例'),
         bi(f'eligible: {min2["eligible"][0]}',
            f'仅 {min2["eligible"][0]} 合格'),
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
            bi('Gated gain ratio does not always defeat identifiers',
               '带平均增益门槛的增益率，并非总能击败标识符'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 268,
            bi('Training-score audits only; no held-out accuracy check',
               '仅为训练评分审计演示，不是留出集准确率测量'),
            size=13, color=GREY, o=0)

    def show_row(key, col, hl=True):
        st = YELLOW if hl else col
        return {
            f'box-{key}': {'o': 1, 'stroke': YELLOW if hl else DIM},
            f't-{key}': {'o': 1, 'fill': st},
            f'c1-{key}': {'o': 1},
            f'c2-{key}': {'o': 1, 'fill': st},
        }

    sc.change(bi(f'Comparing weak (gain/ratio {c_by_name["weak"]["gain"]:.3f}) vs rare (gain {c_by_name["rare"]["gain"]:.3f}, ratio {c_by_name["rare"]["ratio"]:.3f}): raw ratio picks rare, but gate ({avg2:.3f}) picks weak.',
                 f'weak（增益/率 {c_by_name["weak"]["gain"]:.3f}）对 rare（增益 {c_by_name["rare"]["gain"]:.3f}、率 {c_by_name["rare"]["ratio"]:.3f}）：无门槛选 rare，均增益 {avg2:.3f} 门槛改选 weak。'),
              show_row('wr', TEAL, hl=True))

    s2 = show_row('wr', TEAL, hl=False)
    s2.update(show_row('nr', RED, hl=True))
    sc.change(bi(f'Dropping rare from the 3-feature set raises average gain to {avg3:.3f}, excluding signal ({by_name["signal"]["gain"]:.3f}): now {no_rare["gated_ratio"]} wins.',
                 f'从原三特征删去 rare 后，平均增益升至 {avg3:.3f}，排除 signal（{by_name["signal"]["gain"]:.3f}），反而是 {no_rare["gated_ratio"]} 胜出。'), s2)

    s3 = show_row('nr', RED, hl=False)
    s3.update(show_row('m2', BLUE, hl=True))
    sc.change(bi(f'Requiring min_branch = 2 (at least two branches of size ≥ 2) disqualifies serial and rare before scoring, leaving only {min2["eligible"][0]}.',
                 f'设置 min_branch = 2（至少两个分支含 ≥2 样本）后，serial 与 rare 均不合格，仅剩 {min2["eligible"][0]}。'), s3)

    s4 = show_row('m2', BLUE, hl=False)
    s4.update({'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1}})
    sc.change(bi('Changing the candidate family moves the gate; these are training-score demonstrations, not held-out accuracy measurements.',
                 '候选族变化会移动门槛；这些都是训练评分演示，不是留出集准确率测量。'), s4)

    return sc


for name, fn in [('gain-vs-gated-ratio-audit', scene_gain_vs_gated_ratio_audit),
                 ('candidate-family-flips-gate', scene_candidate_family_flips_gate)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
