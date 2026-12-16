import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('operator-fusion')
u, f, ft = ns['u'], ns['f'], ns['ft']
e0, e1 = ns['e0'], ns['e1']
std_attn = ns['std']
t256 = ns['tiled_attention'](64, 256)

k_u = int(u.kernels)
k_f = int(f.kernels)
mb_u = u.traffic() * 4 / 1e6
mb_f = f.traffic() * 4 / 1e6
mb_ft = ft.traffic() * 4 / 1e6
r_f = u.traffic() / f.traffic()
r_ft = u.traffic() / ft.traffic()

mb_e1 = e1.traffic() * 4 / 1e6
r_ep = e0.traffic() / e1.traffic()

m_std = std_attn.traffic() / 1e6
m_t256 = t256.traffic() / 1e6
r_at = std_attn.traffic() / t256.traffic()

OUT = R / 'public' / 'anim' / 'operator-fusion'
dims = {}


def scene_fusion_cuts_roundtrips():
    sc = Scene(bi('Operator fusion cuts memory round trips',
                  '算子融合：省去中间结果的显存往返'), h=296)

    # Top diagram: On-chip registers vs Off-chip HBM
    sc.rect('chip', 16, 16, 368, 40, fill='#131c30', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.rect('op0', 40, 23, 72, 26, fill='#172136', stroke=BLUE, sw=1.2, rx=4, o=0)
    sc.text('top0', 76, 41, bi('+ bias', '+ 偏置'), size=13, fill=WHITE, weight=700, o=0)

    sc.rect('op1', 164, 23, 72, 26, fill='#172136', stroke=BLUE, sw=1.2, rx=4, o=0)
    sc.text('top1', 200, 41, bi('GeLU', '激活'), size=13, fill=WHITE, weight=700, o=0)

    sc.rect('op2', 288, 23, 72, 26, fill='#172136', stroke=BLUE, sw=1.2, rx=4, o=0)
    sc.text('top2', 324, 41, bi('+ res', '+ 残差'), size=13, fill=WHITE, weight=700, o=0)

    # Direct on-chip register wires (when fused)
    sc.arrow('reg01', 112, 36, 164, 36, stroke=TEAL, width=2.0, o=0)
    sc.arrow('reg12', 236, 36, 288, 36, stroke=TEAL, width=2.0, o=0)

    sc.rect('hbm', 16, 86, 368, 28, fill='#131c30', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('thbm', 200, 105, bi('Off-chip HBM (slow device memory)', '片外慢速显存 HBM'),
            size=13, fill=GREY, weight=700, o=0)

    # Necessary loads/stores vs wasteful intermediate round-trips
    sc.arrow('io-in', 60, 86, 60, 56, stroke=BLUE, width=1.6, o=0)
    sc.arrow('io-res', 312, 86, 312, 56, stroke=BLUE, width=1.6, o=0)
    sc.arrow('io-out', 344, 56, 344, 86, stroke=BLUE, width=1.6, o=0)

    sc.arrow('rt-w1', 96, 56, 96, 86, stroke=RED, width=1.8, o=0)
    sc.arrow('rt-r1', 180, 86, 180, 56, stroke=RED, width=1.8, o=0)
    sc.arrow('rt-w2', 220, 56, 220, 86, stroke=RED, width=1.8, o=0)
    sc.arrow('rt-r2', 294, 86, 294, 56, stroke=RED, width=1.8, o=0)

    # Bottom 3 comparison bars (unfused outline vs fused fill)
    x0 = 100.0
    full_w = 136.0
    rows = [
        (bi('3-op chain', '逐元素链'), r_f,
         bi(f'{mb_f:.1f} MB ({r_f:.2f}× ✓)', f'{mb_f:.1f}M (省{r_f:.2f}倍✓)')),
        (bi('mm+ReLU', '矩阵乘收尾'), r_ep,
         bi(f'{mb_e1:.1f} MB ({r_ep:.2f}× ✓)', f'{mb_e1:.1f}M (省{r_ep:.2f}倍✓)')),
        (bi('attention', '在线注意力'), r_at,
         bi(f'{m_t256:.2f}M ({r_at:.2f}× ✓)', f'{m_t256:.2f}M (省{r_at:.2f}倍✓)')),
    ]
    for r, (rlab, rat, rtxt) in enumerate(rows):
        yr = 134.0 + r * 36.0
        sc.text(f'rl-{r}', 52, yr + 13, rlab, size=13, fill=GREY, weight=700, o=0)
        sc.rect(f'bu-{r}', x0, yr, full_w, 16, fill='#172136', stroke=RED, sw=1.1, dash='3 2', rx=2, o=0)
        sc.rect(f'bf-{r}', x0, yr, full_w / rat, 16, fill=TEAL, stroke=TEAL, sw=0.8, rx=2, o=0)
        sc.text(f'rv-{r}', 318, yr + 13, rtxt, size=13, fill=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 22,
            bi('Keep intermediates on chip to cut HBM traffic',
               '让中间结果留在片上寄存器，省去显存往返'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Unfused 3 kernels bounce intermediates through HBM (29.36 MB)
    sc.change(bi(f'Run as separate programs, {k_u} simple steps write every middle result out to slow memory and read it back: {mb_u:.2f} MB moved.',
                 f'分开运行时，{k_u} 个简单步骤要把每个中间结果写到慢速内存再读回来：共搬运 {mb_u:.2f} MB。'),
              {'chip': {'o': 1}, 'hbm': {'o': 1}, 'thbm': {'o': 1},
               'op0': {'o': 1}, 'top0': {'o': 1},
               'op1': {'o': 1}, 'top1': {'o': 1},
               'op2': {'o': 1}, 'top2': {'o': 1},
               'io-in': {'o': 1}, 'io-res': {'o': 1}, 'io-out': {'o': 1},
               'rt-w1': {'o': 1, 'stroke': YELLOW},
               'rt-r1': {'o': 1, 'stroke': YELLOW},
               'rt-w2': {'o': 1, 'stroke': YELLOW},
               'rt-r2': {'o': 1, 'stroke': YELLOW},
               'rl-0': {'o': 1}, 'bu-0': {'o': 1, 'stroke': YELLOW}})

    # Step 2: Fused into 1 kernel -> round trips vanish, on-chip wires connect (12.59 MB, 2.33x)
    sc.change(bi(f'Fusing the {k_u} steps into {k_f} program keeps middle results on the chip, so traffic drops {r_f:.2f} times to {mb_f:.2f} MB.',
                 f'把 {k_u} 个步骤合成 {k_f} 个程序，中间结果留在芯片上，搬运量减少 {r_f:.2f} 倍，降到 {mb_f:.2f} MB。'),
              {'rt-w1': {'o': 0}, 'rt-r1': {'o': 0}, 'rt-w2': {'o': 0}, 'rt-r2': {'o': 0},
               'bu-0': {'stroke': RED},
               'reg01': {'o': 1, 'stroke': YELLOW},
               'reg12': {'o': 1, 'stroke': YELLOW},
               'bf-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'rv-0': {'o': 1, 'fill': YELLOW}})

    # Step 3: Training backward save (16.78 MB, 1.75x) + matmul epilogue (3.00x)
    sc.change(bi(f'In training, saving 1 middle result raises traffic to {mb_ft:.2f} MB ({r_ft:.2f} times less). Fused matrix multiply saves {r_ep:.2f} times.',
                 f'训练时留下 1 个中间结果，搬运量升到 {mb_ft:.2f} MB（少 {r_ft:.2f} 倍）。合并后的矩阵乘法少 {r_ep:.2f} 倍。'),
              {'reg01': {'stroke': TEAL}, 'reg12': {'stroke': TEAL},
               'bf-0': {'fill': TEAL, 'stroke': TEAL}, 'rv-0': {'fill': TEAL},
               'rt-w1': {'o': 1, 'stroke': YELLOW},
               'rl-1': {'o': 1, 'fill': YELLOW},
               'bu-1': {'o': 1},
               'bf-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'rv-1': {'o': 1, 'fill': YELLOW}})

    # Step 4: Online-softmax tiled attention (4.77x less HBM accesses)
    sc.change(bi(f'Doing attention in small tiles, in one pass, never stores the big score tables, cutting memory accesses {r_at:.2f} times ({m_std:.2f}M to {m_t256:.2f}M).',
                 f'把注意力分成小块、一趟做完，就不用存下庞大的分数表，内存访问减少 {r_at:.2f} 倍（{m_std:.2f}M 降到 {m_t256:.2f}M）。'),
              {'rt-w1': {'o': 0},
               'rl-1': {'fill': GREY}, 'bf-1': {'fill': TEAL, 'stroke': TEAL}, 'rv-1': {'fill': TEAL},
               'rl-2': {'o': 1, 'fill': YELLOW},
               'bu-2': {'o': 1},
               'bf-2': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'rv-2': {'o': 1, 'fill': YELLOW}})

    # Step 5: Takeaway
    sc.change(bi('Fusing steps skips slow trips to memory. Results match up to rounding, and these are counts of data moved, not measured speed.',
                 '合并步骤能省下去慢速内存的来回。结果在舍入误差内一致，这里数的是搬运量，不是实测速度。'),
              {'rl-2': {'fill': GREY}, 'bf-2': {'fill': TEAL, 'stroke': TEAL}, 'rv-2': {'fill': TEAL},
               'bar': {'o': 1}, 'bt': {'o': 1}})

    return sc


dims['fusion-cuts-roundtrips'] = scene_fusion_cuts_roundtrips().write(OUT, 'fusion-cuts-roundtrips')
print(json.dumps(dims))
