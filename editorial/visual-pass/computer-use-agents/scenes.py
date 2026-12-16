import json, random, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('computer-use-agents')
TARGETS = ns['TARGETS']
simulate_clicks = ns['simulate_clicks']

cw, ch = TARGETS['spreadsheet_cell']   # 64, 20
iw, ih = TARGETS['toolbar_icon']       # 24, 24
bw, bh = TARGETS['dialog_button']      # 96, 32

cell_10 = round(100 * simulate_clicks(cw, ch, 6, 1.0, 4000, seed=11), 1)    # 89.0
cell_05 = round(100 * simulate_clicks(cw, ch, 6, 0.5, 4000, seed=11), 1)    # 53.2
cell_025 = round(100 * simulate_clicks(cw, ch, 6, 0.25, 4000, seed=11), 1)  # 25.0
icon_025 = round(100 * simulate_clicks(iw, ih, 6, 0.25, 4000, seed=11), 1)  # 10.5
btn_025 = round(100 * simulate_clicks(bw, bh, 6, 0.25, 4000, seed=11), 1)   # 40.8
btn_10 = round(100 * simulate_clicks(bw, bh, 6, 1.0, 4000, seed=11), 1)     # 99.0

# Sample 18 deterministic click offsets using the exact simulate_clicks mapping at zoom=1.75
ZOOM = 1.75
CX, CY = 110.0, 122.0
N_DOTS = 18


def sample_dots(scale):
    rng = random.Random(11)
    pts = []
    for _ in range(N_DOTS):
        px = round(1000.0 * scale + rng.gauss(0, 6))
        py = round(500.0 * scale + rng.gauss(0, 6))
        dx = max(-48.0, min(48.0, px / scale - 1000.0))
        dy = max(-36.0, min(36.0, py / scale - 500.0))
        hit_cell = abs(px / scale - 1000.0) < cw / 2 and abs(py / scale - 500.0) < ch / 2
        hit_btn = abs(px / scale - 1000.0) < bw / 2 and abs(py / scale - 500.0) < bh / 2
        pts.append((round(CX + dx * ZOOM, 1), round(CY + dy * ZOOM, 1), hit_cell, hit_btn))
    return pts


pts_10 = sample_dots(1.0)
pts_05 = sample_dots(0.5)
pts_025 = sample_dots(0.25)

OUT = R / 'public' / 'anim' / 'computer-use-agents'
dims = {}


