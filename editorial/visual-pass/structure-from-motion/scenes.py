import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('structure-from-motion')
d = ns['demo']()

n_tracks = int(d['input_tracks'])             # 24
n_inliers = int(d['essential_inliers'])       # 20
n_bad_kept = int(d['wrong_matches_retained']) # 0
n_obs = int(d['bundle_observations'])         # 57
rmse_before = float(d['pixel_coordinate_rmse_before']) # 6.241...
rmse_after = float(d['pixel_coordinate_rmse_after'])   # 0.120...
n_steps = int(d['accepted_bundle_steps'])     # 16
losses = [float(v) for v in d['bundle_robust_losses']]
loss0, loss_end = losses[0], losses[-1]
# the curve is flat from here on; the count of later tiny steps depends on floating-point noise
shown = losses[:12]
assert abs(shown[-1] - losses[-1]) < 1e-6
baseline_end = float(d['final_second_baseline'])       # 1.0

OUT = R / 'public' / 'anim' / 'structure-from-motion'


def scene_sfm_filter_and_refine():
    sc = Scene(bi('Drop bad matches, then fine-tune the 3D',
                  '先剔除错配，再微调三维结果'), h=304)

    BX, BW = 124, 194

    # Row 1: Track count bar (24 -> 20 after RANSAC)
    sc.text('t-lbl', 18, 38, bi('Points kept', '保留的匹配点'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.rect('t-tr', BX, 22, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('t-bar', BX, 22, BW, 22, fill=BLUE, rx=4, o=0)
    sc.text('t-val', BX + BW + 10, 38, f'{n_tracks}', size=13, fill=BLUE, anchor='start', weight=700, o=0)

    # Row 2: Pixel RMSE bar (6.24 -> 0.12 px)
    sc.text('r-lbl', 18, 76, bi('Pixel error', '像素误差'), size=13, fill=RED, anchor='start', weight=700, o=0)
    sc.rect('r-tr', BX, 60, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('r-bar', BX, 60, BW, 22, fill=RED, rx=4, o=0)
    sc.text('r-val', BX + BW + 10, 76, f'{rmse_before:.2f}', size=13, fill=RED, anchor='start', weight=700, o=0)

    # Middle: Bundle adjustment robust loss curve (16 accepted steps)
    ax = Axes(sc, 'ax', x=56, y=114, w=304, h=68,
              xlim=(0, len(shown) - 1), ylim=(0.6, 2.4),
              xticks=[0, 3, 6, 9], yticks=[0.8, 1.6, 2.4],
              xlabel=bi('fine-tuning step', '微调步数'),
              ylabel=bi('loss', '损失'), shown=False)
    xs_steps = list(range(len(shown)))
    sc.polyline('loss-c', ax.pts(xs_steps, shown), stroke=TEAL, sw=2.4, o=0)
    sc.circle('p-start', ax.X(0), ax.Y(loss0), 4.5, fill=RED, o=0)
    sc.circle('p-end', ax.X(len(shown) - 1), ax.Y(loss_end), 4.8, fill=TEAL, o=0)

    # Scale note
    sc.text('sc-t', 200, 232,
            bi(f'Camera gap set to {baseline_end:.2f}: not a real length',
               f'相机间距定为 {baseline_end:.2f}：并非实际长度'),
            size=13, fill=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 248, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 271,
            bi('Here the fit is good; the real size is unknown',
               '本例拟合得很好，实际大小仍然未知'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: 24 tracks -> RANSAC removes 4 corrupted -> 20 inliers
    sc.change(
        bi(f"Made-up scene, 3 camera views: {n_tracks} point matches, some wrong on purpose. A filter called RANSAC drops the wrong ones.",
           f"虚构场景，三个视角：{n_tracks} 条匹配点，其中几条故意弄错。名为 RANSAC 的筛选法把错的剔除。"),
        {
            't-lbl': {'o': 1}, 't-tr': {'o': 1},
            't-bar': {'o': 1, 'width': BW * (n_inliers / n_tracks), 'fill': YELLOW},
            't-val': {'o': 1, 'text': f'{n_inliers}', 'fill': YELLOW},
        },
    )

    # Step 2: Initial 3-view reconstruction before bundle adjustment -> RMSE 6.24 px
    s2 = ax.show(1)
    s2.update({
        't-bar': {'fill': BLUE}, 't-val': {'fill': BLUE},
        'r-lbl': {'o': 1}, 'r-tr': {'o': 1}, 'r-bar': {'o': 1, 'fill': YELLOW}, 'r-val': {'o': 1, 'fill': YELLOW},
        'p-start': {'o': 1, 'fill': YELLOW},
    })
    sc.change(
        bi(f"The {n_inliers} points are placed in 3D. Drawn back onto the photos, they miss their marks by about {rmse_before:.2f} pixels.",
           f"{n_inliers} 个点被放进三维空间。再投回照片上，和原来的位置平均约差 {rmse_before:.2f} 像素。"),
        s2,
    )

    # Step 3: Joint bundle adjustment -> 16 accepted steps shrink RMSE from 6.24 to 0.12 px!
    sc.change(
        bi(f"Cameras and points are then adjusted together, step by step. The penalty falls, and the miss shrinks to {rmse_after:.2f} pixels.",
           f"接着相机和点一起逐步微调。惩罚值下降，偏差缩小到 {rmse_after:.2f} 像素。"),
        {
            'p-start': {'fill': RED},
            'loss-c': {'o': 1, 'stroke': YELLOW},
            'p-end': {'o': 1, 'fill': YELLOW},
            'r-bar': {'width': max(4.0, BW * (rmse_after / rmse_before)), 'fill': YELLOW},
            'r-val': {'text': f'{rmse_after:.2f}', 'fill': YELLOW},
        },
    )

    # Step 4: Scale ambiguity remains (baseline normalized to 1.00)
    sc.change(
        bi(f"Still, the photos cannot tell the real size. The gap between the first two cameras is just set to {baseline_end:.2f}, not to meters.",
           f"但照片仍说明不了实际大小。前两个相机的间距只是被定为 {baseline_end:.2f}，并不是米。"),
        {
            'loss-c': {'stroke': TEAL}, 'p-end': {'fill': TEAL},
            'r-bar': {'fill': TEAL}, 'r-val': {'fill': TEAL},
            'sc-t': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi(f"In this example, fine-tuning cut the miss from {rmse_before:.2f} to {rmse_after:.2f} pixels, but the real size needs outside information.",
           f"在这个例子里，微调把偏差从 {rmse_before:.2f} 降到 {rmse_after:.2f} 像素，但实际大小要靠外部信息。"),
        {
            'sc-t': {'fill': PURPLE},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'sfm-filter-and-refine': scene_sfm_filter_and_refine().write(OUT, 'sfm-filter-and-refine')}
print(json.dumps(dims))
