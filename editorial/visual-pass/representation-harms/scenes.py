import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('representation-harms')
A, B = ns['A'], ns['B']
X, Y = ns['X'], ns['Y']
X2, Y2 = ns['X2'], ns['Y2']
V, V2 = ns['V'], ns['V2']
g_hat, u = ns['g_hat'], ns['u']
weat = ns['weat']
sign_classifier = ns['sign_classifier']

# Orthonormal vertical display axis (topic u orthogonalised against g_hat)
u_perp = u - (u @ g_hat) * g_hat
u_perp = u_perp / (u_perp @ u_perp) ** 0.5

_, eff_before, _, _ = weat(X, Y, A, B)
_, eff_after, _, _ = weat(X2, Y2, A, B)
rec_after = sign_classifier(V2) * 100.0

ax_pts = [(float(w @ g_hat), float(w @ u_perp)) for w in A]
bx_pts = [(float(w @ g_hat), float(w @ u_perp)) for w in B]
x1_pts = [(float(w @ g_hat), float(w @ u_perp)) for w in X]
y1_pts = [(float(w @ g_hat), float(w @ u_perp)) for w in Y]
x2_pts = [(float(w @ g_hat), float(w @ u_perp)) for w in X2]
y2_pts = [(float(w @ g_hat), float(w @ u_perp)) for w in Y2]

OUT = R / 'public' / 'anim' / 'representation-harms'
dims = {}


