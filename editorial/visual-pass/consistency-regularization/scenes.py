import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('consistency-regularization')
solve = ns['solve']
TEST, Y = ns['TEST'], ns['Y']

w_base = solve([0.0, 0.0], 0.0)
w_good = solve([0.01, 1.0], 1.0)
w_bad = solve([1.0, 0.01], 1.0)

e_base = float(np.mean((TEST @ w_base - Y) ** 2))
e_good = float(np.mean((TEST @ w_good - Y) ** 2))
e_bad = float(np.mean((TEST @ w_bad - Y) ** 2))

OUT = R / 'public' / 'anim' / 'consistency-regularization'
dims = {}


def scene_perturbation_choice():
    sc = Scene(bi('Shaking out distractions—or the true signal',
                  '抖动干扰还是抖动信号会改变学到的权重'), h=294)

    wb0, wb1 = float(w_base[0]), float(w_base[1])
    wg0, wg1 = float(w_good[0]), float(w_good[1])
    wx0, wx1 = float(w_bad[0]), float(w_bad[1])
    eb, eg, ex = e_base, e_good, e_bad

    # Top mode banner
    sc.rect('mbg', 44, 12, 312, 28, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('mtx', 200, 31,
            bi('Setting: no two-view jitter', '当前设置：不加双视图抖动'),
            size=13, fill=WHITE, weight=700, o=0)

    # Left panel: learned weights on signal vs distraction
    sc.text('lhdr', 98, 60, bi('Learned weights', '学到的特征权重'), size=13, fill=GREY, weight=700, o=0)
    yb, w_scale = 236, 150.0  # weight 1.0 -> 150 px
    sc.line('lbase', 24, yb, 174, yb, stroke=GREY, width=1.5, o=0)

    cx0, cx1, bw = 64, 134, 38
    hw0, hw1 = wb0 * w_scale, wb1 * w_scale
    sc.rect('w-sig', cx0 - bw / 2, yb - hw0, bw, hw0, fill=PURPLE, rx=4, o=0)
    sc.text('v-sig', cx0, yb - hw0 - 8, f'{wb0:.2f}', size=13, fill=PURPLE, weight=700, o=0)
    sc.text('l-sig', cx0, yb + 20, bi('signal', '真信号'), size=13, fill=WHITE, o=0)
    sc.text('j-sig', cx0, yb + 38, bi('jitter ↔', '大幅抖动 ↔'), size=13, fill=YELLOW, weight=700, o=0)

    sc.rect('w-dis', cx1 - bw / 2, yb - hw1, bw, hw1, fill=BLUE, rx=4, o=0)
    sc.text('v-dis', cx1, yb - hw1 - 8, f'{wb1:.2f}', size=13, fill=BLUE, weight=700, o=0)
    sc.text('l-dis', cx1, yb + 20, bi('distraction', '干扰项'), size=13, fill=WHITE, o=0)
    sc.text('j-dis', cx1, yb + 38, bi('jitter ↔', '大幅抖动 ↔'), size=13, fill=YELLOW, weight=700, o=0)

    # Right panel: shifted-test MSE bars (up to 8.34)
    sc.text('rhdr', 296, 60, bi('Shifted-test error', '反转干扰后的测试误差'), size=13, fill=GREY, weight=700, o=0)
    sc.line('rbase', 208, yb, 386, yb, stroke=GREY, width=1.5, o=0)
    e_scale = 17.5  # 8.34 * 17.5 = 146 px

    ex_cols = [(238, eb, BLUE, bi('none', '无抖动'), f'{eb:.2f}'),
               (297, eg, TEAL, bi('distract', '抖干扰'), f'{eg:.2f} ✓'),
               (356, ex, RED, bi('signal', '抖信号'), f'{ex:.2f} ✗')]
    for idx, (ecx, ev, ecol, elbl, evtxt) in enumerate(ex_cols):
        eh = max(4.0, ev * e_scale)
        sc.rect(f'eb-{idx}', ecx - 17, yb - eh, 34, eh, fill=ecol, rx=4, o=0)
        sc.text(f'ev-{idx}', ecx, yb - eh - 8, evtxt, size=13, fill=ecol, weight=700, o=0)
        sc.text(f'el-{idx}', ecx, yb + 20, elbl, size=13, fill=GREY, o=0)

    # Step 1: Plain ridge splits weights (0.54, 0.43) and gets test MSE 1.99
    sc.change(bi(f'In this made-up example, plain fitting puts weight on both signal ({wb0:.2f}) and distraction ({wb1:.2f}), giving test error {eb:.2f}.',
                 f'在这个虚构例子里，普通拟合同时依赖真信号（{wb0:.2f}）与干扰项（{wb1:.2f}），测试误差为 {eb:.2f}。'), {
        'mbg': {'o': 1}, 'mtx': {'o': 1},
        'lhdr': {'o': 1}, 'lbase': {'o': 1},
        'w-sig': {'o': 1, 'fill': YELLOW}, 'v-sig': {'o': 1, 'fill': YELLOW}, 'l-sig': {'o': 1},
        'w-dis': {'o': 1, 'fill': YELLOW}, 'v-dis': {'o': 1, 'fill': YELLOW}, 'l-dis': {'o': 1},
        'rhdr': {'o': 1}, 'rbase': {'o': 1},
        'eb-0': {'o': 1, 'fill': YELLOW}, 'ev-0': {'o': 1, 'fill': YELLOW}, 'el-0': {'o': 1},
    })

    # Step 2: Jitter distraction -> shrinks distraction weight to 0.05, boosts signal to 0.91
    hg0, hg1 = wg0 * w_scale, wg1 * w_scale
    sc.change(bi(f'Shaking the distraction between two views penalizes using it, shrinking its weight to {wg1:.2f} while signal rises to {wg0:.2f}.',
                 f'在两个视图间大幅抖动干扰项会惩罚对它的依赖，使其权重缩至 {wg1:.2f}，真信号权重升至 {wg0:.2f}。'), {
        'eb-0': {'fill': BLUE}, 'ev-0': {'fill': BLUE},
        'mbg': {'stroke': YELLOW},
        'mtx': {'text': bi('Setting: jitter the distraction', '当前设置：主要抖动干扰项'), 'fill': YELLOW},
        'j-dis': {'o': 1, 'fill': YELLOW},
        'w-sig': {'y': yb - hg0, 'height': hg0, 'fill': PURPLE},
        'v-sig': {'y': yb - hg0 - 8, 'text': f'{wg0:.2f}', 'fill': PURPLE},
        'w-dis': {'y': yb - hg1, 'height': hg1, 'fill': YELLOW},
        'v-dis': {'y': yb - hg1 - 8, 'text': f'{wg1:.2f}', 'fill': YELLOW},
    })

    # Step 3: Shifted-test MSE drops to 0.05
    sc.change(bi(f'When the distraction flips sign at test time, ignoring it pays off: test error drops from {eb:.2f} down to {eg:.2f}.',
                 f'测试时干扰项符号反转，忽略它带来回报：测试误差从 {eb:.2f} 大幅降到 {eg:.2f}。'), {
        'mbg': {'stroke': DIM}, 'mtx': {'fill': WHITE},
        'w-dis': {'fill': BLUE}, 'v-dis': {'fill': BLUE}, 'j-dis': {'fill': TEAL},
        'eb-1': {'o': 1, 'fill': YELLOW}, 'ev-1': {'o': 1, 'fill': YELLOW}, 'el-1': {'o': 1},
    })

    # Step 4: Jitter signal instead -> crushes signal weight to 0.06, test error jumps to 8.34
    hx0, hx1 = wx0 * w_scale, wx1 * w_scale
    sc.change(bi(f'Shaking the true signal instead crushes its weight to {wx0:.2f}, leans on the distraction ({wx1:.2f}), and spikes error to {ex:.2f}.',
                 f'反过来抖动真信号，会把信号权重压到 {wx0:.2f}、转而依赖干扰项（{wx1:.2f}），误差飙升至 {ex:.2f}。'), {
        'eb-1': {'fill': TEAL}, 'ev-1': {'fill': TEAL},
        'j-dis': {'o': 0},
        'mbg': {'stroke': YELLOW},
        'mtx': {'text': bi('Setting: jitter the true signal', '当前设置：错误抖动真信号'), 'fill': YELLOW},
        'j-sig': {'o': 1, 'fill': YELLOW},
        'w-sig': {'y': yb - hx0, 'height': hx0, 'fill': YELLOW},
        'v-sig': {'y': yb - hx0 - 8, 'text': f'{wx0:.2f}', 'fill': YELLOW},
        'w-dis': {'y': yb - hx1, 'height': hx1, 'fill': BLUE},
        'v-dis': {'y': yb - hx1 - 8, 'text': f'{wx1:.2f}', 'fill': BLUE},
        'eb-2': {'o': 1, 'fill': YELLOW}, 'ev-2': {'o': 1, 'fill': YELLOW}, 'el-2': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi(f'In this small example, two-view consistency helps only when jitter targets distractions ({eg:.2f} error) rather than signal ({ex:.2f}).',
                 f'在这个小例子里，双视图一致性只在抖动干扰项时有效（误差 {eg:.2f}），抖动真信号反而有害（{ex:.2f}）。'), {
        'mbg': {'stroke': DIM}, 'mtx': {'fill': WHITE},
        'j-sig': {'fill': RED},
        'w-sig': {'fill': PURPLE}, 'v-sig': {'fill': PURPLE},
        'eb-2': {'fill': RED}, 'ev-2': {'fill': RED},
    })

    return sc


dims['perturbation-choice'] = scene_perturbation_choice().write(OUT, 'perturbation-choice')
print(json.dumps(dims))