def scene_screenshot_scale_grounding():
    sc = Scene(bi('Why shrinking screenshots makes clicks miss',
                  '缩小屏幕截图为何会让鼠标点偏？'), h=252)

    # Left zoom stage (x=18..202): target outlines centered at (CX=110, CY=122)
    sc.text('lh', CX, 28, bi('Zoomed click target', '点击落点放大图'),
            size=13, color=GREY, weight=600, o=0)

    # Larger 96x32 dialog button outline (168 x 56 px at 1.75x zoom)
    b_vw, b_vh = round(bw * ZOOM), round(bh * ZOOM)
    sc.rect('t-btn', CX - b_vw / 2, CY - b_vh / 2, b_vw, b_vh,
            fill='none', stroke=PURPLE, sw=1.8, rx=5, o=0)

    # 64x20 spreadsheet cell outline (112 x 35 px at 1.75x zoom)
    c_vw, c_vh = round(cw * ZOOM), round(ch * ZOOM)
    sc.rect('t-cell', CX - c_vw / 2, CY - c_vh / 2, c_vw, c_vh,
            fill='#172136', stroke=BLUE, sw=2.0, rx=3, o=0)

    for i, (x0, y0, hc, _) in enumerate(pts_10):
        sc.circle(f'd-{i}', x0, y0, 3.3, fill=TEAL if hc else RED, o=0)

    sc.text('lf', CX, 208, bi(f'Cell: {cw}×{ch} px', f'单元格：{cw}×{ch} 像素'),
            size=13, color=BLUE, weight=600, o=0)

    # Right column: 3 resolution hit-rate cards + button card (x=214..386, w=172)
    rx, rw = 214, 172
    cards = [
        ('c1', 'ct1', 26, bi(f'Full (1×): {cell_10:.1f}% ✓', f'原图 1×：命中 {cell_10:.1f}% ✓')),
        ('c2', 'ct2', 78, bi(f'Half (1/2×): {cell_05:.1f}%', f'半图 1/2×：降至 {cell_05:.1f}%')),
        ('c3', 'ct3', 130, bi(f'Quarter (1/4×): {cell_025:.1f}% ✗', f'四分图 1/4×：仅 {cell_025:.1f}% ✗')),
        ('c4', 'ct4', 182, bi(f'Big button 1/4×: {btn_025:.1f}%', f'大按钮 1/4×：仍有 {btn_025:.1f}%')),
    ]
    for bid, tid, yy, label in cards:
        sc.rect(bid, rx, yy, rw, 40, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        sc.text(tid, rx + rw / 2, yy + 25, label, size=13, color=WHITE, weight=600, o=0)

    # Step 1: Full-scale screenshot (1x) -> tight cluster, 89.0% hit
    s1 = {'lh': {'o': 1}, 't-cell': {'o': 1, 'stroke': YELLOW}, 'lf': {'o': 1},
          'c1': {'o': 1, 'stroke': YELLOW}, 'ct1': {'o': 1, 'fill': YELLOW}}
    for i, (_, _, hc, _) in enumerate(pts_10):
        s1[f'd-{i}'] = {'o': 0.95, 'fill': TEAL if hc else RED}
    sc.change(bi(f'In a made-up click model with six-pixel aim jitter, a full-size screenshot lands {cell_10:.1f}% of clicks inside a {cw}×{ch} spreadsheet cell.',
                 f'在带 6 像素瞄准误差的虚构点击模拟中，看原尺寸截图在 {cw}×{ch} 单元格内的命中率达 {cell_10:.1f}%。'), s1)

    # Step 2: Half-scale screenshot (0.5x) -> error doubles to 12 px, hits drop to 53.2%
    s2 = {'t-cell': {'stroke': BLUE}, 'c1': {'stroke': TEAL}, 'ct1': {'fill': TEAL},
          'c2': {'o': 1, 'stroke': YELLOW}, 'ct2': {'o': 1, 'fill': YELLOW}}
    for i, (xx, yy, hc, _) in enumerate(pts_05):
        s2[f'd-{i}'] = {'cx': xx, 'cy': yy, 'fill': TEAL if hc else RED}
    sc.change(bi(f'Halving the screenshot size doubles real-screen error to 12 pixels: clicks spill above and below the thin cell, dropping hits to {cell_05:.1f}%.',
                 f'把截图缩小一半会让屏幕误差翻倍至 12 像素：落点溢过窄窄的行高，命中率跌至 {cell_05:.1f}%。'), s2)

    # Step 3: Quarter-scale screenshot (0.25x) -> error quadruples + rounding, hits fall to 25.0%
    s3 = {'c2': {'stroke': PURPLE}, 'ct2': {'fill': PURPLE},
          'c3': {'o': 1, 'stroke': YELLOW}, 'ct3': {'o': 1, 'fill': YELLOW}}
    for i, (xx, yy, hc, _) in enumerate(pts_025):
        s3[f'd-{i}'] = {'cx': xx, 'cy': yy, 'fill': TEAL if hc else RED}
    sc.change(bi(f'At quarter scale, error quadruples plus rounding: only {cell_025:.1f}% hit the cell, and a small square toolbar icon falls to {icon_025:.1f}%.',
                 f'缩至四分之一时误差放大四倍并叠加取整：单元格命中率仅剩 {cell_025:.1f}%，小方形图标更跌至 {icon_025:.1f}%。'), s3)

    # Step 4: Show larger 96x32 dialog button outline around the cell
    s4 = {'c3': {'stroke': RED}, 'ct3': {'fill': RED},
          't-btn': {'o': 1, 'stroke': YELLOW},
          'c4': {'o': 1, 'stroke': YELLOW}, 'ct4': {'o': 1, 'fill': YELLOW}}
    sc.change(bi(f'A larger {bw}×{bh} dialog button still catches {btn_025:.1f}% at quarter scale ({btn_10:.1f}% at full scale): the thin dimension limits accuracy.',
                 f'较大的 {bw}×{bh} 对话框按钮在四分图下仍能接住 {btn_025:.1f}%（原图 {btn_10:.1f}%）：窄的那一维决定了难度。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this simplified model, downscaling screenshots magnifies small aim errors, making dense desktop grids much harder than big buttons.',
                 '在这个简化模型里，压缩截图会放大微小的坐标偏差，使密集表格远比大按钮更难点中。'), {
        't-btn': {'stroke': PURPLE},
        'c4': {'stroke': PURPLE}, 'ct4': {'fill': PURPLE},
    })

    return sc


dims['screenshot-scale-grounding'] = scene_screenshot_scale_grounding().write(OUT, 'screenshot-scale-grounding')
print(json.dumps(dims))
