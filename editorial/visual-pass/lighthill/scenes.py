import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'lighthill'
dims = {}

# Article's search-scaling numbers
b_wide = 10
b_narrow = 2
d_mid = 3
d_max = 6
n_d3 = b_wide ** d_mid       # 1,000
n_d6 = b_wide ** d_max       # 1,000,000
c_d6 = b_narrow ** d_max     # 64


def scene_scaling_and_scope():
    sc = Scene(bi('Exploding search vs structure and sensing',
                  '搜索规模爆炸、领域约束与感知难题'), h=286)

    ax = Axes(sc, 'ax', x=82, y=28, w=216, h=120,
              xlim=(1, 6), ylim=(0, 6.4),
              xticks=[1, 2, 3, 4, 5, 6], yticks=[],
              xlabel=bi('Search depth (steps)', '搜索深度（步数）'),
              shown=False)

    # Explicit log10 sequence-count ticks on the left
    sc.text('yt0', 75, ax.Y(0) + 4, '1', size=13, color=GREY, anchor='end', o=0)
    sc.text('yt3', 75, ax.Y(3) + 4, f'{n_d3:,}', size=13, color=GREY, anchor='end', o=0)
    sc.text('yt6', 75, ax.Y(6) + 4, f'{n_d6:,}', size=13, color=GREY, anchor='end', o=0)

    # 10^d curve (log10 y = d)
    p1 = (ax.X(1), ax.Y(1))
    p3 = (ax.X(3), ax.Y(3))
    p6 = (ax.X(6), ax.Y(6))
    sc.polyline('c10', [p1, p3, p3], color=RED, sw=2.6, o=0)
    sc.circle('d3', p3[0], p3[1], 5.0, fill=RED, o=0)
    sc.text('l3', p3[0] - 14, p3[1] - 12, f'{n_d3:,}', size=13, color=RED, anchor='end', weight=700, o=0)

    sc.circle('d6', p6[0], p6[1], 5.5, fill=RED, o=0)
    sc.text('l6', 306, p6[1] - 2, f'{n_d6:,}', size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('l6s', 306, p6[1] + 15, bi(f'({b_wide}/step)', f'（每步{b_wide}选）'),
            size=13, color=GREY, anchor='start', o=0)

    # 2^d constrained curve
    q1 = (ax.X(1), ax.Y(math.log10(b_narrow)))
    q6 = (ax.X(6), ax.Y(math.log10(c_d6)))
    sc.polyline('c2', [q1, q6], color=TEAL, sw=2.6, o=0)
    sc.circle('dc6', q6[0], q6[1], 5.5, fill=TEAL, o=0)
    sc.text('lc6', 306, q6[1] - 2, f'{c_d6}', size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('lc6s', 306, q6[1] + 15, bi(f'({b_narrow}/step)', f'（每步{b_narrow}选）'),
            size=13, color=GREY, anchor='start', o=0)

    # Sutherland's upstream perception & basic-research card
    sc.rect('suth-b', 22, 194, 356, 32, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('suth-t', 200, 215,
            bi('Robots also face raw sensing before search starts',
               '机器人基础研究还须直面搜索之前的原始感知难题'),
            size=13, color=BLUE, weight=600, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 236, 360, 36, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 259,
            bi('Demand scale evidence; value basic research too',
               '既要检验真实规模表现，也要正视基础科学的价值'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 10 choices per step -> 1,000 at depth 3
    s1 = ax.show(1)
    s1.update({
        'yt0': {'o': 1}, 'yt3': {'o': 1}, 'yt6': {'o': 1},
        'c10': {'o': 1, 'stroke': YELLOW},
        'd3': {'o': 1, 'fill': YELLOW}, 'l3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this invented search with {b_wide} choices per step, depth {d_mid} already produces {n_d3:,} complete sequences.',
                 f'在这个每步 {b_wide} 种选择的虚构搜索里，深度 {d_mid} 就产生 {n_d3:,} 条完整序列。'), s1)

    # Step 2: Doubling depth to 6 jumps to 1,000,000
    sc.change(bi(f"Double the depth to {d_max} and sequences jump to {n_d6:,}—illustrating Lighthill's 1972 combinatorial-explosion warning.",
                 f'深度翻倍到 {d_max}，序列数跃升至 {n_d6:,}——直观体现了 Lighthill 1972 年的组合爆炸警告。'), {
        'd3': {'fill': RED}, 'l3': {'fill': RED},
        'c10': {'points': pts_str([p1, p3, p6]), 'stroke': YELLOW},
        'd6': {'o': 1, 'fill': YELLOW}, 'l6': {'o': 1, 'fill': YELLOW}, 'l6s': {'o': 1},
    })

    # Step 3: Reliable domain constraints -> 2^6 = 64
    sc.change(bi(f'Reliable domain constraints leaving {b_narrow} choices per step cut depth {d_max} to {c_d6} sequences—provided valid paths survive.',
                 f'可靠领域约束若把每步缩至 {b_narrow} 种选择，深度 {d_max} 仅剩 {c_d6} 条序列——前提是不误删真解。'), {
        'c10': {'stroke': RED}, 'd6': {'fill': RED}, 'l6': {'fill': RED},
        'c2': {'o': 1, 'stroke': YELLOW},
        'dc6': {'o': 1, 'fill': YELLOW}, 'lc6': {'o': 1, 'fill': YELLOW}, 'lc6s': {'o': 1},
    })

    # Step 4: Sutherland's response on basic research & upstream perception
    sc.change(bi('Sutherland replied that building robots is basic research: it exposes hard perception steps hidden behind pre-cleaned facts.',
                 'Sutherland 回应说，构建机器人属于基础研究，能暴露人工直接喂给干净事实时所掩盖的感知困难。'), {
        'c2': {'stroke': TEAL}, 'dc6': {'fill': TEAL}, 'lc6': {'fill': TEAL},
        'suth-b': {'o': 1, 'stroke': YELLOW}, 'suth-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('The Lighthill–Sutherland exchange leaves two tests: demand honest scaling evidence, and value basic research beyond immediate factory cost.',
                 'Lighthill 与 Sutherland 的争论留下双重检验：既要求真实规模上的证据，也承认超越眼前工业成本的基础研究。'), {
        'suth-b': {'stroke': BLUE}, 'suth-t': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['scaling-and-scope'] = scene_scaling_and_scope().write(OUT, 'scaling-and-scope')
print(json.dumps(dims))
