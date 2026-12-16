import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('unsupervised-learning')
PATTERNS = ns['PATTERNS']
posterior = ns['posterior']
fit_candidates = ns['fit_candidates']
demo_candidates = ns['demo_candidates']

candidates = demo_candidates()
table = ((0, 0, 3), (0, 1, 1), (1, 0, 1), (1, 1, 3))
report = fit_candidates(table, candidates)

cand_map = dict(candidates)
post_A = tuple(posterior(cand_map['A-groups'], p)[1] for p in PATTERNS)      # (0, 0, 1, 1)
post_B = tuple(posterior(cand_map['B-groups'], p)[1] for p in PATTERNS)      # (0, 1, 0, 1)
post_S = tuple(posterior(cand_map['soft-groups'], p)[1] for p in PATTERNS)   # (1/36, 7/12, 5/12, 35/36)

rep_mix = report['reports'][0]
rep_ind = report['reports'][3]
mix_mass = rep_mix['mass']                                                    # (3/8, 1/8, 1/8, 3/8)
ind_mass = rep_ind['mass']                                                    # (1/4, 1/4, 1/4, 1/4)
lr_ratio = rep_mix['likelihood'] / rep_ind['likelihood']                      # 729/256
n_obs = report['n']                                                           # 8
n_win = len(report['winners'])                                                # 3

OUT = R / 'public' / 'anim' / 'unsupervised-learning'
dims = {}


