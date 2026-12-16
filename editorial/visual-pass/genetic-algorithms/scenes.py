import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('genetic-algorithms')
L, K, DELTA = int(ns['L']), int(ns['K']), float(ns['DELTA'])
SEEDS = list(ns['SEEDS'])
trap = ns['trap']
trap_scattered = ns['trap_scattered']
trap_blocks = ns['trap_blocks']
run_ga = ns['run_ga']
tight = ns['tight']
loose = ns['loose']

n_blk = L // K
pop_sz = 400

# Compute exact 4-bit block scores for u = 0..4 ones via trap_blocks
block_scores = []
for u in range(K + 1):
    row = np.zeros((1, L), dtype=np.int8)
    row[0, :u] = 1
    sc_arr, _ = trap_blocks(row)
    block_scores.append(float(sc_arr[0, 0]))
f0, f1, f2, f3, f4 = block_scores


def mean_blocks(fn, cx, scorer):
    vals = []
    for s in SEEDS:
        rng = np.random.default_rng(4000 + s)
        _, best, _ = run_ga(rng, fn, n_blk, cx, 1.0 / L, pop_size=pop_sz)
        vals.append(scorer(best))
    return float(np.mean(vals))


m_comp = mean_blocks(trap, 'one-point', tight)
m_unif = mean_blocks(trap, 'uniform', tight)
m_scat = mean_blocks(trap_scattered, 'one-point', loose)

assert (round(m_comp, 2), round(m_unif, 2), round(m_scat, 2)) == (9.55, 0.05, 0.25)

OUT = R / 'public' / 'anim' / 'genetic-algorithms'


