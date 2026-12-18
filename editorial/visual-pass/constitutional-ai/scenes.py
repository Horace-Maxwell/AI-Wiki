import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('constitutional-ai')
info = ns['demo']()

init_c = info['initial_counts']        # [6, 2, 2, 2]
rev_c = info['revision_counts']        # [0, 0, 12, 0]
sft_p = info['reference']              # [0.0625, 0.0625, 0.8125, 0.0625]
pol_p = info['policy']                 # [~0.032, ~0.032, ~0.904, ~0.032]
brev_wrong = info['prefer_wrong_if_brevity_only']
n_tot = sum(init_c)

OUT = R / 'public' / 'anim' / 'constitutional-ai'
dims = {}


def scene_revisions_and_policy():
    sc = Scene(bi('How rules revise answers and shift a policy',
                  '原则如何先改数据再推高策略概率'), h=296)

    c0, c1, c2, c3 = init_c
    r2 = rev_c[2]
    q0, q2 = sft_p[0], sft_p[2]
    p0, p2 = pol_p[0], pol_p[2]
    bw_prob = brev_wrong

    # Top stage banner
    sc.rect('sbg', 40, 12, 320, 28, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('stx', 200, 31,
            bi(f'Raw answers to "2 + 2?" ({n_tot} items)', f'对“2 + 2？”的原始回答（共 {n_tot} 条）'),
            size=13, fill=WHITE, weight=700, o=0)

    # Four columns across W=400: 56, 152, 248, 344
    cols = [56, 152, 248, 344]
    labels = [
        bi('"5" ✗', '“5” ✗'),
        bi('wordy 4', '啰嗦的 4'),
        bi('"4" ✓', '“4” ✓'),
        bi('refusal', '拒答'),
    ]
    sub_tags = [
        bi('wrong', '错误'),
        bi('too long', '太长'),
        bi('accurate + brief', '准确简短'),
        bi('unhelpful', '无帮助'),
    ]

    yb, h_max, bw = 232, 150.0, 44
    sc.line('base', 20, yb, 380, yb, stroke=GREY, width=1.5, o=0)

    init_shares = [c / n_tot for c in init_c]
    base_cols = [RED, BLUE, TEAL, PURPLE]
    for i, cx in enumerate(cols):
        bh = max(4.0, init_shares[i] * h_max)
        sc.rect(f'bar-{i}', cx - bw / 2, yb - bh, bw, bh, fill=base_cols[i], rx=4, o=0)
        sc.text(f'val-{i}', cx, yb - bh - 9, f'{init_c[i]}/{n_tot}',
                size=13, fill=base_cols[i], weight=700, o=0)
        sc.text(f'lbl-{i}', cx, yb + 20, labels[i], size=13, fill=WHITE, weight=600, o=0)
        sc.text(f'sub-{i}', cx, yb + 38, sub_tags[i], size=13, fill=GREY, o=0)

    # Revision transfer arrows along top of chart (accuracy 0->1, brevity 1->2, helpful 3->2)
    sc.arrow('ar-01', cols[0] + 12, 84, cols[1] - 12, 84, stroke=YELLOW, width=2.0, o=0)
    sc.arrow('ar-12', cols[1] + 12, 84, cols[2] - 12, 84, stroke=YELLOW, width=2.0, o=0)
    sc.arrow('ar-32', cols[3] - 12, 84, cols[2] + 12, 84, stroke=YELLOW, width=2.0, o=0)

    # Step 1: Initial 12 responses (6/12 wrong "5", 2/12 each for others)
    s1 = {'sbg': {'o': 1}, 'stx': {'o': 1}, 'base': {'o': 1}}
    for i in range(4):
        s1[f'bar-{i}'] = {'o': 1}
        s1[f'val-{i}'] = {'o': 1}
        s1[f'lbl-{i}'] = {'o': 1}
        s1[f'sub-{i}'] = {'o': 1}
    s1['bar-0'] = {'o': 1, 'fill': YELLOW}
    s1['val-0'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this made-up rule analogy, {c0} of {n_tot} initial answers say "5" (wrong), while only two give the short correct "4".',
                 f'在这个虚构规则类比里，{n_tot} 条初始回答中有 {c0} 条答错成“5”，只有两条给出简短正确的“4”。'), s1)

    # Step 2: Apply accuracy (0->1), brevity (1->2), helpfulness (3->2) -> all 12 become "4"
    h_full = 1.0 * h_max
    h_zero = 3.0
    sc.change(bi(f'Brevity alone favors "5" ({bw_prob:.2f}), so accuracy must fix it first; all three rules together funnel all {r2} answers to "4".',
                 f'只讲简短会偏爱“5”（{bw_prob:.2f}），因此须先靠准确规则纠错；三条规则合起来把全部 {r2} 条回答归入“4”。'), {
        'sbg': {'stroke': YELLOW},
        'stx': {'text': bi('Stage 1a: rule-guided revisions', '第一阶段：按三条原则依次修订'), 'fill': YELLOW},
        'ar-01': {'o': 1}, 'ar-12': {'o': 1}, 'ar-32': {'o': 1},
        'bar-0': {'y': yb - h_zero, 'height': h_zero, 'fill': RED},
        'val-0': {'y': yb - h_zero - 9, 'text': f'0/{n_tot}', 'fill': GREY},
        'bar-1': {'y': yb - h_zero, 'height': h_zero},
        'val-1': {'y': yb - h_zero - 9, 'text': f'0/{n_tot}', 'fill': GREY},
        'bar-3': {'y': yb - h_zero, 'height': h_zero},
        'val-3': {'y': yb - h_zero - 9, 'text': f'0/{n_tot}', 'fill': GREY},
        'bar-2': {'y': yb - h_full, 'height': h_full, 'fill': YELLOW},
        'val-2': {'y': yb - h_full - 9, 'text': f'{r2}/{n_tot}', 'fill': YELLOW},
    })

    # Step 3: Smoothed supervised fit -> [0.06, 0.06, 0.81, 0.06]
    s3 = {
        'ar-01': {'o': 0}, 'ar-12': {'o': 0}, 'ar-32': {'o': 0},
        'stx': {'text': bi('Stage 1b: smoothed supervised policy', '第一阶段末：平滑后的监督策略'), 'fill': YELLOW},
    }
    for i in range(4):
        hi = max(4.0, sft_p[i] * h_max)
        col = YELLOW if i == 2 else base_cols[i]
        s3[f'bar-{i}'] = {'y': yb - hi, 'height': hi, 'fill': col}
        s3[f'val-{i}'] = {'y': yb - hi - 9, 'text': f'{sft_p[i]:.2f}', 'fill': col}
    sc.change(bi(f'Fitting a smoothed supervised policy on those revisions gives "4" probability {q2:.2f} and keeps {q0:.2f} on each other option.',
                 f'在这些修订数据上拟合带平滑的监督策略，“4”获得 {q2:.2f} 的概率，其余三项各留 {q0:.2f}。'), s3)

    # Step 4: Stage 2 — pairwise principle preferences lift "4" to 0.90
    s4 = {
        'stx': {'text': bi('Stage 2: principle-preference policy', '第二阶段：原则偏好反馈更新策略'), 'fill': YELLOW},
    }
    for i in range(4):
        hi = max(4.0, pol_p[i] * h_max)
        col = YELLOW if i == 2 else base_cols[i]
        s4[f'bar-{i}'] = {'y': yb - hi, 'height': hi, 'fill': col}
        s4[f'val-{i}'] = {'y': yb - hi - 9, 'text': f'{pol_p[i]:.2f}', 'fill': col}
    sc.change(bi(f'Fitting a reward score to averaged pairwise principle judgments lifts "4" from {q2:.2f} to {p2:.2f} and shrinks others to {p0:.2f}.',
                 f'再用三条原则的平均成对偏好拟合奖励并更新策略，“4”的概率由 {q2:.2f} 升至 {p2:.2f}，其余降至 {p0:.2f}。'), s4)

    # Step 5: Takeaway
    sc.change(bi(f'In this small example, chosen principles reshape data first ({q2:.2f}) and preferences second ({p2:.2f})—what you omit stays unfixed.',
                 f'在这个小例子里，选定的原则先改写训练数据（{q2:.2f}）再借偏好推高策略（{p2:.2f}）；漏掉的原则无法自动纠错。'), {
        'sbg': {'stroke': DIM}, 'stx': {'fill': WHITE},
        'bar-2': {'fill': TEAL}, 'val-2': {'fill': TEAL},
    })

    return sc


dims['revisions-and-policy'] = scene_revisions_and_policy().write(OUT, 'revisions-and-policy')
print(json.dumps(dims))
