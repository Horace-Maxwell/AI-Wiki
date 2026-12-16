import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('energy-efficiency')
e_bloom = ns['e_bloom']

pue_hi, pue_lo = 1.58, 1.10
grid_hi, grid_lo = 0.429, 0.057

mwh_1 = round(e_bloom * pue_hi / 1000)
mwh_2 = round(e_bloom * pue_lo / 1000)
mwh_3 = round(e_bloom * pue_lo / 1000)

co2_1 = round(e_bloom * pue_hi * grid_hi / 1000, 1)
co2_2 = round(e_bloom * pue_lo * grid_hi / 1000, 1)
co2_3 = round(e_bloom * pue_lo * grid_lo / 1000, 1)

pue_ratio = round(co2_1 / co2_2, 2)
grid_ratio = round(co2_2 / co2_3, 1)

OUT = R / 'public' / 'anim' / 'energy-efficiency'
dims = {}


def scene_energy_vs_grid_carbon():
    sc = Scene(bi('Building overhead vs grid carbon intensity',
                  '机房开销与电网碳强度的对比'), h=256)

    yb = 208
    e_scale = 136.0 / mwh_1
    c_scale = 136.0 / co2_1
    cxs = [72, 200, 328]
    bw = 26

    sc.text('leg-e', 24, 28, bi('Blue: electricity (MWh)', '蓝：总用电 (MWh)'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.text('leg-c', 376, 28, bi('Red/Teal: CO2e (t)', '红/青：碳排放 (吨)'),
            size=13, fill=TEAL, anchor='end', weight=700, o=0)
    sc.line('base', 20, yb, 380, yb, stroke=GREY, width=1.4, o=0)

    mwhs = [mwh_1, mwh_2, mwh_3]
    co2s = [co2_1, co2_2, co2_3]
    names = [
        bi(f'PUE {pue_hi:.2f}', f'机房 {pue_hi:.2f}'),
        bi(f'PUE {pue_lo:.2f}', f'机房 {pue_lo:.2f}'),
        bi('Clean grid', '低碳电网'),
    ]

    for i, (cx, e, c, nm) in enumerate(zip(cxs, mwhs, co2s, names)):
        ex = cx - 25
        cx_r = cx + 25
        c_col = TEAL if i == 2 else RED
        sc.rect(f'ebar-{i}', ex - bw / 2, yb, bw, 0, fill=BLUE, rx=3, o=0)
        sc.text(f'eval-{i}', ex, yb - e * e_scale - 9, f'{e}', size=13, fill=BLUE, weight=700, o=0)
        sc.rect(f'cbar-{i}', cx_r - bw / 2, yb, bw, 0, fill=c_col, rx=3, o=0)
        sc.text(f'cval-{i}', cx_r, yb - c * c_scale - 9, f'{c:.1f}', size=13, fill=c_col, weight=700, o=0)
        sc.text(f'lbl-{i}', cx, yb + 22, nm, size=13, fill=GREY, o=0)

    # Step 1: High PUE (1.58) + average grid (0.429) -> 684 MWh, 293.6 t
    he0, hc0 = mwh_1 * e_scale, co2_1 * c_scale
    sc.change(bi(f'Published values, recombined (not a real site). With building overhead (PUE) {pue_hi:.2f}, BLOOM’s job uses {mwh_1} MWh, emitting {co2_1:.1f} t CO2e.',
                 f'文献数值重组，非真实机房。机房开销系数 PUE 为 {pue_hi:.2f} 时，BLOOM 这项任务用电 {mwh_1} MWh，排放 {co2_1:.1f} 吨。'), {
        'leg-e': {'o': 1}, 'leg-c': {'o': 1}, 'base': {'o': 1},
        'ebar-0': {'o': 1, 'y': yb - he0, 'height': he0, 'fill': YELLOW},
        'eval-0': {'o': 1, 'fill': YELLOW},
        'cbar-0': {'o': 1, 'y': yb - hc0, 'height': hc0, 'fill': YELLOW},
        'cval-0': {'o': 1, 'fill': YELLOW},
        'lbl-0': {'o': 1},
    })

    # Step 2: Lower PUE to 1.10 -> cuts electricity to 477 MWh and carbon to 204.4 t
    he1, hc1 = mwh_2 * e_scale, co2_2 * c_scale
    sc.change(bi(f'Cut the building’s extra energy use to PUE {pue_lo:.2f}. On the same grid, electricity falls to {mwh_2} MWh and emissions to {co2_2:.1f} t.',
                 f'把机房的额外耗电降到 PUE {pue_lo:.2f}。电网不变，用电降到 {mwh_2} MWh，排放降到 {co2_2:.1f} 吨。'), {
        'ebar-0': {'fill': BLUE}, 'eval-0': {'fill': BLUE},
        'cbar-0': {'fill': RED}, 'cval-0': {'fill': RED},
        'ebar-1': {'o': 1, 'y': yb - he1, 'height': he1, 'fill': YELLOW},
        'eval-1': {'o': 1, 'fill': YELLOW},
        'cbar-1': {'o': 1, 'y': yb - hc1, 'height': hc1, 'fill': YELLOW},
        'cval-1': {'o': 1, 'fill': YELLOW},
        'lbl-1': {'o': 1},
    })

    # Step 3: Move to low-carbon grid (0.057 kg/kWh) -> electricity stays 477 MWh, carbon plunges to 27.2 t
    he2, hc2 = mwh_3 * e_scale, co2_3 * c_scale
    sc.change(bi(f'Same electricity, cleaner grid: {grid_lo} kg of CO2e per kWh instead of {grid_hi}. Emissions fall to {co2_3:.1f} t.',
                 f'用电不变，换更清洁的电网：每千瓦时 {grid_lo} 千克，而非 {grid_hi}。排放降到 {co2_3:.1f} 吨。'), {
        'ebar-1': {'fill': BLUE}, 'eval-1': {'fill': BLUE},
        'cbar-1': {'fill': RED}, 'cval-1': {'fill': RED},
        'ebar-2': {'o': 1, 'y': yb - he2, 'height': he2, 'fill': BLUE},
        'eval-2': {'o': 1, 'fill': BLUE},
        'cbar-2': {'o': 1, 'y': yb - hc2, 'height': hc2, 'fill': YELLOW},
        'cval-2': {'o': 1, 'fill': YELLOW},
        'lbl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Contrast the two levers (1.44x from PUE vs 7.5x from grid)
    sc.change(bi(f'The better building cut carbon {pue_ratio} times by saving power. The cleaner grid cut it {grid_ratio} times.',
                 f'更好的机房靠省电把碳排放减少到原来的 1/{pue_ratio}，更清洁的电网则减少到 1/{grid_ratio}。'), {
        'lbl-2': {'fill': GREY},
        'cbar-1': {'fill': YELLOW}, 'cval-1': {'fill': YELLOW},
        'cbar-2': {'fill': YELLOW}, 'cval-2': {'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Emissions are electricity times the grid’s carbon per kWh. In this example the grid mattered more, so report both.',
                 '碳排放等于用电量乘以电网每千瓦时的碳排放。在这个例子里电网的影响更大，所以两项都要报告。'), {
        'cbar-1': {'fill': RED}, 'cval-1': {'fill': RED},
        'cbar-2': {'fill': TEAL}, 'cval-2': {'fill': TEAL},
    })

    return sc


dims['energy-vs-grid-carbon'] = scene_energy_vs_grid_carbon().write(OUT, 'energy-vs-grid-carbon')
print(json.dumps(dims))