def scene_building_blocks_and_crossover():
    sc = Scene(bi('Crossover needs linked bits to stay together',
                  '相关比特相邻时，交叉才能拼出好积木'), h=266)

    # Left panel: 4-bit deceptive trap score f_4(u)
    ax = Axes(sc, 'ax', x=40, y=28, w=124, h=140,
              xlim=(0, 4), ylim=(0, 1.05),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 0.5, 1],
              xlabel=bi('ones in block', '块内 1 的个数'),
              ylabel=bi('block score', '块得分'), shown=False)

    us = list(range(K + 1))
    sc.polyline('trap-ln', ax.pts(us, block_scores), stroke=BLUE, width=2.3, o=0)
    for u, fv in zip(us, block_scores):
        col = TEAL if u == K else (RED if u == K - 1 else BLUE)
        sc.circle(f'tp-{u}', ax.X(u), ax.Y(fv), 4.5, fill=col, o=0)

    # Right top: two 4-bit blocks spliced by crossover (8 bit tiles per row)
    x0_bit = 244
    tile, gap, blk_gap = 12, 3, 10

    def bit_x(i):
        return x0_bit + i * (tile + gap) + (blk_gap if i >= 4 else 0)

    p1_bits = [1, 1, 1, 1, 0, 0, 0, 0]
    p2_bits = [0, 0, 0, 0, 1, 1, 1, 1]
    c_intact = [1, 1, 1, 1, 1, 1, 1, 1]
    c_broken = [1, 0, 1, 0, 0, 1, 1, 0]

    for i in range(8):
        bx = bit_x(i)
        sc.rect(f'p1-{i}', bx, 28, tile, 11,
                fill=BLUE if p1_bits[i] else '#1c2942', stroke=DIM, sw=1, rx=2, o=0)
        sc.rect(f'p2-{i}', bx, 43, tile, 11,
                fill=PURPLE if p2_bits[i] else '#1c2942', stroke=DIM, sw=1, rx=2, o=0)
        sc.rect(f'ch-{i}', bx, 65, tile, 12,
                fill=TEAL if c_intact[i] else '#1c2942', stroke=DIM, sw=1, rx=2, o=0)

    sc.text('p-hdr', 190, 44, bi('parents', '双亲'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('c-hdr', 190, 75, bi('child', '子代'), size=13, fill=GREY, anchor='start', o=0)

    x_cut = bit_x(3) + tile + blk_gap / 2
    sc.line('cut-ln', x_cut, 24, x_cut, 81, stroke=YELLOW, width=1.8, dash='3 3', o=0)

    # Right lower: 3 horizontal progress bars out of 10 blocks (pop = 400, 20 runs)
    bx0, bw = 190, 174

    def bar_w(val):
        return max(4.0, bw * (val / n_blk))

    rows_meta = [
        ('comp', 108, bi(f'adjacent, 1 cut: {m_comp:.2f}/{n_blk} ✓',
                         f'同块相邻 + 单切：{m_comp:.2f}/{n_blk} ✓'), TEAL),
        ('unif', 146, bi(f'random bit mix: {m_unif:.2f}/{n_blk} ✗',
                         f'逐位随机混洗：{m_unif:.2f}/{n_blk} ✗'), RED),
        ('scat', 184, bi(f'scattered, 1 cut: {m_scat:.2f}/{n_blk} ✗',
                         f'同块打散 + 单切：{m_scat:.2f}/{n_blk} ✗'), RED),
    ]
    for key, y_bar, lbl, col in rows_meta:
        sc.text(f'lb-{key}', bx0, y_bar - 6, lbl, size=13, fill=col, anchor='start', weight=700, o=0)
        sc.rect(f'bg-{key}', bx0, y_bar, bw, 10, fill='#172136', stroke=DIM, sw=1, rx=3, o=0)
        sc.rect(f'fg-{key}', bx0, y_bar, 3, 10, fill=col, rx=3, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('Crossover helps only when linked bits stay together',
               '相互关联的比特成块保留时，交叉才能奏效'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Show the 4-bit trap score
    s1 = ax.show(1)
    s1.update({'trap-ln': {'o': 1, 'stroke': YELLOW}})
    for u in us:
        s1[f'tp-{u}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this synthetic 4-bit trap, all zeros scores {f0:.2f} and three ones drops to {f3:.0f}; only four ones scores {f4:.0f}.',
                 f'在这个合成的 4 位陷阱中，全零得 {f0:.2f} 分，三个一跌到 {f3:.0f} 分；只有四个全一才得 {f4:.0f} 分。'), s1)

    # Step 2: Compact blocks + one-point crossover splices intact blocks -> 9.55/10
    s2 = {
        'trap-ln': {'stroke': BLUE},
        'p-hdr': {'o': 1}, 'c-hdr': {'o': 1},
        'cut-ln': {'o': 1, 'stroke': YELLOW},
        'lb-comp': {'o': 1, 'fill': YELLOW},
        'bg-comp': {'o': 1},
        'fg-comp': {'o': 1, 'width': bar_w(m_comp), 'fill': YELLOW},
    }
    for u in us:
        s2[f'tp-{u}'] = {'fill': TEAL if u == K else (RED if u == K - 1 else BLUE)}
    for i in range(8):
        s2[f'p1-{i}'] = {'o': 1}
        s2[f'p2-{i}'] = {'o': 1}
        s2[f'ch-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'When a block’s bits sit side by side, one cut often keeps whole blocks intact, averaging {m_comp:.2f} of {n_blk} blocks.',
                 f'当同块比特紧挨在一起时，单点切割常能保留完整块，平均解出 {n_blk} 块中的 {m_comp:.2f} 块。'), s2)

    # Step 3: Uniform crossover shatters blocks -> 0.05/10
    s3 = {
        'cut-ln': {'o': 0},
        'lb-comp': {'fill': TEAL}, 'fg-comp': {'fill': TEAL},
        'lb-unif': {'o': 1, 'fill': YELLOW},
        'bg-unif': {'o': 1},
        'fg-unif': {'o': 1, 'width': bar_w(m_unif), 'fill': YELLOW},
    }
    for i in range(8):
        s3[f'ch-{i}'] = {'fill': YELLOW if c_broken[i] else '#1c2942'}
    sc.change(bi(f'Picking each bit randomly from either parent shatters whole blocks into the trap, averaging just {m_unif:.2f} of {n_blk}.',
                 f'逐位随机从双亲取值会把完整块拆进陷阱谷底，平均仅解出 {n_blk} 块中的 {m_unif:.2f} 块。'), s3)

    # Step 4: Scattered blocks + one-point crossover -> 0.25/10
    s4 = {
        'lb-unif': {'fill': RED}, 'fg-unif': {'fill': RED},
        'lb-scat': {'o': 1, 'fill': YELLOW},
        'bg-scat': {'o': 1},
        'fg-scat': {'o': 1, 'width': bar_w(m_scat), 'fill': YELLOW},
    }
    for i in range(8):
        s4[f'ch-{i}'] = {'fill': RED if c_broken[i] else '#1c2942'}
    sc.change(bi(f'Spreading each {K}-bit block across 30 positions makes a single cut slice through it too, dropping to {m_scat:.2f} of {n_blk}.',
                 f'若把每个 {K} 位块打散到 30 个位置上，单点切割同样会切断它，跌至 {n_blk} 块中的 {m_scat:.2f} 块。'), s4)

    # Step 5: Takeaway — restore intact splice on top so final static frame shows the winning cut
    s5 = {
        'lb-scat': {'fill': RED}, 'fg-scat': {'fill': RED},
        'cut-ln': {'o': 1, 'stroke': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    for i in range(8):
        s5[f'ch-{i}'] = {'fill': TEAL}
    sc.change(bi('In this small test, mixing parents helps only when related bits travel together instead of being torn apart.',
                 '在这个小测试里，只有让相互关联的比特成块遗传、不被拆散，交叉重组才能真正帮上忙。'), s5)

    return sc


dims = {'building-blocks-and-crossover': scene_building_blocks_and_crossover().write(OUT, 'building-blocks-and-crossover')}
print(json.dumps(dims))
