import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('alignment-problem')
train = ns['train']
evaluate = ns['evaluate']

shuffles = [0.0, 0.02, 0.10, 0.30]
shuf_pcts = [int(round(s * 100)) for s in shuffles]
g_tr, g_te, r_te = [], [], []
for s in shuffles:
    w = train(s)
    _, gt, _ = evaluate(w, shifted=False)
    _, gs, rs = evaluate(w, shifted=True)
    # show the article's own 3-decimal rounding (0.007 -> 0.7%)
    g_tr.append(float(f'{gt:.3f}') * 100.0)
    g_te.append(float(f'{gs:.3f}') * 100.0)
    r_te.append(float(f'{rs:.3f}') * 100.0)

OUT = R / 'public' / 'anim' / 'alignment-problem'
dims = {}


def scene_goal_misgeneralization_shift():
    sc = Scene(bi('Right reward, wrong learned goal',
                  '奖励写对了，学到的目标却错了'), h=252)

    ax = Axes(sc, 'ax', x=46, y=20, w=190, h=166,
              xlim=(-0.2, 3.2), ylim=(-3, 105),
              xticks=[], yticks=[0, 50, 100],
              xlabel=bi('training episodes with shuffled colors', '打乱颜色的训练回合占比'),
              shown=False)

    xt_ids = []
    for idx, pct in enumerate(shuf_pcts):
        xt_ids.append(sc.text(f'xt-{pct}', ax.X(idx), 20 + 166 + 17,
                              f'{pct}%', size=13, color=GREY, o=0))

    pts_tr = [(ax.X(i), ax.Y(v)) for i, v in enumerate(g_tr)]
    pts_goal = [(ax.X(i), ax.Y(v)) for i, v in enumerate(g_te)]
    pts_red = [(ax.X(i), ax.Y(v)) for i, v in enumerate(r_te)]

    sc.polyline('cur-tr', pts_tr, color=BLUE, sw=2.2, dash='5 3', o=0)
    sc.polyline('cur-red', pts_red, color=RED, sw=2.4, o=0)
    sc.polyline('cur-goal', pts_goal, color=TEAL, sw=2.6, o=0)

    for i, (px, py) in enumerate(pts_tr):
        sc.circle(f'ptr-{i}', px, py, 3.8, fill=BLUE, o=0)
    for i, (px, py) in enumerate(pts_red):
        sc.circle(f'pr-{i}', px, py, 4.3, fill=RED, o=0)
    for i, (px, py) in enumerate(pts_goal):
        sc.circle(f'pg-{i}', px, py, 4.5, fill=TEAL, o=0)

    # Right-margin callouts (x = 246..392, zero plot collisions)
    sc.text('lbl-tr', 246, 32,
            bi(f'train goal: {g_tr[0]:.1f}%', f'训练达标：{g_tr[0]:.1f}%'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-goal', 246, 66,
            bi(f'✓ at 30%: {g_te[-1]:.1f}%', f'✓ 30% 时：{g_te[-1]:.1f}%'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('lbl-red', 246, 118,
            bi(f'✗ red decoy: {r_te[0]:.1f}%', f'✗ 走红诱饵：{r_te[0]:.1f}%'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('lbl-zero', 246, 156,
            bi(f'✗ at 0%: {g_te[0]:.1f}%', f'✗ 0% 时：{g_te[0]:.1f}%'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Step 1: Reward is right and training success is ~100%
    s1 = ax.show(1)
    for tid in xt_ids:
        s1[tid] = {'o': 1}
    s1.update({
        'cur-tr': {'o': 1, 'stroke': YELLOW},
        'lbl-tr': {'o': 1, 'fill': YELLOW},
    })
    for i in range(len(pts_tr)):
        s1[f'ptr-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Toy example: the agent is paid only for reaching the flagged tile, which is always red in training. It gets there {g_tr[0]:.1f}% of the time.',
                 f'玩具例子：只有走到带旗的格子才有奖励，训练中它总是红色。智能体 {g_tr[0]:.1f}% 的回合走到了。'), s1)

    # Step 2: Under test shift (blue goal, red decoy) at 0% shuffle, agent chases red decoy 99.1% and reaches goal 0.7%
    s2 = {
        'cur-tr': {'stroke': BLUE}, 'lbl-tr': {'fill': BLUE},
        'pg-0': {'o': 1, 'fill': YELLOW},
        'pr-0': {'o': 1, 'fill': YELLOW},
        'lbl-red': {'o': 1, 'fill': YELLOW},
        'lbl-zero': {'o': 1, 'fill': YELLOW},
    }
    for i in range(len(pts_tr)):
        s2[f'ptr-{i}'] = {'fill': BLUE}
    sc.change(bi(f'In a test the flagged tile is blue and a plain tile is red. The agent reaches the flag only {g_te[0]:.1f}% of the time; it walks to red {r_te[0]:.1f}%.',
                 f'测试时带旗的格子变成蓝色，一个普通格变红。智能体只有 {g_te[0]:.1f}% 的回合走到旗格，{r_te[0]:.1f}% 走向红色格。'), s2)

    # Step 3: 2% color-shuffled training barely breaks the red shortcut
    s3 = {
        'pg-0': {'fill': TEAL}, 'pr-0': {'fill': RED},
        'lbl-red': {'fill': RED}, 'lbl-zero': {'fill': RED},
        'pg-1': {'o': 1, 'fill': YELLOW},
        'pr-1': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Shuffle the colors in just 2% of training episodes and the shortcut stays: it reaches the flag {g_te[1]:.1f}% of the time, red {r_te[1]:.1f}%.',
                 f'只在 2% 的训练回合里打乱颜色，捷径依旧：走到旗格 {g_te[1]:.1f}%，走向红色格 {r_te[1]:.1f}%。'), s3)

    # Step 4: 10% and 30% shuffled colors move weight onto the flag and restore shifted goal success
    s4 = {
        'pr-1': {'fill': RED},
        'cur-red': {'o': 1, 'stroke': RED},
        'pr-2': {'o': 1, 'fill': RED},
        'pr-3': {'o': 1, 'fill': RED},
        'cur-goal': {'o': 1, 'stroke': YELLOW},
        'pg-1': {'fill': YELLOW},
        'pg-2': {'o': 1, 'fill': YELLOW},
        'pg-3': {'o': 1, 'fill': YELLOW},
        'lbl-goal': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Shuffle colors in 10% or 30% of training episodes and the agent learns to follow the flag: it reaches it {g_te[2]:.1f}% and {g_te[3]:.1f}% of the time.',
                 f'在 10% 或 30% 的训练回合里打乱颜色，智能体学会跟着旗走：走到旗格的比例升到 {g_te[2]:.1f}% 和 {g_te[3]:.1f}%。'), s4)

    # Step 5: Scope-preserving takeaway
    s5 = {'cur-goal': {'stroke': TEAL}, 'lbl-goal': {'fill': TEAL}}
    for i in range(len(pts_goal)):
        s5[f'pg-{i}'] = {'fill': TEAL}
    sc.change(bi('In this small example, even a right reward can teach a color shortcut that fails under shift; where diversity helps depends on the toy.',
                 '在这个小例子里，奖励写对了，也可能学成颜色捷径，换了颜色就失灵；要多少变化才够，取决于这个玩具的设定。'), s5)

    return sc


dims['goal-misgeneralization-shift'] = scene_goal_misgeneralization_shift().write(
    OUT, 'goal-misgeneralization-shift'
)
print(json.dumps(dims))