def scene_nonidentifiable_hidden_posteriors():
    sc = Scene(bi('Same visible pattern, three hidden stories',
                  '看到的灯态完全一样，背后的分组却有三种'), h=308)

    ax = Axes(sc, 'ax', x=48, y=60, w=332, h=130,
              xlim=(-0.55, 3.55), ylim=(0.0, 1.24),
              xticks=[], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('light pair (A, B)', '观测到的两盏灯 (A, B)'),
              ylabel=bi('group-1 chance', '归第 1 组概率'), shown=False)

    # Legend above plot (clear of ax-yl)
    sc.rect('lgA', 152, 41, 10, 10, fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lgAt', 165, 50, bi('follow A', '按灯 A 分'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lgB', 232, 41, 10, 10, fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lgBt', 245, 50, bi('follow B', '按灯 B 分'), size=13, color=TEAL, anchor='start', o=0)
    sc.rect('lgS', 312, 41, 10, 10, fill=PURPLE, fill_opacity=0.72, stroke=PURPLE, sw=1.1, rx=2, o=0)
    sc.text('lgSt', 325, 50, bi('blended', '软混合'), size=13, color=PURPLE, anchor='start', o=0)

    bw = 18
    offsets = (-22, 0, 22)
    series = [('A', post_A, BLUE), ('B', post_B, TEAL), ('S', post_S, PURPLE)]

    for i, pat in enumerate(PATTERNS):
        cx = ax.X(i)
        lbl = f'{pat[0]}{pat[1]}'
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)

        for (key, vals, col), dx in zip(series, offsets):
            v = vals[i]
            y_top = ax.Y(float(v))
            bh = max(2.0, ax.Y(0) - y_top)
            sc.rect(f'b-{key}-{i}', cx + dx - bw / 2, ax.Y(0) - bh, bw, bh,
                    fill=col, fill_opacity=0.72, stroke=col, sw=1.2, rx=2, o=0)
            if i == 2:
                sc.text(f'l-{key}-2', cx + dx, ax.Y(0) - bh - 6, str(v),
                        size=13, color=col, weight=700, o=0)

    # Subtle highlight box around pattern 10 group
    x10 = ax.X(2)
    sc.rect('box10', x10 - 42, ax.Y(1.22), 84, ax.Y(0) - ax.Y(1.22) + 2,
            fill='none', stroke=YELLOW, sw=1.4, dash='4 3', rx=4, o=0)

    mix_str = ', '.join(map(str, mix_mass))
    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'All three predict pair chances ({mix_str})',
               f'三种解释给出的灯态概率同为 ({mix_str})'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('More unlabeled light pairs can never tell them apart',
               '再收集多少无标签灯态记录也分不开这三种解释'),
            size=13, color=GREY, o=0)

    # Step 1: follow A
    s1 = ax.show(1)
    s1.update({'lgA': {'o': 1}, 'lgAt': {'o': 1}})
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'b-A-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('In this two-light example, three hidden-group stories predict the exact same light counts. First, “follow A” ties group 1 to light A.',
                 '在这个双指示灯例子里，三种隐藏分组都能产出完全相同的灯态分布：第一种直接按灯 A 决定第 1 组。'), s1)

    # Step 2: follow B
    s2 = {'lgB': {'o': 1}, 'lgBt': {'o': 1}}
    for i in range(4):
        s2[f'b-A-{i}'] = {'stroke': BLUE}
        s2[f'b-B-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Second, “follow B” ties hidden group 1 to light B instead—a genuinely different grouping, not just swapping group names.',
                 '第二种改为按灯 B 决定第 1 组：它给出的归属与第一种截然不同，绝不只是把组号对调。'), s2)

    # Step 3: blended
    s3 = {'lgS': {'o': 1}, 'lgSt': {'o': 1}}
    for i in range(4):
        s3[f'b-B-{i}'] = {'stroke': TEAL}
        s3[f'b-S-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Third, the “blended” story lets neither light fix the hidden group, giving in-between chances across all four light pairs.',
                 '第三种“软混合”让两盏灯都不直接拍板分组，在四种灯态下都给出介于零和一之间的概率。'), s3)

    # Step 4: Spotlight on pattern 10
    s4 = {'box10': {'o': 1, 'stroke': YELLOW},
          'l-A-2': {'o': 1, 'fill': YELLOW}, 'l-B-2': {'o': 1, 'fill': YELLOW}, 'l-S-2': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s4[f'b-S-{i}'] = {'stroke': PURPLE}
    s4['b-A-2'] = {'stroke': YELLOW}
    s4['b-B-2'] = {'stroke': YELLOW}
    s4['b-S-2'] = {'stroke': YELLOW}
    sc.change(bi(f'Look at light pair 10: the three stories give group chances {post_A[2]}, {post_B[2]}, and {post_S[2]} to the very same observation.',
                 f'单看灯态 10 这一格：面对同一次观测，三种解释给出的归组概率分别是 {post_A[2]}、{post_B[2]} 和 {post_S[2]}。'), s4)

    # Step 5: Takeaway
    sc.change(bi('Because all three produce the same visible pair rates, no amount of unlabeled light data can reveal which hidden story is true.',
                 '因为三者产出的可见灯态比例分毫不差，光靠收集更多无标签灯态永远无法分辨哪一种才是真相。'), {
        'b-A-2': {'stroke': BLUE}, 'b-B-2': {'stroke': TEAL}, 'b-S-2': {'stroke': PURPLE},
        'l-A-2': {'fill': BLUE}, 'l-B-2': {'fill': TEAL}, 'l-S-2': {'fill': PURPLE},
        'box10': {'o': 0.55},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_candidate_likelihood_tie_and_ratio():
    sc = Scene(bi('Three hidden stories tie on the same data',
                  '三种隐藏解释在同一份数据上并列第一'), h=308)

    ax = Axes(sc, 'ax', x=48, y=60, w=332, h=130,
              xlim=(-0.55, 3.55), ylim=(0.0, 0.50),
              xticks=[], yticks=[0.0, 0.25, 0.5],
              xlabel=bi('light pair (A, B)', '观测到的两盏灯 (A, B)'),
              ylabel=bi('pair chance', '灯态概率'), shown=False)

    sc.rect('lgM', 142, 41, 10, 10, fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lgMt', 156, 50, bi('3 tied mixtures', '3 个并列混合模型'), size=13, color=TEAL, anchor='start', o=0)
    sc.rect('lgI', 274, 41, 10, 10, fill=RED, fill_opacity=0.70, stroke=RED, sw=1.1, rx=2, o=0)
    sc.text('lgIt', 288, 50, bi('fair coins', '独立抛硬币'), size=13, color=RED, anchor='start', o=0)

    bw = 22
    for i, pat in enumerate(PATTERNS):
        cx = ax.X(i)
        lbl = f'{pat[0]}{pat[1]}'
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)

        ym = ax.Y(float(mix_mass[i]))
        sc.rect(f'bm-{i}', cx - bw - 2, ym, bw, ax.Y(0) - ym,
                fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'lm-{i}', cx - bw / 2 - 2, ym - 6, str(mix_mass[i]),
                size=13, color=TEAL, weight=700, o=0)

        yi = ax.Y(float(ind_mass[i]))
        sc.rect(f'bi-{i}', cx + 2, yi, bw, ax.Y(0) - yi,
                fill=RED, fill_opacity=0.70, stroke=RED, sw=1.2, rx=2, o=0)
        sc.text(f'li-{i}', cx + bw / 2 + 2, yi - 6, str(ind_mass[i]),
                size=13, color=RED, weight=700, o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'3-way tie beats fair coins by ratio {lr_ratio}',
               f'3 个混合模型并列胜出，似然比为 {lr_ratio}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Fit ratio is neither “chance of truth” nor accuracy',
               '拟合比值既不是“模型为真的概率”，也不是未来准确率'),
            size=13, color=GREY, o=0)

    # Step 1: 3 mixtures match observed frequencies
    s1 = ax.show(1)
    s1.update({'lgM': {'o': 1}, 'lgMt': {'o': 1}})
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bm-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lm-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In our eight-row log, matching lights (00 and 11) appear three times as often as mismatches; all three mixture stories give {mix_mass[0]} and {mix_mass[1]}.',
                 f'在八条记录里，两灯同亮或同灭（00 与 11）出现得更多；三个混合模型都给出概率 {mix_mass[0]} 与 {mix_mass[1]}。'), s1)

    # Step 2: Independent fair-coin candidate
    s2 = {'lgI': {'o': 1}, 'lgIt': {'o': 1}}
    for i in range(4):
        s2[f'bm-{i}'] = {'stroke': TEAL}
        s2[f'lm-{i}'] = {'fill': TEAL}
        s2[f'bi-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'li-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'A fourth candidate treats the two lights as independent fair coin flips, giving {ind_mass[0]} to each pair and data score {rep_ind["likelihood"]}.',
                 f'第四个候选把两盏灯当成互不相干的公平硬币，四格概率全为 {ind_mass[0]}，数据拟合得分为 {rep_ind["likelihood"]}。'), s2)

    # Step 3: Exact 3-way tie and likelihood ratio 729/256
    s3 = {}
    for i in range(4):
        s3[f'bi-{i}'] = {'stroke': RED}
        s3[f'li-{i}'] = {'fill': RED}
        s3[f'bm-{i}'] = {'stroke': YELLOW}
        s3[f'lm-{i}'] = {'fill': YELLOW}
    sc.change(bi(f'All {n_win} mixture stories tie at data score {rep_mix["likelihood"]}, beating the independent coin model by a likelihood ratio of {lr_ratio}.',
                 f'{n_win} 个混合模型以数据得分 {rep_mix["likelihood"]} 并列第一，以 {lr_ratio} 的似然比胜过独立模型。'), s3)

    # Step 4: Takeaway
    s4 = {'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1}}
    for i in range(4):
        s4[f'bm-{i}'] = {'stroke': TEAL}
        s4[f'lm-{i}'] = {'fill': TEAL}
    sc.change(bi(f'In this small example, beating coin flips by {lr_ratio} does not pick one winner among the {n_win} tied stories or measure future accuracy.',
                 f'在这个小例子里，{lr_ratio} 的优势分不开并列的 {n_win} 个混合解释，也不等于某解释为真的概率或未来准确率。'), s4)

    return sc


for name, fn in [('nonidentifiable-hidden-posteriors', scene_nonidentifiable_hidden_posteriors),
                 ('candidate-likelihood-tie-and-ratio', scene_candidate_likelihood_tie_and_ratio)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
