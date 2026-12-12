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
    sc = Scene(bi('Same observations, different P(Z=1 | A,B)',
                  '相同观测分布下的不同后验 P(Z=1 | A,B)'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.55, 3.55), ylim=(0.0, 1.24),
              xticks=[], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('observed pair (A, B)', '观测灯态 (A, B)'),
              ylabel='P(Z=1)', shown=False)

    # Legend above plot
    sc.rect('lgA', 106, 41, 10, 10, fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lgAt', 148, 50, bi('A-groups', 'A 分组'), size=13, color=BLUE, o=0)
    sc.rect('lgB', 194, 41, 10, 10, fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lgBt', 236, 50, bi('B-groups', 'B 分组'), size=13, color=TEAL, o=0)
    sc.rect('lgS', 280, 41, 10, 10, fill=PURPLE, fill_opacity=0.72, stroke=PURPLE, sw=1.1, rx=2, o=0)
    sc.text('lgSt', 330, 50, bi('soft-groups', '软分组'), size=13, color=PURPLE, o=0)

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
            # Label only key distinguishing values to avoid crowding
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
            bi(f'Same observable mass ({mix_str})',
               f'三者观测质量完全相同：({mix_str})'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('More unlabeled (A, B) pairs cannot separate them',
               '更多无标签 (A, B) 观测也不能消除这种区别'),
            size=13, color=GREY, o=0)

    # Step 1: A-groups
    s1 = ax.show(1)
    s1.update({'lgA': {'o': 1}, 'lgAt': {'o': 1}})
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'b-A-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'A-groups sets Z = A, giving P(Z=1 | A,B) = ({", ".join(map(str, post_A))}) across 00, 01, 10, 11.',
                 f'A-groups 令 Z = A，在 00、01、10、11 上给出后验 ({", ".join(map(str, post_A))})。'), s1)

    # Step 2: B-groups
    s2 = {'lgB': {'o': 1}, 'lgBt': {'o': 1}}
    for i in range(4):
        s2[f'b-A-{i}'] = {'stroke': BLUE}
        s2[f'b-B-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'B-groups sets Z = B, giving ({", ".join(map(str, post_B))}). Neither it nor its complement equals A-groups — beyond label switching.',
                 f'B-groups 令 Z = B，给出 ({", ".join(map(str, post_B))})；它和逐项补值都不等于 A-groups，不只是成分改名。'), s2)

    # Step 3: soft-groups
    s3 = {'lgS': {'o': 1}, 'lgSt': {'o': 1}}
    for i in range(4):
        s3[f'b-B-{i}'] = {'stroke': TEAL}
        s3[f'b-S-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'soft-groups makes neither light determine Z, assigning fractional posteriors including {post_S[2]} at observation 10.',
                 f'soft-groups 让两盏灯都不确定 Z，给出分数后验，其中在观测 10 处为 {post_S[2]}。'), s3)

    # Step 4: Spotlight on pattern 10
    s4 = {'box10': {'o': 1}, 'l-A-2': {'o': 1}, 'l-B-2': {'o': 1}, 'l-S-2': {'o': 1}}
    for i in range(4):
        s4[f'b-S-{i}'] = {'stroke': PURPLE}
    s4['b-A-2'] = {'stroke': YELLOW}
    s4['b-B-2'] = {'stroke': YELLOW}
    s4['b-S-2'] = {'stroke': YELLOW}
    sc.change(bi(f'At observation 10, the three models give P(Z=1 | 1,0) = {post_A[2]}, {post_B[2]}, and {post_S[2]}.',
                 f'在观测 10 处，三者对成分 1 的后验分别为 {post_A[2]}、{post_B[2]} 与 {post_S[2]}。'), s4)

    # Step 5: Takeaway
    sc.change(bi(f'All three share observable mass ({mix_str}): even exact (A,B) cannot separate them. This refutes universal recovery, not every latent model.',
                 f'三者观测质量均为 ({mix_str})：精确分布也分不开三者；这推翻普遍恢复，但非所有潜变量模型都不可辨识。'), {
        'b-A-2': {'stroke': BLUE}, 'b-B-2': {'stroke': TEAL}, 'b-S-2': {'stroke': PURPLE},
        'box10': {'o': 0.55},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_candidate_likelihood_tie_and_ratio():
    sc = Scene(bi(f'Three mixtures tie at likelihood ratio {lr_ratio}',
                  f'三个混合模型以 {lr_ratio} 似然比并列胜出'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.55, 3.55), ylim=(0.0, 0.50),
              xticks=[], yticks=[0.0, 0.25, 0.5],
              xlabel=bi('observed pair (A, B)', '观测灯态 (A, B)'),
              ylabel='p(u, v)', shown=False)

    sc.rect('lgM', 100, 41, 10, 10, fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lgMt', 168, 50, bi('3 tied mixtures', '3 个并列混合'), size=13, color=TEAL, o=0)
    sc.rect('lgI', 238, 41, 10, 10, fill=RED, fill_opacity=0.70, stroke=RED, sw=1.1, rx=2, o=0)
    sc.text('lgIt', 310, 50, bi('independent fair', '独立公平模型'), size=13, color=RED, o=0)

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
            bi(f'Winners ({n_win}): A-groups, B-groups, soft-groups ({lr_ratio})',
               f'并列胜者（{n_win} 个）：三个混合模型，似然比 {lr_ratio}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Not a posterior truth probability or future accuracy',
               '既非模型为真的后验概率，也非未来准确率'),
            size=13, color=GREY, o=0)

    # Step 1: 3 mixtures match observed frequencies
    s1 = ax.show(1)
    s1.update({'lgM': {'o': 1}, 'lgMt': {'o': 1}})
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bm-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lm-{i}'] = {'o': 1, 'fill': YELLOW}
    counts_str = ', '.join(str(r[2]) for r in table)
    sc.change(bi(f'All {n_win} mixtures assign mass ({", ".join(map(str, mix_mass))}), matching the {n_obs}-record frequencies ({counts_str}).',
                 f'{n_win} 个混合模型都给出质量 ({", ".join(map(str, mix_mass))})，与 {n_obs} 条观测的计数 ({counts_str}) 一致。'), s1)

    # Step 2: Independent fair-bit candidate
    s2 = {'lgI': {'o': 1}, 'lgIt': {'o': 1}}
    for i in range(4):
        s2[f'bm-{i}'] = {'stroke': TEAL}
        s2[f'lm-{i}'] = {'fill': TEAL}
        s2[f'bi-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'li-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'The independent candidate assigns uniform mass ({", ".join(map(str, ind_mass))}), giving likelihood {rep_ind["likelihood"]}.',
                 f'独立公平候选给出均匀质量 ({", ".join(map(str, ind_mass))})，似然为 {rep_ind["likelihood"]}。'), s2)

    # Step 3: Exact 3-way tie and likelihood ratio 729/256
    s3 = {}
    for i in range(4):
        s3[f'bi-{i}'] = {'stroke': RED}
        s3[f'li-{i}'] = {'fill': RED}
        s3[f'bm-{i}'] = {'stroke': YELLOW}
        s3[f'lm-{i}'] = {'fill': YELLOW}
    sc.change(bi(f'All {n_win} mixtures fit and tie at likelihood {rep_mix["likelihood"]}, beating independent by ratio {lr_ratio}.',
                 f'这 {n_win} 个混合模型均成功拟合并以似然 {rep_mix["likelihood"]} 并列，相对独立模型似然比为 {lr_ratio}。'), s3)

    # Step 4: Takeaway
    s4 = {'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1}}
    for i in range(4):
        s4[f'bm-{i}'] = {'stroke': TEAL}
        s4[f'lm-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Likelihood ratio {lr_ratio} is neither a posterior truth probability nor future accuracy; no table of (A,B) can separate the {n_win} mixtures.',
                 f'似然比 {lr_ratio} 既非模型为真的后验概率，也非未来准确率；无论换成什么表都分不开这 {n_win} 个混合模型。'), s4)

    return sc


for name, fn in [('nonidentifiable-hidden-posteriors', scene_nonidentifiable_hidden_posteriors),
                 ('candidate-likelihood-tie-and-ratio', scene_candidate_likelihood_tie_and_ratio)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
