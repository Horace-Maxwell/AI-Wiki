import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('frontdoor-adjustment')
obs = ns['obs']
P = ns['P']
cond = ns['cond']
front_door = ns['front_door']
joint = ns['joint']
model = ns['model']

true_v = round(float(P(joint(model(), 1), Y=1) - P(joint(model(), 0), Y=1)), 2)
naive_v = round(float(cond(obs, 1, X=1) - cond(obs, 1, X=0)), 2)
adj_z_v = round(float(sum((cond(obs, 1, X=1, M=m) - cond(obs, 1, X=0, M=m)) * P(obs, M=m) for m in (0, 1))), 2)

pz_x0 = float(P(obs, M=1, X=0) / P(obs, X=0))
pz_x1 = float(P(obs, M=1, X=1) / P(obs, X=1))
step1_v = round(pz_x1 - pz_x0, 2)

py_z0 = float(sum(cond(obs, 1, M=0, X=xp) * P(obs, X=xp) for xp in (0, 1)))
py_z1 = float(sum(cond(obs, 1, M=1, X=xp) * P(obs, X=xp) for xp in (0, 1)))
step2_v = round(py_z1 - py_z0, 2)

fd_v = round(float(front_door(obs, 1) - front_door(obs, 0)), 2)

OUT = R / 'public' / 'anim' / 'frontdoor-adjustment'


def node_box(sc, nid, cx, cy, label, stroke=GREY, dashed=False, w=30):
    sc.rect(f'{nid}-ring', cx - w / 2 - 4, cy - 16, w + 8, 32, fill='none', stroke=YELLOW, sw=2.0, rx=8, o=0)
    extra = {'dash': '3 3'} if dashed else {}
    sc.rect(f'{nid}-b', cx - w / 2, cy - 12, w, 24, fill='#172136', stroke=stroke, sw=1.6, rx=6, o=0, **extra)
    sc.text(f'{nid}-t', cx, cy + 5, label, size=14, color=WHITE, weight=700, o=0)


