import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('efficientnet')
plan = ns['plan']

b0 = plan(1.0, 1.0, 224)
b1 = plan(1.0, 1.1, 240)
b2 = plan(1.1, 1.2, 260)

blk0, blk1, blk2 = b0['blocks'], b1['blocks'], b2['blocks']
m0 = round(b0['macs'] / 1e6)
m1 = round(b1['macs'] / 1e6)
m2 = round(b2['macs'] / 1e6)
phi_factor = round(1.2 * 1.1 ** 2 * 1.15 ** 2, 2)
assert (blk0, blk1, blk2) == (16, 23, 23) and (m0, m1, m2) == (386, 687, 994)
assert phi_factor == 1.92

OUT = R / 'public' / 'anim' / 'efficientnet'
dims = {}


def scene_compound_scaling_and_rounding():
    sc = Scene(bi('Coordinated scaling and integer rounding',
                  '三维协同缩放与整数取整跳变'), h=246)

    # Three model columns: B0 (224px, 16 blocks, 386M MACs), B1 (240px, 23 blocks, 687M), B2 (260px, 23 blocks, 994M)
    cols = [
        ('b0', 32, 'B0 (224px)', blk0, m0, BLUE),
        ('b1', 156, 'B1 (240px)', blk1, m1, PURPLE),
        ('b2', 280, 'B2 (260px)', blk2, m2, TEAL),
    ]
    y_base = 166
    for cid, x, head, blks, mac_m, col in cols:
        sc.text(f'{cid}-hd', x + 44, 30, head, size=13, color=WHITE, weight=700, o=0)
        # Left bar in pair: block count (max 25 -> 110px)
        bh = round(108 * (blks / 25), 1)
        sc.rect(f'{cid}-blk', x + 6, y_base - bh, 34, bh, fill='#182b49', stroke=col, sw=1.5, rx=4, o=0)
        # Right bar in pair: MACs in millions (max 1000 -> 110px)
        mh = round(108 * (mac_m / 1000), 1)
        sc.rect(f'{cid}-mac', x + 48, y_base - mh, 34, mh, fill='#142c2e', stroke=col, sw=1.5, rx=4, o=0)
        sc.text(f'{cid}-sub', x + 44, y_base + 18,
                bi(f'{blks} blk | {mac_m}M', f'{blks} 块 | {mac_m}M'),
                size=13, color=col, weight=700, o=0)

    # Bottom banner
    sc.rect('ban', 16, 198, 368, 34, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('ban-t', 200, 198 + 17 + 5,
            bi('cost grows as depth × width² × resolution²',
               '卷积预算近似按 深度 × 宽度² × 分辨率² 增长'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Baseline B0 (224px, 16 blocks, 386M MACs)
    sc.change(bi(f'Baseline B0 starts at side 224 with {blk0} blocks and about {m0} million multiply-accumulates.',
                 f'基线模型 B0 输入边长 224，包含 {blk0} 个模块，约 {m0} 百万次乘加运算。'), {
        'b0-hd': {'o': 1, 'fill': YELLOW},
        'b0-blk': {'o': 1, 'stroke': YELLOW},
        'b0-mac': {'o': 1, 'stroke': YELLOW},
        'b0-sub': {'o': 1, 'fill': YELLOW},
        'ban': {'o': 1, 'stroke': YELLOW}, 'ban-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Why balance all 3 axes (d * w^2 * r^2; 1.2 * 1.1^2 * 1.15^2 = 1.92)
    sc.change(bi(f'Because width and resolution are squared in cost, the idea is to nudge all three so cost grows about {phi_factor}× per step.',
                 f'由于宽度和分辨率在成本中带平方，按理想公式，同时微调三者，每步成本约增至 {phi_factor} 倍。'), {
        'b0-hd': {'fill': WHITE}, 'b0-blk': {'stroke': BLUE},
        'b0-mac': {'stroke': BLUE}, 'b0-sub': {'fill': BLUE},
        'ban-t': {'fill': YELLOW,
                  'text': bi(f'1.2 × 1.1² × 1.15² ≈ {phi_factor}× continuous step',
                             f'连续公式 1.2 × 1.1² × 1.15² ≈ {phi_factor} 倍预算')},
    })

    # Step 3: B1 depth 1.1 rounds stage repeats UPWARD -> jumps from 16 to 23 blocks (687M MACs)!
    sc.change(bi(f'Real layers must be whole numbers: B1 uses depth 1.1 and rounds the repeats in each stage up, so {blk0} blocks become {blk1}.',
                 f'真实网络层数必须是整数：B1 深度系数 1.1，每个阶段的重复次数向上取整，模块数从 {blk0} 个变成 {blk1} 个。'), {
        'b1-hd': {'o': 1, 'fill': YELLOW},
        'b1-blk': {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'},
        'b1-mac': {'o': 1, 'stroke': YELLOW},
        'b1-sub': {'o': 1, 'fill': YELLOW},
        'ban-t': {'fill': YELLOW,
                  'text': bi(f'ceiling rounding adds 7 whole blocks ({m1}M MACs)',
                             f'向上取整直接多出 7 个完整模块（升至 {m1}M 乘加）')},
    })

    # Step 4: B2 widens channels (multiple of 8) and image side 260 -> 994M MACs
    sc.change(bi(f'B2 also widens rounded channels and reads side 260, pushing work to {m2} million operations.',
                 f'B2 进一步按 8 的倍数加宽通道并将输入升至 260，计算量增至约 {m2} 百万次。'), {
        'b1-hd': {'fill': WHITE},
        'b1-blk': {'stroke': PURPLE, 'fill': '#182b49'},
        'b1-mac': {'stroke': PURPLE}, 'b1-sub': {'fill': PURPLE},
        'b2-hd': {'o': 1, 'fill': YELLOW},
        'b2-blk': {'o': 1, 'stroke': YELLOW},
        'b2-mac': {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'},
        'b2-sub': {'o': 1, 'fill': YELLOW},
        'ban': {'stroke': DIM}, 'ban-t': {'fill': GREY},
    })

    # Step 5: Takeaway
    sc.change(bi('Balance depth, width, and image size together, and always count the actual rounded integer layers.',
                 '缩放网络需协调深度、宽度与分辨率，并按取整后的真实整数结构核算预算。'), {
        'b2-hd': {'fill': WHITE},
        'b2-blk': {'stroke': TEAL},
        'b2-mac': {'stroke': TEAL, 'fill': '#142c2e'},
        'b2-sub': {'fill': TEAL},
        'ban': {'stroke': TEAL, 'fill': '#142c2e'},
        'ban-t': {'fill': TEAL,
                  'text': bi('✓ smooth scaling rule → check discrete integer ledger',
                             '✓ 平滑公式指导方向，真实预算看离散取整账本')},
    })

    return sc


dims['compound-scaling-and-rounding'] = scene_compound_scaling_and_rounding().write(OUT, 'compound-scaling-and-rounding')
print(json.dumps(dims))
