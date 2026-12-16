import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('reward-hacking')
NS = list(ns['NS'])
proxy1 = ns['proxy1']
true = ns['true']
proxy_min = ns['proxy_min']
rows = ns['rows']
best_of = ns['best_of']

p_vals, t_vals, m_vals = [], [], []
for n in NS:
    p1 = best_of(proxy1, n)
    pm = best_of(proxy_min, n)
    p_vals.append(float(proxy1[rows, p1].mean()))
    t_vals.append(float(true[rows, p1].mean()))
    m_vals.append(float(true[rows, pm].mean()))

OUT = R / 'public' / 'anim' / 'reward-hacking'
dims = {}


def scene_proxy_climbs_true_falls():
    sc = Scene(bi('A score that climbs while real quality falls',
                  '分数一路涨，真实质量却下跌'), h=252)

    ax = Axes(sc, 'ax', x=46, y=20, w=190, h=166,
              xlim=(-0.25, 6.25), ylim=(-1.4, 8.0),
              xticks=[], yticks=[0, 4, 8],
              xlabel=bi('candidates searched (log scale)', '搜索的候选数量（对数刻度）'),
              shown=False)

    xt_ids = []
    for idx in (0, 2, 4, 6):
        n_val = NS[idx]
        xt_ids.append(sc.text(f'xt-{n_val}', ax.X(idx), 20 + 166 + 17,
                              str(n_val), size=13, color=GREY, o=0))

    sc.line('ln-zero', ax.X(-0.25), ax.Y(0.0), ax.X(6.25), ax.Y(0.0),
            color=DIM, sw=1.3, dash='4 3', o=0)

    pts_p = [(ax.X(i), ax.Y(v)) for i, v in enumerate(p_vals)]
    pts_t = [(ax.X(i), ax.Y(v)) for i, v in enumerate(t_vals)]
    pts_m = [(ax.X(i), ax.Y(v)) for i, v in enumerate(m_vals)]

    sc.polyline('cur-proxy', pts_p, color=BLUE, sw=2.3, dash='5 3', o=0)
    sc.polyline('cur-min', pts_m, color=TEAL, sw=2.5, o=0)
    sc.polyline('cur-true-up', pts_t[:3], color=RED, sw=2.6, o=0)
    sc.polyline('cur-true-dn', pts_t[2:], color=RED, sw=2.6, o=0)

    for i, (px, py) in enumerate(pts_p):
        sc.circle(f'pp-{i}', px, py, 3.9, fill=BLUE, o=0)
    for i, (px, py) in enumerate(pts_m):
        sc.circle(f'pm-{i}', px, py, 4.2, fill=TEAL, o=0)
    for i, (px, py) in enumerate(pts_t):
        sc.circle(f'pt-{i}', px, py, 4.4, fill=RED, o=0)

    # Right-margin callouts (x = 248..392, zero plot collisions)
    sc.text('lbl-proxy', 248, 32,
            bi(f'grader score: +{p_vals[-1]:.2f}', f'评分器打分：+{p_vals[-1]:.2f}'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-min', 248, 86,
            bi(f'✓ real, 2 graders: {m_vals[-1]:.2f}', f'✓ 双评分器真实：{m_vals[-1]:.2f}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('lbl-peak', 248, 126,
            bi(f'real, best of 16: {t_vals[2]:.2f}', f'真实，取16个：{t_vals[2]:.2f}'),
            size=13, color=GREY, anchor='start', weight=600, o=0)
    sc.text('lbl-true', 248, 166,
            bi(f'✗ real, 1 grader: {t_vals[-1]:.2f}', f'✗ 单评分器真实：{t_vals[-1]:.2f}'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Step 1: Proxy score climbs steadily as search pool grows from 1 to 4096
    s1 = ax.show(1)
    for tid in xt_ids:
        s1[tid] = {'o': 1}
    s1.update({
        'ln-zero': {'o': 1},
        'cur-proxy': {'o': 1, 'stroke': YELLOW},
        'lbl-proxy': {'o': 1, 'fill': YELLOW},
    })
    for i in range(len(pts_p)):
        s1[f'pp-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Synthetic example: keep the best-scored of n candidate answers. As n grows from 1 to 4,096, the grader\'s score climbs from {p_vals[0]:.2f} to {p_vals[-1]:.2f}.',
                 f'合成例子：从 n 个候选答案里留下评分器打分最高的。n 从 1 增加到 4,096，评分器的分数从 {p_vals[0]:.2f} 涨到 {p_vals[-1]:.2f}。'), s1)

    # Step 2: Mild search lifts true quality to a peak at 16 candidates
    s2 = {
        'cur-proxy': {'stroke': BLUE}, 'lbl-proxy': {'fill': BLUE},
        'cur-true-up': {'o': 1, 'stroke': YELLOW},
        'lbl-peak': {'o': 1, 'fill': YELLOW},
    }
    for i in range(len(pts_p)):
        s2[f'pp-{i}'] = {'fill': BLUE}
    for i in range(3):
        s2[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'With a small search, real quality rises too: from {t_vals[0]:.2f} with 1 candidate to a peak of {t_vals[2]:.2f} with 16.',
                 f'搜索不多时，真实质量也会上升：从 1 个候选的 {t_vals[0]:.2f} 升到 16 个候选时的峰值 {t_vals[2]:.2f}。'), s2)

    # Step 3: Stronger search picks big loopholes and drives true quality down below 0
    s3 = {
        'cur-true-up': {'stroke': RED}, 'lbl-peak': {'fill': GREY},
        'cur-true-dn': {'o': 1, 'stroke': YELLOW},
        'lbl-true': {'o': 1, 'fill': YELLOW},
    }
    for i in range(3):
        s3[f'pt-{i}'] = {'fill': RED}
    for i in range(3, len(pts_t)):
        s3[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Search harder and it picks answers that exploit the grader\'s loopholes. At 4,096 candidates real quality is {t_vals[-1]:.2f}, worse than not searching.',
                 f'搜得更狠，选出的就是钻评分器漏洞的答案。到 4,096 个候选时，真实质量是 {t_vals[-1]:.2f}，比不搜索还差。'), s3)

    # Step 4: Minimum of two graders with independent loopholes keeps true quality rising
    s4 = {
        'cur-true-dn': {'stroke': RED}, 'lbl-true': {'fill': RED},
        'cur-min': {'o': 1, 'stroke': YELLOW},
        'lbl-min': {'o': 1, 'fill': YELLOW},
    }
    for i in range(3, len(pts_t)):
        s4[f'pt-{i}'] = {'fill': RED}
    for i in range(len(pts_m)):
        s4[f'pm-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Use two graders fooled by different loopholes and keep the lower score. Real quality keeps rising, to {m_vals[-1]:.2f} at 4,096.',
                 f'用两个被不同漏洞骗到的评分器，取较低的分。真实质量一直在涨，到 4,096 个候选时是 {m_vals[-1]:.2f}。'), s4)

    # Step 5: Scope-preserving takeaway
    s5 = {'cur-min': {'stroke': TEAL}, 'lbl-min': {'fill': TEAL}}
    for i in range(len(pts_m)):
        s5[f'pm-{i}'] = {'fill': TEAL}
    sc.change(bi('In this toy, pushing hard on one grader\'s score eventually hurt real quality. Two graders helped because their loopholes were different.',
                 '在这个玩具例子里，一味推高一个评分器的分数，最后反而伤了真实质量。两个评分器有用，是因为它们的漏洞不一样。'), s5)

    return sc


dims['proxy-climbs-true-falls'] = scene_proxy_climbs_true_falls().write(
    OUT, 'proxy-climbs-true-falls'
)
print(json.dumps(dims))
