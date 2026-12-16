import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('scalable-oversight')
LENGTHS = list(ns['LENGTHS'])
A = float(ns['A'])
U = float(ns['U'])
direct_exact = ns['direct_exact']

d_vals = [round(float(direct_exact(L)), 3) * 100.0 for L in LENGTHS]
i_vals = [A * 100.0 for _ in LENGTHS]
o_vals = [round((1.0 - U) ** L * A + (1.0 - (1.0 - U) ** L) * 0.5, 3) * 100.0 for L in LENGTHS]
p_op_last = round(1.0 - (1.0 - U) ** LENGTHS[-1], 3) * 100.0
max_rounds = int(math.ceil(math.log2(LENGTHS[-1])))

OUT = R / 'public' / 'anim' / 'scalable-oversight'
dims = {}


def scene_oversight_spotcheck_vs_debate():
    sc = Scene(bi('Spot-checking vs debate on long answers',
                  '长答案核查：随机抽查与辩论对比'), h=252)

    ax = Axes(sc, 'ax', x=46, y=20, w=190, h=166,
              xlim=(-0.2, 5.2), ylim=(45, 102),
              xticks=[], yticks=[50, 75, 100],
              xlabel=bi('steps in the answer (log scale)', '答案包含的步骤数（对数刻度）'),
              shown=False)

    xt_ids = []
    for idx, L in enumerate(LENGTHS):
        xt_ids.append(sc.text(f'xt-{L}', ax.X(idx), 20 + 166 + 17,
                              str(L), size=13, color=GREY, o=0))

    sc.line('ln-50', ax.X(-0.2), ax.Y(50.0), ax.X(5.2), ax.Y(50.0),
            color=DIM, sw=1.3, dash='4 3', o=0)

    pts_d = [(ax.X(i), ax.Y(v)) for i, v in enumerate(d_vals)]
    pts_i = [(ax.X(i), ax.Y(v)) for i, v in enumerate(i_vals)]
    pts_o = [(ax.X(i), ax.Y(v)) for i, v in enumerate(o_vals)]

    sc.polyline('cur-direct', pts_d, color=BLUE, sw=2.3, dash='5 3', o=0)
    sc.polyline('cur-ideal', pts_i, color=TEAL, sw=2.5, o=0)
    sc.polyline('cur-opaque', pts_o, color=RED, sw=2.5, o=0)

    for i, (px, py) in enumerate(pts_d):
        sc.circle(f'pd-{i}', px, py, 4.0, fill=BLUE, o=0)
    for i, (px, py) in enumerate(pts_i):
        sc.circle(f'pi-{i}', px, py, 4.1, fill=TEAL, o=0)
    for i, (px, py) in enumerate(pts_o):
        sc.circle(f'po-{i}', px, py, 4.3, fill=RED, o=0)

    # Right-margin callouts (x = 248..392, zero plot collisions)
    sc.text('lbl-ideal', 248, 36,
            bi(f'✓ debate: {i_vals[-1]:.1f}%', f'✓ 理想辩论：{i_vals[-1]:.1f}%'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('lbl-direct', 248, 112,
            bi(f'spot-check: {d_vals[-1]:.1f}%', f'随机抽查：{d_vals[-1]:.1f}%'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-opaque', 248, 148,
            bi(f'✗ hard steps: {o_vals[-1]:.1f}%', f'✗ 含难懂步：{o_vals[-1]:.1f}%'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('lbl-coin', 248, 182,
            bi('coin flip: 50%', '抛硬币瞎猜：50%'),
            size=13, color=GREY, anchor='start', weight=600, o=0)

    # Step 1: Spot-checking three random steps fades toward a coin flip on long answers
    s1 = ax.show(1)
    for tid in xt_ids:
        s1[tid] = {'o': 1}
    s1.update({
        'ln-50': {'o': 1},
        'lbl-coin': {'o': 1},
        'cur-direct': {'o': 1, 'stroke': YELLOW},
        'lbl-direct': {'o': 1, 'fill': YELLOW},
    })
    for i in range(len(pts_d)):
        s1[f'pd-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Toy simulation: in half the answers, one step is wrong. A judge spot-checking a few random steps is right {d_vals[0]:.1f}% at 2 steps, but {d_vals[-1]:.1f}% at 64.',
                 f'玩具模拟：一半的答案里有一步是错的。随机抽查几步的裁判，2 步的答案对 {d_vals[0]:.1f}%，64 步的只对 {d_vals[-1]:.1f}%。'), s1)

    # Step 2: Idealised debate pinpoints the first disagreed step in <= 6 rounds, keeping 95.0%
    s2 = {
        'cur-direct': {'stroke': BLUE}, 'lbl-direct': {'fill': BLUE},
        'cur-ideal': {'o': 1, 'stroke': YELLOW},
        'lbl-ideal': {'o': 1, 'fill': YELLOW},
    }
    for i in range(len(pts_d)):
        s2[f'pd-{i}'] = {'fill': BLUE}
    for i in range(len(pts_i)):
        s2[f'pi-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Idealised debate: an honest AI and a lying AI narrow the dispute to one step, and the judge checks only that step: {A*100:.1f}% at every length.',
                 f'理想化的辩论：一个诚实的 AI 和一个说谎的 AI 把争议缩到一步，裁判只检查这一步：不管多长都是 {A*100:.1f}%。'), s2)

    # Step 3: Introducing 10% opaque steps already hurts short chains
    s3 = {
        'cur-ideal': {'stroke': TEAL}, 'lbl-ideal': {'fill': TEAL},
        'po-0': {'o': 1, 'fill': YELLOW},
        'po-1': {'o': 1, 'fill': YELLOW},
    }
    for i in range(len(pts_i)):
        s3[f'pi-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Now let some steps be too hard for the judge to follow. Even 2- and 4-step answers slip, to {o_vals[0]:.1f}% and {o_vals[1]:.1f}%.',
                 f'现在让一些步骤难到裁判看不懂。连 2 步和 4 步的答案也会下滑，降到 {o_vals[0]:.1f}% 和 {o_vals[1]:.1f}%。'), s3)

    # Step 4: By 64 steps, almost every chain has an opaque hiding spot (99.9%) and debate collapses to 50.1%
    s4 = {
        'cur-opaque': {'o': 1, 'stroke': YELLOW},
        'lbl-opaque': {'o': 1, 'fill': YELLOW},
    }
    for i in range(2, len(pts_o)):
        s4[f'po-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'At 64 steps, almost every chain ({p_op_last:.1f}%) has a step the judge cannot follow, where a liar can hide. Debate falls to {o_vals[-1]:.1f}%, a coin flip.',
                 f'到 64 步时，几乎每条链（{p_op_last:.1f}%）都有裁判看不懂的步骤，说谎者可以藏在那里。辩论降到 {o_vals[-1]:.1f}%，等于抛硬币。'), s4)

    # Step 5: Scope-preserving takeaway
    s5 = {'cur-opaque': {'stroke': RED}, 'lbl-opaque': {'fill': RED}}
    for i in range(len(pts_o)):
        s5[f'po-{i}'] = {'fill': RED}
    sc.change(bi('In this toy, debate beat random spot-checks only while the judge could follow the disputed step. Once steps got too hard, it was guessing.',
                 '在这个玩具里，只有裁判看得懂有争议的那一步时，辩论才比随机抽查强。步骤难到看不懂，它就退回瞎猜。'), s5)

    return sc


dims['oversight-spotcheck-vs-debate'] = scene_oversight_spotcheck_vs_debate().write(
    OUT, 'oversight-spotcheck-vs-debate'
)
print(json.dumps(dims))