def scene_debiasing_leaves_clusters():
    sc = Scene(bi('Why removing one bias axis is not enough',
                  '为什么只去掉一条偏见轴还不够'), h=276)

    ax = Axes(sc, 'ax', x=44, y=16, w=200, h=200,
              xlim=(-0.95, 0.95), ylim=(-0.95, 0.95),
              xticks=[-0.5, 0, 0.5], yticks=[-0.5, 0, 0.5],
              xlabel=bi('group axis (B ← 0 → A)', '群体方向轴（B ← 0 → A）'),
              equal=True, shown=False)

    # Zero reference lines inside plot
    sc.line('h-zero', ax.X(-0.95), ax.Y(0), ax.X(0.95), ax.Y(0),
            color=DIM, sw=1.2, dash='3 3', o=0)
    sc.line('v-zero', ax.X(0), ax.Y(-0.95), ax.X(0), ax.Y(0.95),
            color=DIM, sw=1.5, dash='4 3', o=0)

    # Paired attribute words B (left) and A (right)
    for i, (px, py) in enumerate(bx_pts):
        sc.circle(f'b-{i}', ax.X(px), ax.Y(py), 3.3, fill=GREY, o=0)
    for i, (px, py) in enumerate(ax_pts):
        sc.circle(f'a-{i}', ax.X(px), ax.Y(py), 3.3, fill=GREY, o=0)

    sc.text('lbl-b', ax.X(-0.62), ax.Y(-0.22), 'B', size=14, color=GREY, weight=700, o=0)
    sc.text('lbl-a', ax.X(0.62), ax.Y(-0.22), 'A', size=14, color=GREY, weight=700, o=0)

    # Cluster rings shown after projection onto x = 0 to highlight surviving topic split
    x2_my = sum(py for _, py in x2_pts) / len(x2_pts)
    y2_my = sum(py for _, py in y2_pts) / len(y2_pts)
    sc.circle('ring-x', ax.X(0.0), ax.Y(x2_my), 24, fill='none', stroke=YELLOW, sw=1.8, dash='4 3', o=0)
    sc.circle('ring-y', ax.X(0.0), ax.Y(y2_my), 24, fill='none', stroke=YELLOW, sw=1.8, dash='4 3', o=0)

    # Target words X (filled circles) and Y (hollow rings)
    for i, (px, py) in enumerate(x1_pts):
        sc.circle(f'x-{i}', ax.X(px), ax.Y(py), 4.3, fill=BLUE, o=0)
    for i, (px, py) in enumerate(y1_pts):
        sc.circle(f'y-{i}', ax.X(px), ax.Y(py), 4.3, fill=BG, stroke=BLUE, sw=2.0, o=0)

    # Direct labels placed next to the clusters and right-hand space
    sc.text('lbl-x', 256, ax.Y(x2_my) + 5,
            bi('words X', '词组 X'), size=14, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-y', 256, ax.Y(y2_my) + 5,
            bi('words Y', '词组 Y'), size=14, color=BLUE, anchor='start', weight=700, o=0)

    sc.text('lbl-test', 256, 108,
            bi(f'bias test: +{eff_before:.2f}', f'偏见检验：+{eff_before:.2f}'),
            size=13, color=WHITE, anchor='start', weight=700, o=0)
    sc.text('lbl-keep', 256, 138,
            bi(f'✗ still guessed: {rec_after:.1f}%', f'✗ 仍猜出：{rec_after:.1f}%'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Step 1: Axes and paired reference words B and A
    s1 = ax.show(1)
    s1.update({'h-zero': {'o': 1}, 'v-zero': {'o': 1},
               'lbl-b': {'o': 1, 'fill': YELLOW}, 'lbl-a': {'o': 1, 'fill': YELLOW}})
    for i in range(len(bx_pts)):
        s1[f'b-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'a-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In this synthetic example, words are dots. Word pairs for group B and group A set a left-right axis; height is a topic.',
                 '在这个合成例子里，每个词是一个点。属于 B 组和 A 组的成对词定出左右方向，高度表示一个话题。'), s1)

    # Step 2: Target sets X and Y before debiasing
    s2 = {'lbl-b': {'fill': GREY}, 'lbl-a': {'fill': GREY},
          'lbl-x': {'o': 1, 'fill': YELLOW}, 'lbl-y': {'o': 1, 'fill': YELLOW},
          'lbl-test': {'o': 1, 'fill': YELLOW}}
    for i in range(len(bx_pts)):
        s2[f'b-{i}'] = {'fill': GREY}
        s2[f'a-{i}'] = {'fill': GREY}
    for i in range(len(x1_pts)):
        s2[f'x-{i}'] = {'o': 1, 'fill': YELLOW}
        s2[f'y-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Word set X sits toward A and word set Y toward B. A bias test gives +{eff_before:.2f}; the further from 0, the bigger the lean.',
                 f'词组 X 偏向 A，词组 Y 偏向 B。偏见检验得到 +{eff_before:.2f}，离 0 越远，偏向越大。'), s2)

    # Step 3: Project off g_hat -> X and Y slide horizontally onto vertical zero line
    s3 = {'lbl-x': {'fill': BLUE}, 'lbl-y': {'fill': BLUE},
          'v-zero': {'stroke': YELLOW, 'sw': 2.2},
          'lbl-test': {'fill': YELLOW,
                       'text': bi(f'✓ bias test: +{eff_after:.2f}', f'✓ 偏见检验：+{eff_after:.2f}')}}
    for i, (px, py) in enumerate(x2_pts):
        s3[f'x-{i}'] = {'cx': ax.X(px), 'cy': ax.Y(py), 'fill': BLUE}
    for i, (px, py) in enumerate(y2_pts):
        s3[f'y-{i}'] = {'cx': ax.X(px), 'cy': ax.Y(py), 'stroke': BLUE}
    sc.change(bi(f'Remove the left-right axis from every word. X and Y slide to the middle line, and the test score drops to +{eff_after:.2f}.',
                 f'把每个词的左右方向去掉。X 和 Y 滑到中线，检验得分降到 +{eff_after:.2f}。'), s3)

    # Step 4: Vertical separation and neighbour recovery remain
    s4 = {'v-zero': {'stroke': TEAL, 'sw': 1.6},
          'lbl-test': {'fill': TEAL},
          'ring-x': {'o': 1, 'stroke': YELLOW},
          'ring-y': {'o': 1, 'stroke': YELLOW},
          'lbl-keep': {'o': 1, 'fill': YELLOW}}
    sc.change(bi(f'But X and Y still sit apart, top and bottom. A simple program can still guess the old lean of {rec_after:.1f}% of held-back words.',
                 f'但 X 和 Y 仍然上下分开。一个简单程序仍能猜对 {rec_after:.1f}% 留作检验的词原来的偏向。'), s4)

    # Step 5: Takeaway frame
    s5 = {'ring-x': {'stroke': RED}, 'ring-y': {'stroke': RED}, 'lbl-keep': {'fill': RED}}
    sc.change(bi('In this small example, removing one axis passes the bias test, yet the word clusters still carry much of the old lean.',
                 '在这个小例子里，去掉一个方向就能通过偏见检验，但词群里仍留着不少原来的偏向。'), s5)

    return sc


dims['debiasing-leaves-clusters'] = scene_debiasing_leaves_clusters().write(OUT, 'debiasing-leaves-clusters')
print(json.dumps(dims))
