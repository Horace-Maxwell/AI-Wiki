import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('genetic-programming')
run_gp = ns['run']
CLEAN, NOISY = ns['CLEAN'], ns['NOISY']

floor_err = float(np.sum(np.abs(CLEAN - NOISY)))
_, hist_a = run_gp(1)
_, hist_b = run_gp(1, max_size=25)
_, hist_c = run_gp(1, parsimony=0.02)

gens = [h[0] for h in hist_a]
err_a = [h[1] for h in hist_a]
sz_a = [h[2] for h in hist_a]
err_b = [h[1] for h in hist_b]
sz_b = [h[2] for h in hist_b]
err_c = [h[1] for h in hist_c]
sz_c = [h[2] for h in hist_c]

pop_sz = 200
max_nodes = 25
fee_c = 0.02
gen_end = gens[-1]
gen_hit = 10

e0, s0 = err_a[0], sz_a[0]
ea_end, sa_end = err_a[-1], sz_a[-1]
eb_end, sb_end = err_b[-1], sz_b[-1]
ec_end, sc_end = err_c[-1], sz_c[-1]

assert (round(floor_err, 3), round(sa_end, 1), round(sb_end, 1), round(sc_end, 1)) == (0.688, 278.1, 14.8, 33.5)

OUT = R / 'public' / 'anim' / 'genetic-programming'


