import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ai-environment')
lifecycle = ns['lifecycle']
BASE = ns['BASE']
daily_kwh = float(ns['daily_kwh'])
days_eq = float(BASE['train_mwh'] * 1000.0 / daily_kwh)

tc_a, ic_a, emb_a, tw_a, iw_a = lifecycle("A: solar grid, hot", BASE)
tc_b, ic_b, emb_b, tw_b, iw_b = lifecycle("B: hydro grid, cool", BASE)

tc_a, ic_a, emb_a = float(tc_a), float(ic_a), float(emb_a)
tc_b, ic_b, emb_b = float(tc_b), float(ic_b), float(emb_b)
tot_a = tc_a + ic_a + emb_a
tot_b = tc_b + ic_b + emb_b
emb_sh_a = 100.0 * emb_a / tot_a
emb_sh_b = 100.0 * emb_b / tot_b
wat_a = float(tw_a + iw_a) / 1e6
wat_b = float(tw_b + iw_b) / 1e6

OUT = R / 'public' / 'anim' / 'ai-environment'
dims = {}


def scene_grid_shifts_carbon_and_water():
    sc = Scene(bi('Why AI\'s footprint shifts across power grids',
                  'AI 的碳与水足迹如何随电网转移'), h=238)

    x0, bw = 22, 214

    def cw(tonnes):
        return (tonnes / 1150.0) * bw

    def ww(mlitres):
        return (mlitres / 28.5) * bw

    # Top track: 1-year carbon stacked bar (train + 1-yr serving + server manufacturing)
    y_c, bh = 56, 24
    sc.text('hdr-c', x0, 42,
            bi('Site A 1-yr carbon (hot solar grid)', 'A 地一年碳排（炎热光伏电网）'),
            size=13, color=WHITE, anchor='start', weight=700, o=0)
    sc.rect('trk-c', x0, y_c, bw, bh, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
    sc.rect('seg-tr', x0, y_c, cw(tc_a), bh, fill=BLUE, rx=2, o=0)
    sc.rect('seg-sv', x0 + cw(tc_a), y_c, cw(ic_a), bh, fill=RED, rx=2, o=0)
    sc.rect('seg-em', x0 + cw(tc_a + ic_a), y_c, cw(emb_a), bh, fill=PURPLE, rx=2, o=0)
    sc.line('mk-ca', x0 + cw(tot_a), y_c - 4, x0 + cw(tot_a), y_c + bh + 4,
            color=GREY, sw=1.5, dash='3 2', o=0)

    sc.text('out-c1', 246, y_c + 10,
            bi(f'train: {tc_a:.1f} t', f'训练：{tc_a:.1f} 吨'),
            size=13, color=WHITE, anchor='start', weight=700, o=0)
    sc.text('out-c2', 246, y_c + 30,
            bi(f'servers: {emb_sh_a:.0f}%', f'服务器制造：{emb_sh_a:.0f}%'),
            size=13, color=PURPLE, anchor='start', weight=700, o=0)

    # Bottom track: 1-year water consumed (on-site cooling + off-site power plant)
    y_w = 142
    sc.text('hdr-w', x0, 128,
            bi('1-yr water (cooling + power plant)', '一年总耗水（冷却 + 发电厂）'),
            size=13, color=WHITE, anchor='start', weight=700, o=0)
    sc.rect('trk-w', x0, y_w, bw, bh, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
    sc.rect('bar-w', x0, y_w, ww(wat_a), bh, fill=BLUE, rx=3, o=0)
    sc.line('mk-wa', x0 + ww(wat_a), y_w - 4, x0 + ww(wat_a), y_w + bh + 4,
            color=GREY, sw=1.5, dash='3 2', o=0)

    sc.text('out-w', 246, y_w + 17,
            bi(f'{wat_a:.2f} million L', f'{wat_a:.2f} 百万升'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Compact legend along the bottom for the 3 carbon segments
    ly = 204
    sc.rect('lg-1', 22, ly - 10, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('lt-1', 36, ly, bi('training', '训练'), size=13, color=GREY, anchor='start', o=0)
    sc.rect('lg-2', 112, ly - 10, 10, 10, fill=RED, rx=2, o=0)
    sc.text('lt-2', 126, ly, bi('1-yr serving', '一年推理'), size=13, color=GREY, anchor='start', o=0)
    sc.rect('lg-3', 236, ly - 10, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('lt-3', 250, ly, bi('server making', '服务器制造'), size=13, color=GREY, anchor='start', o=0)

    # Step 1: Training vs 1 year of serving at Site A
    sc.change(bi(f'Invented example, hot solar Site A: training emits {tc_a:.1f} tonnes of carbon. A year of serving emits {ic_a:.1f}; {days_eq:.1f} days match training.',
                 f'虚构例子，炎热的光伏 A 地：训练排碳 {tc_a:.1f} 吨，对外服务一年排 {ic_a:.1f} 吨，服务 {days_eq:.1f} 天就追平训练。'), {
        'hdr-c': {'o': 1}, 'trk-c': {'o': 1},
        'seg-tr': {'o': 1, 'fill': BLUE},
        'seg-sv': {'o': 1, 'fill': YELLOW},
        'out-c1': {'o': 1, 'fill': YELLOW,
                   'text': bi(f'serve: {ic_a:.1f} t', f'推理：{ic_a:.1f} 吨')},
        'lg-1': {'o': 1}, 'lt-1': {'o': 1}, 'lg-2': {'o': 1}, 'lt-2': {'o': 1},
    })

    # Step 2: Add server manufacturing (45.3 t, 4%) and Site A water (7.89M L)
    sc.change(bi(f'Making the servers adds {emb_a:.1f} tonnes ({emb_sh_a:.0f}% of {tot_a:.1f}). Cooling and power-plant water add up to {wat_a:.2f} million litres.',
                 f'制造服务器还要排放 {emb_a:.1f} 吨（占总量 {tot_a:.1f} 吨的 {emb_sh_a:.0f}%）。冷却和发电厂的用水合计 {wat_a:.2f} 百万升。'), {
        'seg-sv': {'fill': RED},
        'seg-em': {'o': 1, 'fill': YELLOW},
        'out-c1': {'fill': WHITE, 'text': bi(f'total: {tot_a:.1f} t', f'总计：{tot_a:.1f} 吨')},
        'out-c2': {'o': 1, 'fill': YELLOW},
        'hdr-w': {'o': 1}, 'trk-w': {'o': 1},
        'bar-w': {'o': 1, 'fill': YELLOW},
        'out-w': {'o': 1, 'fill': YELLOW},
        'lg-3': {'o': 1}, 'lt-3': {'o': 1},
    })

    # Step 3: Move same model to Site B (cool hydro) -> carbon shrinks 8x, hardware share jumps 4% -> 34%
    sc.change(bi(f'Move to cool hydro Site B: yearly carbon falls from {tot_a:.1f} to {tot_b:.1f} tonnes, so server making grows from {emb_sh_a:.0f}% to {emb_sh_b:.0f}% of it.',
                 f'迁到凉爽的水电 B 地：年碳排从 {tot_a:.1f} 吨降到 {tot_b:.1f} 吨，制造服务器的占比从 {emb_sh_a:.0f}% 升到 {emb_sh_b:.0f}%。'), {
        'bar-w': {'fill': BLUE}, 'out-w': {'fill': BLUE},
        'mk-ca': {'o': 1},
        'hdr-c': {'fill': YELLOW,
                  'text': bi('Site B 1-yr carbon (cool hydro grid)', 'B 地一年碳排（凉爽水电电网）')},
        'seg-tr': {'width': cw(tc_b)},
        'seg-sv': {'x': x0 + cw(tc_b), 'width': cw(ic_b)},
        'seg-em': {'x': x0 + cw(tc_b + ic_b), 'width': cw(emb_b), 'fill': YELLOW},
        'out-c1': {'fill': YELLOW, 'text': bi(f'✓ {tot_b:.1f} t', f'✓ {tot_b:.1f} 吨')},
        'out-c2': {'fill': YELLOW, 'text': bi(f'servers: {emb_sh_b:.0f}%', f'服务器制造：{emb_sh_b:.0f}%')},
    })

    # Step 4: Hydro power triples total water from 7.89 to 27.14 million L
    sc.change(bi(f'But in this toy, Site B\'s hydro power plants use far more water, so yearly water rises from {wat_a:.2f} to {wat_b:.2f} million litres.',
                 f'但在这个例子里，B 地的水电站用水多得多，全年总耗水从 {wat_a:.2f} 升到 {wat_b:.2f} 百万升。'), {
        'hdr-c': {'fill': WHITE},
        'seg-em': {'fill': PURPLE},
        'out-c1': {'fill': TEAL},
        'out-c2': {'fill': PURPLE},
        'mk-wa': {'o': 1},
        'bar-w': {'width': ww(wat_b), 'fill': YELLOW},
        'out-w': {'fill': YELLOW,
                  'text': bi(f'✗ {wat_b:.2f} million L', f'✗ {wat_b:.2f} 百万升')},
    })

    # Step 5: Takeaway frame
    sc.change(bi('In this invented example, serving outweighs training, and cleaner power shifts the burden toward water and server manufacturing.',
                 '在这个虚构的例子里，长期服务的排放远超训练，而更清洁的电力把负担转向了用水和制造服务器。'), {
        'bar-w': {'fill': RED},
        'out-w': {'fill': RED},
    })

    return sc


dims['grid-shifts-carbon-and-water'] = scene_grid_shifts_carbon_and_water().write(OUT, 'grid-shifts-carbon-and-water')
print(json.dumps(dims))
