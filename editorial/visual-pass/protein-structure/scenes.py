import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('protein-structure')
L = int(ns['L'])
CORE = ns['CORE']
TAIL = ns['TAIL']
SEG1 = ns['SEG1']
SEG2 = ns['SEG2']
n_core = len(CORE)
n_tail = len(TAIL)

truth = ns['truth']
pred = ns['pred']
fit_all = ns['fit_all']
fit_core = ns['fit_core']
fit_seg1 = ns['fit_seg1']
rmsd = ns['rmsd']
gdt_ts = ns['gdt_ts']

err_raw = float(rmsd(pred, truth))
err_all = float(rmsd(fit_all, truth))
gdt_all = float(gdt_ts(fit_all, truth))
err_core = float(rmsd(fit_core[CORE], truth[CORE]))
err_tail = float(rmsd(fit_core[TAIL], truth[TAIL]))
err_h1 = float(rmsd(fit_seg1[SEG1], truth[SEG1]))
err_h2 = float(rmsd(fit_seg1[SEG2], truth[SEG2]))
conf_cut = 70

OUT = R / 'public' / 'anim' / 'protein-structure'


def scene_superposition_and_domain_error():
    sc = Scene(bi('Aligning a folded chain and its floppy tail',
                  '蛋白质叠合对齐与局部误差'), h=258)

    # Left panel: 2D projection (x, z) of the 3D C-alpha coordinates with equal aspect scale
    # Include a shifted start view of pred (brought closer than +40 in z so helices stay large and clear)
    # Wait: let's check true pred coordinates in (x, z) so no numbers are distorted!
    all_pts = np.vstack([truth, pred, fit_all, fit_core, fit_seg1])
    x_lo, x_hi = float(all_pts[:, 0].min()) - 4.0, float(all_pts[:, 0].max()) + 4.0
    z_lo, z_hi = float(all_pts[:, 2].min()) - 4.0, float(all_pts[:, 2].max()) + 4.0

    ax_p = Axes(sc, 'axp', x=18, y=34, w=186, h=188,
                xlim=(x_lo, x_hi), ylim=(z_lo, z_hi),
                xticks=[], yticks=[], equal=True, shown=False)

    sc.text('chain-hdr', 110, 22,
            bi(f'{L}-residue backbone', f'{L} 残基主链投影'),
            size=13, color=GREY, weight=700, o=0)

    def xz_pts(arr, idxs):
        return [(ax_p.X(float(arr[i, 0])), ax_p.Y(float(arr[i, 2]))) for i in idxs]

    core_idx = list(range(0, n_core))
    tail_idx = list(range(n_core - 1, L))

    # True structure (core in TEAL, floppy tail in dimmed TEAL)
    sc.polyline('true-core', xz_pts(truth, core_idx), stroke=TEAL, width=2.4, o=0)
    sc.polyline('true-tail', xz_pts(truth, tail_idx), stroke=TEAL, width=1.8, dash='3 3', o=0)

    # Predicted structure (animates smoothly across pred -> fit_all -> fit_core -> fit_seg1!)
    sc.polyline('pred-core', xz_pts(pred, core_idx), stroke=BLUE, width=2.2, o=0)
    sc.polyline('pred-tail', xz_pts(pred, tail_idx), stroke=RED, width=2.0, o=0)

    sc.text('leg-true', 62, 238, bi('— truth', '— 真实结构'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('leg-pred', 158, 238, bi('— predicted', '— 预测结构'),
            size=13, color=BLUE, weight=700, o=0)

    # Right panel: RMSD error bars (Å, lower is better) under each alignment view
    ax_r = Axes(sc, 'axr', x=244, y=42, w=134, h=144,
                xlim=(0, 4), ylim=(0, 6),
                xticks=[], yticks=[0, 2, 4, 6],
                ylabel=bi('error (Å)', '位置偏差 (Å)'), shown=False)

    base_y = ax_r.Y(0)
    bw = 22
    xs = [ax_r.X(0.5), ax_r.X(1.5), ax_r.X(2.5), ax_r.X(3.5)]
    vals = [err_all, err_core, err_h1, err_h2]
    cols = [RED, TEAL, BLUE, PURPLE]
    cats = [
        bi('All', '全链'),
        bi('Core', '核心'),
        bi('H1', '螺旋1'),
        bi('H2', '螺旋2'),
    ]

    for i in range(4):
        yv = ax_r.Y(vals[i])
        sc.rect(f'eb-{i}', xs[i] - bw / 2, base_y, bw, 0, fill=cols[i], rx=3, o=0)
        sc.text(f'ev-{i}', xs[i], yv - 7, f'{vals[i]:.2f}',
                size=13, color=cols[i], weight=700, o=0)
        sc.text(f'ec-{i}', xs[i], base_y + 20, cats[i],
                size=13, color=GREY, weight=700, o=0)

    # Step 1: Unaligned prediction in arbitrary coordinate frame (41.99 A raw RMSD)
    sc.change(bi(f'Invented chain of {L} amino acids. Its prediction sits elsewhere in space, so raw error is {err_raw:.2f} Å (a carbon atom is 1.4 Å wide).',
                 f'虚构的 {L} 个氨基酸组成的链。预测结构摆在空间别处，直接比较的误差是 {err_raw:.2f} Å（一个碳原子约 1.4 Å 宽）。'), {
        'chain-hdr': {'o': 1},
        'true-core': {'o': 0.9}, 'true-tail': {'o': 0.6},
        'pred-core': {'o': 1, 'stroke': YELLOW},
        'pred-tail': {'o': 1, 'stroke': YELLOW},
        'leg-true': {'o': 1}, 'leg-pred': {'o': 1},
    })

    # Step 2: Optimal superposition on all 64 residues -> bad tail pulls fit askew (4.87 A, GDT 66.4)
    y0 = ax_r.Y(vals[0])
    s2 = ax_r.show(1)
    s2.update({
        'pred-core': {'points': pts_str(xz_pts(fit_all, core_idx)), 'stroke': BLUE},
        'pred-tail': {'points': pts_str(xz_pts(fit_all, tail_idx)), 'stroke': YELLOW},
        'ec-0': {'o': 1},
        'eb-0': {'o': 1, 'y': y0, 'height': base_y - y0, 'fill': YELLOW},
        'ev-0': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Slide the prediction to fit all {L} amino acids as well as possible. The bad {n_tail}-acid tail drags the fit: average error {err_all:.2f} Å.',
                 f'移动预测结构，让它尽量贴合全部 {L} 个氨基酸。坏掉的 {n_tail} 个氨基酸的尾巴把整体拖偏：平均误差 {err_all:.2f} Å。'), s2)

    # Step 3: Superpose on the 56 high-confidence (>=70) folded core residues -> 1.37 A core, 13.57 A tail
    y1 = ax_r.Y(vals[1])
    sc.change(bi(f'Fit only the {n_core} folded amino acids. They now match within {err_core:.2f} Å, and the loose tail shows its own {err_tail:.2f} Å error.',
                 f'只对齐折叠好的 {n_core} 个氨基酸。它们的误差降到 {err_core:.2f} Å，松散的尾巴自己的误差是 {err_tail:.2f} Å。'), {
        'eb-0': {'fill': RED}, 'ev-0': {'fill': RED},
        'pred-core': {'points': pts_str(xz_pts(fit_core, core_idx)), 'stroke': YELLOW},
        'pred-tail': {'points': pts_str(xz_pts(fit_core, tail_idx)), 'stroke': RED, 'o': 0.45},
        'ec-1': {'o': 1},
        'eb-1': {'o': 1, 'y': y1, 'height': base_y - y1, 'fill': YELLOW},
        'ev-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Superpose on helix 1 alone -> 0.66 A on helix 1 vs 2.48 A on helix 2 (7-degree turn hinge error)
    y2, y3 = ax_r.Y(vals[2]), ax_r.Y(vals[3])
    sc.change(bi(f'Fit on the first helix (H1) alone: {err_h1:.2f} Å off. The second (H2) is {err_h2:.2f} Å off: each helix is fine, but the angle between them is wrong.',
                 f'只对齐第一条螺旋（H1）：误差 {err_h1:.2f} Å。第二条（H2）的误差是 {err_h2:.2f} Å：每条螺旋本身没问题，两条之间的角度错了。'), {
        'eb-1': {'fill': TEAL}, 'ev-1': {'fill': TEAL},
        'pred-core': {'points': pts_str(xz_pts(fit_seg1, core_idx)), 'stroke': YELLOW},
        'ec-2': {'o': 1}, 'ec-3': {'o': 1},
        'eb-2': {'o': 1, 'y': y2, 'height': base_y - y2, 'fill': YELLOW},
        'ev-2': {'o': 1, 'fill': YELLOW},
        'eb-3': {'o': 1, 'y': y3, 'height': base_y - y3, 'fill': YELLOW},
        'ev-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway (show clean core superposition in final frame)
    sc.change(bi('In this toy, a few bad tail residues made the whole chain look worse, and two good helices can still sit at the wrong angle.',
                 '在这个玩具例子里，尾巴上几个坏的氨基酸让整条链显得更差；两条本身没问题的螺旋之间，角度仍可能是错的。'), {
        'pred-core': {'points': pts_str(xz_pts(fit_core, core_idx)), 'stroke': BLUE},
        'eb-2': {'fill': BLUE}, 'ev-2': {'fill': BLUE},
        'eb-3': {'fill': PURPLE}, 'ev-3': {'fill': PURPLE},
    })

    return sc


dims = {'superposition-and-domain-error': scene_superposition_and_domain_error().write(OUT, 'superposition-and-domain-error')}
print(json.dumps(dims))