def scene_tree_bloat_vs_size_control():
    sc = Scene(bi('Curbing program bloat while fitting a curve',
                  '拟合公式时抑制程序树的膨胀'), h=264)

    ax_e = Axes(sc, 'axe', x=38, y=28, w=130, h=144,
                xlim=(0, 30), ylim=(0, 6.6),
                xticks=[0, 15, 30], yticks=[0, 2, 4, 6],
                xlabel=bi('generation', '代数'),
                ylabel=bi('best error', '最小误差'), shown=False)

    ax_s = Axes(sc, 'axs', x=212, y=28, w=116, h=144,
                xlim=(0, 30), ylim=(0, 300),
                xticks=[0, 15, 30], yticks=[0, 100, 200, 300],
                xlabel=bi('generation', '代数'),
                ylabel=bi('mean nodes', '平均节点数'), shown=False)

    # True formula noise-floor line on error chart
    sc.line('fl-ln', ax_e.X(0), ax_e.Y(floor_err), ax_e.X(30), ax_e.Y(floor_err),
            stroke=DIM, width=1.5, dash='3 3', o=0)

    # Generation-0 starting dots
    sc.circle('p0-e', ax_e.X(0), ax_e.Y(e0), 4.5, fill=BLUE, o=0)
    sc.circle('p0-s', ax_s.X(0), ax_s.Y(s0), 4.5, fill=BLUE, o=0)

    # Polylines for A (no limit), B (25-node cap), C (size fee)
    sc.polyline('ce-a', ax_e.pts(gens, err_a), stroke=RED, width=2.3, o=0)
    sc.polyline('cs-a', ax_s.pts(gens, sz_a), stroke=RED, width=2.3, o=0)
    sc.circle('pa-e', ax_e.X(30), ax_e.Y(ea_end), 4.2, fill=RED, o=0)
    sc.circle('pa-s', ax_s.X(30), ax_s.Y(sa_end), 4.2, fill=RED, o=0)

    sc.polyline('ce-b', ax_e.pts(gens, err_b), stroke=TEAL, width=2.5, o=0)
    sc.polyline('cs-b', ax_s.pts(gens, sz_b), stroke=TEAL, width=2.5, o=0)
    sc.circle('pb-e', ax_e.X(30), ax_e.Y(eb_end), 4.2, fill=TEAL, o=0)
    sc.circle('pb-s', ax_s.X(30), ax_s.Y(sb_end), 4.2, fill=TEAL, o=0)

    sc.polyline('ce-c', ax_e.pts(gens, err_c), stroke=BLUE, width=2.2, o=0)
    sc.polyline('cs-c', ax_s.pts(gens, sz_c), stroke=BLUE, width=2.2, o=0)
    sc.circle('pc-s', ax_s.X(30), ax_s.Y(sc_end), 4.2, fill=BLUE, o=0)

    # End labels beside right chart (x = 335..388)
    sc.text('lb-a', 335, 44, f'{sa_end:.1f} ✗', size=13, fill=RED, anchor='start', weight=700, o=0)
    sc.text('lb-c', 335, 148, f'{sc_end:.1f}', size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.text('lb-b', 335, 169, f'{sb_end:.1f} ✓', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Floor label inside open upper-right of left chart
    sc.text('lb-fl', 124, 62, bi(f'floor {floor_err:.3f}', f'下限 {floor_err:.3f}'),
            size=13, fill=GREY, weight=600, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('Curbing tree bloat helps find compact formulas here',
               '在此测试中，抑制程序树膨胀有助于找到紧凑公式'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Start at generation 0
    s1 = {**ax_e.show(1), **ax_s.show(1)}
    s1.update({
        'fl-ln': {'o': 1}, 'lb-fl': {'o': 1},
        'p0-e': {'o': 1, 'fill': YELLOW},
        'p0-s': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On this synthetic noisy curve (true-formula error {floor_err:.3f}), {pop_sz} random formula trees start at error {e0:.2f} and {s0:.1f} nodes.',
                 f'在这条合成含噪曲线（真实公式误差 {floor_err:.3f}）上，{pop_sz} 棵随机公式树从误差 {e0:.2f}、均长 {s0:.1f} 节点起步。'), s1)

    # Step 2: No size limit -> bloat to 278.1 nodes, error stuck at 1.135
    sc.change(bi(f'With no size limit, trees swell to {sa_end:.1f} nodes by generation {gen_end} (bloat), while best error stalls at {ea_end:.3f}.',
                 f'不设规模限制时，到第 {gen_end} 代树暴涨到平均 {sa_end:.1f} 个节点（膨胀），最小误差却停在 {ea_end:.3f}。'), {
        'p0-e': {'fill': GREY}, 'p0-s': {'fill': GREY},
        'ce-a': {'o': 1, 'stroke': YELLOW}, 'cs-a': {'o': 1, 'stroke': YELLOW},
        'pa-e': {'o': 1, 'fill': YELLOW}, 'pa-s': {'o': 1, 'fill': YELLOW},
        'lb-a': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 25-node cap -> 14.8 nodes, hits 0.688 by gen 10
    sc.change(bi(f'Capping new trees at {max_nodes} nodes keeps average size at {sb_end:.1f} and hits the {floor_err:.3f} floor by generation {gen_hit}.',
                 f'把新树限制在 {max_nodes} 节点以内后，平均规模保持在 {sb_end:.1f}，第 {gen_hit} 代就达到 {floor_err:.3f} 下限。'), {
        'ce-a': {'stroke': RED}, 'cs-a': {'stroke': RED},
        'pa-e': {'fill': RED}, 'pa-s': {'fill': RED}, 'lb-a': {'fill': RED},
        'ce-b': {'o': 1, 'stroke': YELLOW}, 'cs-b': {'o': 1, 'stroke': YELLOW},
        'pb-e': {'o': 1, 'fill': YELLOW}, 'pb-s': {'o': 1, 'fill': YELLOW},
        'lb-b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Small node fee (0.02) -> 33.5 nodes, also hits 0.688
    sc.change(bi(f'Adding a small fee of {fee_c} per node in selection also reaches {floor_err:.3f}, holding average size to {sc_end:.1f} nodes.',
                 f'在选择中给每个节点加 {fee_c} 的小额罚分，同样达到 {floor_err:.3f}，并把平均规模控在 {sc_end:.1f}。'), {
        'ce-b': {'stroke': TEAL}, 'cs-b': {'stroke': TEAL},
        'pb-e': {'fill': TEAL}, 'pb-s': {'fill': TEAL}, 'lb-b': {'fill': TEAL},
        'ce-c': {'o': 1, 'stroke': YELLOW}, 'cs-c': {'o': 1, 'stroke': YELLOW},
        'pc-s': {'o': 1, 'fill': YELLOW}, 'lb-c': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway (keep scope + seed caveat)
    sc.change(bi('In this small run, curbing tree bloat helps find a compact formula—though caps and fees can still miss on other runs.',
                 '在这个小例子里，控制树膨胀有助于找到紧凑公式；但在其他运行中，上限与罚分也可能错失真解。'), {
        'ce-c': {'stroke': BLUE}, 'cs-c': {'stroke': BLUE},
        'pc-s': {'fill': BLUE}, 'lb-c': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims = {'tree-bloat-vs-size-control': scene_tree_bloat_vs_size_control().write(OUT, 'tree-bloat-vs-size-control')}
print(json.dumps(dims))
