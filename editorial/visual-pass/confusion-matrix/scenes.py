import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('confusion-matrix')
n_tot = int(ns['n'])
n_pos = int(ns['n_pos'])
n_neg = n_tot - n_pos
tp = int(ns['tp'])
fp = int(ns['fp'])
fn = int(ns['fn'])
tn = int(ns['tn'])

sens_v = tp / (tp + fn)
spec_v = tn / (tn + fp)
ppv_v = tp / (tp + fp)

assert (tp, fp, fn, tn) == (151, 988, 49, 18812)

OUT = R / 'public' / 'anim' / 'confusion-matrix'
dims = {}


def scene_four_cells_rare_screening():
    sc = Scene(bi('Reading the four boxes by row and column',
                  '横看行、竖看列读懂混淆矩阵'), h=292)

    # 2x2 grid geometry
    gx0, gx1, cw = 96, 188, 86
    gy0, gy1, ch = 52, 114, 54

    # Column and row headers
    sc.text('ch-p', gx0 + cw / 2, 40, bi('Flag +', '预测 +'), size=13, color=GREY, weight=700, o=0)
    sc.text('ch-n', gx1 + cw / 2, 40, bi('Pass −', '预测 −'), size=13, color=GREY, weight=700, o=0)
    sc.text('rh-p', gx0 - 10, gy0 + ch / 2 + 5, bi('Ill +', '真患病 +'), size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.text('rh-n', gx0 - 10, gy1 + ch / 2 + 5, bi('Well −', '真健康 −'), size=13, color=GREY, anchor='end', weight=700, o=0)

    # Four cell backgrounds + count labels (drawn BEFORE the sliding outline frame)
    cells = [
        ('tp', gx0, gy0, '#163537', TEAL, f'{tp} ✓'),
        ('fn', gx1, gy0, '#361c24', RED, f'{fn} ✗'),
        ('fp', gx0, gy1, '#361c24', RED, f'{fp} ✗'),
        ('tn', gx1, gy1, '#18263d', BLUE, f'{tn} ✓'),
    ]
    for cid, cx, cy, bg_c, fg_c, txt in cells:
        sc.rect(f'box-{cid}', cx, cy, cw, ch, fill=bg_c, stroke=DIM, sw=1.2, rx=6, o=0)
        sc.text(f'txt-{cid}', cx + cw / 2, cy + ch / 2 + 5, txt, size=14, color=fg_c, weight=700, o=0)

    # Sliding outline reading frame (fill='none', drawn AFTER texts so resizing never triggers spill/under)
    sc.rect('focus', gx0 - 3, gy0 - 3, cw * 2 + 12, ch + 6, fill='none', stroke=YELLOW, sw=2.4, rx=8, o=0)

    # Right & bottom rate readouts
    sc.text('r-sens', 286, gy0 + ch / 2 + 5,
            bi(f'Caught: {sens_v:.3f}', f'检出：{sens_v:.3f}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('r-spec', 286, gy1 + ch / 2 + 5,
            bi(f'Passed: {spec_v:.3f}', f'放行：{spec_v:.3f}'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('c-ppv', gx0 + cw / 2, 196,
            bi(f'True alarm share: {ppv_v:.3f}', f'报警真患病比：{ppv_v:.3f}'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('c-note', 200, 220,
            bi(f'({tp} real cases vs {fp} false alarms)', f'（{tp} 例真患病对 {fp} 例误报）'),
            size=13, color=GREY, o=0)

    # Takeaway bar
    sc.rect('bar', 18, 244, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 17 + 5,
            bi('Read rows and columns, not accuracy alone',
               '横看行、竖看列，别只看总准确率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Reveal the 4 cells on 20,000 screened people
    sc.change(bi(f'In {n_tot} synthetic people ({n_pos} ill), four boxes separate right answers on the diagonal from misses ({fn}) and false alarms ({fp}).',
                 f'{n_tot} 名模拟的人（{n_pos} 人患病）分入四格：对角线是判对数，其余是漏报（{fn}）与误报（{fp}）。'), {
        'ch-p': {'o': 1}, 'ch-n': {'o': 1}, 'rh-p': {'o': 1}, 'rh-n': {'o': 1},
        'box-tp': {'o': 1, 'stroke': YELLOW}, 'txt-tp': {'o': 1, 'fill': YELLOW},
        'box-tn': {'o': 1, 'stroke': YELLOW}, 'txt-tn': {'o': 1, 'fill': YELLOW},
        'box-fn': {'o': 1}, 'txt-fn': {'o': 1},
        'box-fp': {'o': 1}, 'txt-fp': {'o': 1},
    })

    # Step 2: Read across Row 1 -> Sensitivity 151/200 = 0.755
    sc.change(bi(f'Reading across the top row asks: of {n_pos} ill people, how many were caught? {tp} of {n_pos} gives {sens_v:.3f}.',
                 f'横读第一行问：{n_pos} 名患者抓住了多少？{tp} 除以 {n_pos} 得灵敏度 {sens_v:.3f}。'), {
        'box-tp': {'stroke': DIM}, 'txt-tp': {'fill': TEAL},
        'box-tn': {'stroke': DIM}, 'txt-tn': {'fill': BLUE},
        'focus': {'o': 1, 'x': gx0 - 3, 'y': gy0 - 3, 'width': cw * 2 + 12, 'height': ch + 6, 'stroke': YELLOW},
        'r-sens': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Slide frame down to Row 2 -> Specificity 18812/19800 = 0.950
    sc.change(bi(f'Sliding to the bottom row, {spec_v:.3f} of healthy people pass—yet about 5% of {n_neg} still creates {fp} false alarms.',
                 f'移到第二行，健康人有 {spec_v:.3f} 被放行——但 {n_neg} 人的约 5% 仍产生 {fp} 次误报。'), {
        'r-sens': {'fill': TEAL},
        'focus': {'x': gx0 - 3, 'y': gy1 - 3, 'width': cw * 2 + 12, 'height': ch + 6, 'stroke': YELLOW},
        'r-spec': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Reshape frame into Column 1 -> PPV 151/1139 = 0.133
    sc.change(bi(f'Reading down the left column compares {tp} true hits with {fp} false alarms: only {ppv_v:.3f} of positive calls are ill.',
                 f'竖读第一列把 {tp} 次真命中与 {fp} 次误报相比：阳性报警中仅 {ppv_v:.3f} 真患病。'), {
        'r-spec': {'fill': BLUE},
        'focus': {'x': gx0 - 3, 'y': gy0 - 3, 'width': cw + 6, 'height': ch * 2 + 14, 'stroke': YELLOW},
        'c-ppv': {'o': 1, 'fill': YELLOW},
        'c-note': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi('One accuracy score hides rare-class trade-offs. Reading the four boxes by row and column shows both misses and false alarms.',
                 '单个准确率会掩盖稀有类别的得失；横看行、竖看列读懂四格，才能同时看清漏报与误报。'), {
        'focus': {'stroke': PURPLE},
        'c-ppv': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, make_sc in [('four-cells-rare-screening', scene_four_cells_rare_screening)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