def scene_frontdoor_two_steps():
    sc = Scene(bi('Going around a hidden cause in two steps',
                  '分两步绕过隐藏的共同原因'), h=264)

    node_box(sc, 'nu', 200, 36, 'U ?', stroke=PURPLE, dashed=True, w=40)
    node_box(sc, 'nx', 76, 122, 'X', stroke=BLUE)
    node_box(sc, 'nz', 200, 122, 'Z', stroke=TEAL)
    node_box(sc, 'ny', 324, 122, 'Y', stroke=TEAL)

    sc.arrow('eu-x', 180, 46, 92, 108, color=PURPLE, sw=2.0, dash='4 3', o=0)
    sc.arrow('eu-y', 220, 46, 308, 108, color=PURPLE, sw=2.0, dash='4 3', o=0)
    sc.arrow('ex-z', 93, 122, 182, 122, color=TEAL, sw=2.4, o=0)
    sc.arrow('ez-y', 217, 122, 306, 122, color=TEAL, sw=2.4, o=0)

    sc.text('w1', 138, 146, f'+{step1_v:.2f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('w2', 262, 146, f'×{step2_v:.2f}', size=13, color=TEAL, weight=700, o=0)

    ax = Axes(sc, 'ax', x=44, y=200, w=252, h=20,
              xlim=(0, 0.6), ylim=(0, 1),
              xticks=[0, 0.2, 0.4, 0.6], yticks=[],
              xlabel=bi('Estimated effect of X on Y', 'X 对 Y 的估计效应'), shown=False)

    x0 = ax.X(0)
    sc.rect('ebar', x0, 203, ax.X(naive_v) - x0, 14, fill=RED, rx=3, o=0)
    sc.line('tline', ax.X(true_v), 194, ax.X(true_v), 224, color=TEAL, sw=1.8, dash='3 3', o=0)
    sc.text('tlbl', ax.X(true_v), 187,
            bi(f'true +{true_v:.2f}', f'真值 +{true_v:.2f}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('eval', ax.X(naive_v) + 8, 215,
            f'✗ +{naive_v:.2f}', size=14, color=RED, anchor='start', weight=700, o=0)

    # Step 1: Unmeasured U confounds X and Y -> naive +0.53 vs true +0.35
    s1 = ax.show(1)
    for n in ('nu', 'nx', 'nz', 'ny'):
        s1[f'{n}-b'] = {'o': 1}
        s1[f'{n}-t'] = {'o': 1}
    s1.update({
        'nu-b': {'o': 1, 'stroke': YELLOW},
        'eu-x': {'o': 1, 'stroke': YELLOW}, 'eu-y': {'o': 1, 'stroke': YELLOW},
        'ex-z': {'o': 1}, 'ez-y': {'o': 1},
        'tline': {'o': 1}, 'tlbl': {'o': 1},
        'ebar': {'o': 1, 'fill': YELLOW}, 'eval': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this synthetic example, hidden U affects both X and Y, inflating the raw X–Y comparison to +{naive_v:.2f} (true effect +{true_v:.2f}).',
                 f'在这个合成例子里，隐藏的 U 同时影响 X 和 Y，把直接比较夸大到 +{naive_v:.2f}（真实效应为 +{true_v:.2f}）。'), s1)

    # Step 2: Plain adjustment for Z fails (+0.18)
    sc.change(bi(f'Simply holding middle step Z fixed blocks X\'s forward effect and leaves only U\'s +{adj_z_v:.2f} bias.',
                 f'若直接固定中间变量 Z，反而挡住 X 的正向作用，只剩下 U 造成的 +{adj_z_v:.2f} 偏差。'), {
        'nu-b': {'stroke': PURPLE}, 'eu-x': {'stroke': PURPLE}, 'eu-y': {'stroke': PURPLE},
        'nz-ring': {'o': 1, 'stroke': YELLOW},
        'ex-z': {'stroke': DIM, 'dash': '3 3'}, 'ez-y': {'stroke': DIM, 'dash': '3 3'},
        'ebar': {'width': ax.X(adj_z_v) - x0, 'fill': YELLOW},
        'eval': {'x': ax.X(adj_z_v) + 8, 'text': f'✗ +{adj_z_v:.2f}', 'fill': YELLOW},
    })

    # Step 3: Front-door stage 1 — measure X -> Z (+0.70)
    sc.change(bi(f'Instead go in two steps. First, U does not push Z, so X\'s +{step1_v:.2f} boost to Z is unconfounded.',
                 f'正确做法分两步：首先 U 不直接影响 Z，因此 X 对 Z 的 +{step1_v:.2f} 推动没有混杂。'), {
        'nz-ring': {'o': 0},
        'ex-z': {'stroke': YELLOW, 'dash': '', 'sw': 2.8},
        'ez-y': {'stroke': TEAL, 'dash': ''},
        'w1': {'o': 1, 'fill': YELLOW},
        'ebar': {'fill': RED}, 'eval': {'fill': RED},
    })

    # Step 4: Front-door stage 2 — measure Z -> Y adjusting for X (x0.50) and chain -> +0.35
    sc.change(bi(f'Second, holding X fixed blocks Z\'s back-door path through U, giving Z → Y (+{step2_v:.2f}); chaining gives +{fd_v:.2f}.',
                 f'第二步固定 X 以阻断 Z 经由 U 的后门路径，测得 Z → Y 为 +{step2_v:.2f}；两步相乘还原 +{fd_v:.2f}。'), {
        'ex-z': {'stroke': TEAL, 'sw': 2.4}, 'w1': {'fill': TEAL},
        'nx-ring': {'o': 1, 'stroke': YELLOW},
        'eu-x': {'stroke': DIM},
        'ez-y': {'stroke': YELLOW, 'sw': 2.8},
        'w2': {'o': 1, 'fill': YELLOW},
        'ebar': {'width': ax.X(fd_v) - x0, 'fill': YELLOW},
        'eval': {'x': ax.X(fd_v) + 8, 'text': f'✓ +{fd_v:.2f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('When an unconfounded middle step carries the whole effect, chaining its two halves bypasses a hidden cause.',
                 '当不受混杂的中间环节承载全部效应时，把前后两段串联起来就能绕过隐藏的共同原因。'), {
        'nx-ring': {'stroke': TEAL},
        'ez-y': {'stroke': TEAL, 'sw': 2.4}, 'w2': {'fill': TEAL},
        'ebar': {'fill': TEAL}, 'eval': {'fill': TEAL},
    })

    return sc


dims = {'frontdoor-two-steps': scene_frontdoor_two_steps().write(OUT, 'frontdoor-two-steps')}
print(json.dumps(dims))
