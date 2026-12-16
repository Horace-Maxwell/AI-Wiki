import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('do-calculus')
obs = ns['obs']
truth = ns['truth']
adjusted = ns['adjusted']
derived = ns['derived']

true_v = round(float(truth[1] - truth[0]), 2)
naive_v = round(float(ns['naive']), 2)
adj_w_v = round(float(adjusted(obs, ['W'])), 2)
der_v = round(float(derived(obs, 1, 1) - derived(obs, 0, 1)), 2)

OUT = R / 'public' / 'anim' / 'do-calculus'


def node_box(sc, nid, cx, cy, label, stroke=GREY, dashed=False, w=32):
    sc.rect(f'{nid}-ring', cx - w / 2 - 4, cy - 16, w + 8, 32, fill='none', stroke=YELLOW, sw=2.0, rx=8, o=0)
    extra = {'dash': '3 3'} if dashed else {}
    sc.rect(f'{nid}-b', cx - w / 2, cy - 12, w, 24, fill='#172136', stroke=stroke, sw=1.6, rx=6, o=0, **extra)
    sc.text(f'{nid}-t', cx, cy + 5, label, size=14, color=WHITE, weight=700, o=0)


def scene_do_calculus_graph_surgery():
    sc = Scene(bi('Cutting arrows step by step to remove do',
                  '按图删边，逐步化为数据公式'), h=268)

    sc.text('stage-lbl', 200, 18,
            bi('Query: intervention on X', '目标：求人为设定 X 的效应'),
            size=13, color=WHITE, weight=700, o=0)

    # Hidden U1(132, 46), U2(268, 46); Observed W(68, 130) -> Z(156, 130) -> X(244, 130) -> Y(332, 130)
    node_box(sc, 'nu1', 132, 46, 'U_1', stroke=PURPLE, dashed=True, w=34)
    node_box(sc, 'nu2', 268, 46, 'U_2', stroke=PURPLE, dashed=True, w=34)
    node_box(sc, 'nw', 68, 130, 'W', stroke=BLUE, w=30)
    node_box(sc, 'nz', 156, 130, 'Z', stroke=BLUE, w=30)
    node_box(sc, 'nx', 244, 130, 'X', stroke=BLUE, w=30)
    node_box(sc, 'ny', 332, 130, 'Y', stroke=TEAL, w=30)

    sc.arrow('eu1-w', 121, 60, 80, 115, color=PURPLE, sw=1.9, dash='4 3', o=0)
    sc.arrow('eu1-x', 146, 60, 231, 116, color=PURPLE, sw=1.9, dash='4 3', o=0)
    sc.arrow('eu2-w', 250, 56, 86, 120, color=PURPLE, sw=1.9, dash='4 3', o=0)
    sc.arrow('eu2-y', 279, 60, 320, 115, color=PURPLE, sw=1.9, dash='4 3', o=0)

    sc.arrow('ew-z', 85, 130, 139, 130, color=BLUE, sw=2.2, o=0)
    sc.arrow('ez-x', 173, 130, 227, 130, color=BLUE, sw=2.2, o=0)
    sc.arrow('ex-y', 261, 130, 315, 130, color=TEAL, sw=2.4, o=0)

    # Cut markers for graph surgery tests
    sc.text('cut-wz', 112, 123, '✕', size=13, color=YELLOW, weight=700, o=0)
    sc.text('cut-zx', 200, 123, '✕', size=13, color=YELLOW, weight=700, o=0)
    sc.text('cut-xy', 288, 123, '✕', size=13, color=YELLOW, weight=700, o=0)

    # Bottom estimated effect gauge
    ax = Axes(sc, 'ax', x=44, y=202, w=252, h=20,
              xlim=(0, 0.42), ylim=(0, 1),
              xticks=[0, 0.1, 0.2, 0.3, 0.4], yticks=[],
              xlabel=bi('Estimated effect of X on Y', 'X 对 Y 的估计效应'), shown=False)

    x0 = ax.X(0)
    sc.rect('ebar', x0, 205, ax.X(naive_v) - x0, 14, fill=RED, rx=3, o=0)
    sc.line('tline', ax.X(true_v), 196, ax.X(true_v), 226, color=TEAL, sw=1.8, dash='3 3', o=0)
    sc.text('tlbl', ax.X(true_v), 189,
            bi(f'true +{true_v:.2f}', f'真值 +{true_v:.2f}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('eval', ax.X(naive_v) + 8, 217,
            f'✗ +{naive_v:.2f}', size=14, color=RED, anchor='start', weight=700, o=0)

    # Step 1: Standard adjustment fails (+0.36 raw, +0.27 adjusting for W)
    s1 = ax.show(1)
    for n in ('nu1', 'nu2', 'nw', 'nz', 'nx', 'ny'):
        s1[f'{n}-b'] = {'o': 1}
        s1[f'{n}-t'] = {'o': 1}
    for e in ('eu1-w', 'eu1-x', 'eu2-w', 'eu2-y', 'ew-z', 'ez-x', 'ex-y'):
        s1[e] = {'o': 1}
    s1.update({
        'stage-lbl': {'o': 1},
        'tline': {'o': 1}, 'tlbl': {'o': 1},
        'ebar': {'o': 1, 'fill': YELLOW}, 'eval': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up example: hidden causes leave no back-door or front-door shortcut. Raw comparison gives +{naive_v:.2f} (true +{true_v:.2f}); fixing W gives +{adj_w_v:.2f}.',
                 f'虚构例子：两个隐藏原因使后门与前门公式都失效：直接比较得 +{naive_v:.2f}（真值 +{true_v:.2f}），固定 W 也偏到 +{adj_w_v:.2f}。'), s1)

    # Step 2: Rule 3 — cut arrows into X and Z -> Z isolated -> add action on Z
    sc.change(bi('Rule 3 test: cut arrows into X and Z. Node Z is now isolated from Y, so we can introduce an action on Z.',
                 '规则 3 检验：删去指向 X 和 Z 的箭头。此时 Z 与 Y 完全隔开，可引入对 Z 的辅助干预。'), {
        'ebar': {'fill': RED}, 'eval': {'fill': RED},
        'stage-lbl': {'text': bi('Rule 3: add action on Z', '规则 3：引入对 Z 的干预'), 'fill': YELLOW},
        'nz-ring': {'o': 1, 'stroke': YELLOW},
        'ew-z': {'stroke': DIM, 'dash': '3 3'}, 'cut-wz': {'o': 1, 'fill': YELLOW},
        'ez-x': {'stroke': DIM, 'dash': '3 3'}, 'cut-zx': {'o': 1, 'fill': YELLOW},
        'eu1-x': {'stroke': DIM},
    })

    # Step 3: Rule 2 — cut into Z and out of X -> collider W stays closed -> turn setting X into seeing X
    sc.change(bi('Rule 2 test: cut into Z and out of X. Collider W stays closed, turning the action on X into plain observed X.',
                 '规则 2 检验：删去入 Z 与出 X 的箭头。碰撞节点 W 保持阻断，把对 X 的干预化为普通观测。'), {
        'stage-lbl': {'text': bi('Rule 2: swap action on X for data', '规则 2：对 X 的干预化为观测'), 'fill': YELLOW},
        'nz-ring': {'stroke': BLUE},
        'nx-ring': {'o': 1, 'stroke': YELLOW},
        'ez-x': {'stroke': BLUE, 'dash': ''}, 'cut-zx': {'o': 0},
        'eu1-x': {'stroke': PURPLE},
        'ex-y': {'stroke': DIM, 'dash': '3 3'}, 'cut-xy': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Remove remaining action on Z via W -> pure data formula hits +0.30
    sc.change(bi(f'Finally, observed W blocks Z\'s back-door path, removing the last intervention and hitting +{der_v:.2f}.',
                 f'最后利用已观测的 W 阻断 Z 的后门路径，消去剩余干预，纯数据公式精确命中 +{der_v:.2f}。'), {
        'stage-lbl': {'text': bi('No do left: observed-data formula', '干预全部消去：纯观测数据公式'), 'fill': YELLOW},
        'nz-ring': {'o': 0}, 'nx-ring': {'o': 0},
        'nw-ring': {'o': 1, 'stroke': YELLOW},
        'ew-z': {'stroke': BLUE, 'dash': ''}, 'cut-wz': {'o': 0},
        'ex-y': {'stroke': TEAL, 'dash': ''}, 'cut-xy': {'o': 0},
        'ebar': {'width': ax.X(der_v) - x0, 'fill': YELLOW},
        'eval': {'x': ax.X(der_v) + 8, 'text': f'✓ +{der_v:.2f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Each rule checks a cut graph; when a sequence removes every intervention, data alone identify the effect.',
                 '每条规则都在删边图上检验独立性；只要一步步消去所有干预记号，观测数据就能算出因果效应。'), {
        'stage-lbl': {'fill': TEAL},
        'nw-ring': {'stroke': TEAL},
        'ebar': {'fill': TEAL}, 'eval': {'fill': TEAL},
    })

    return sc


dims = {'do-calculus-graph-surgery': scene_do_calculus_graph_surgery().write(OUT, 'do-calculus-graph-surgery')}
print(json.dumps(dims))
