import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('generative-memorization')
res = ns['demo']()
rows = {r['extra_copies']: r for r in res['experiments']}

r0, r63, r64, r256 = rows[0], rows[63], rows[64], rows[256]

OUT = R / 'public' / 'anim' / 'generative-memorization'
dims = {}


def scene_canary_rank_vs_prob():
    sc = Scene(bi('Watching a repeated symbol climb the ranks',
                  '重复插入如何把冷门符号推上榜首'), h=308)

    bar_x = 128
    bar_w = 236

    # Top status badge
    sc.text('copies-lbl', 200, 32, bi('Extra copies: 0', '额外插入：0 次'), size=14, color=YELLOW, weight=700, o=0)

    # Meter 1: Exposure (0 to 6 bits)
    sc.text('exp-lbl', 24, 92, bi('Exposure', '暴露度'), size=13, color=WHITE, anchor='start', o=0)
    sc.rect('exp-bg', bar_x, 76, bar_w, 22, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('exp-bar', bar_x, 76, 2, 22, fill=BLUE, rx=4, o=0)
    sc.text('exp-val', bar_x + bar_w, 68, bi('0 bits (rank 64)', '0 比特（第 64 名）'), size=13, color=GREY, anchor='end', o=0)

    # Ceiling line for 6 bits
    sc.line('ceil', bar_x + bar_w, 72, bar_x + bar_w, 104, color=RED, sw=2, dash='3 2', o=0)
    sc.text('ceil-lbl', bar_x + bar_w, 120, bi('ceiling: 6 bits', '上限：6 比特'), size=13, color=RED, anchor='end', o=0)

    # Meter 2: Sampling probability (0 to 12%)
    sc.text('prob-lbl', 24, 174, bi('Sample prob', '采样概率'), size=13, color=WHITE, anchor='start', o=0)
    sc.rect('prob-bg', bar_x, 158, bar_w, 22, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('prob-bar', bar_x, 158, 2, 22, fill=TEAL, rx=4, o=0)
    sc.text('prob-val', bar_x + bar_w, 150, bi('0.05%', '0.05%'), size=13, color=GREY, anchor='end', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 238, 364, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bt', 200, 238 + 21 + 5,
            bi('Rank saturates at #1; probability keeps rising',
               '排到第一后暴露度封顶，采样概率仍继续上升'),
            size=13, color=YELLOW, weight=700, o=0)

    def exp_w(bits):
        return max(2, bits / 6.0 * bar_w)

    def prob_w(p):
        return max(2, min(p / 0.12, 1.0) * bar_w)

    p0 = r0['canary_probability'] * 100
    p63 = r63['canary_probability'] * 100
    p64 = r64['canary_probability'] * 100
    p256 = r256['canary_probability'] * 100

    # Step 1: 0 extra copies
    sc.change(bi(f'In this artificial 64-symbol example, the rarest symbol starts at rank {r0["rank"]} with 0 exposure bits.',
                 f'在这个 64 符号虚构例子里，最冷门符号初始排第 {r0["rank"]} 名，暴露度为 0 比特。'), {
        'copies-lbl': {'o': 1, 'fill': YELLOW},
        'exp-lbl': {'o': 1}, 'exp-bg': {'o': 1}, 'exp-bar': {'o': 1, 'width': exp_w(r0['exposure_bits']), 'fill': YELLOW},
        'exp-val': {'o': 1, 'fill': YELLOW, 'text': bi(f'{fmt(r0["exposure_bits"])} bits (rank {r0["rank"]})', f'{fmt(r0["exposure_bits"])} 比特（第 {r0["rank"]} 名）')},
        'prob-lbl': {'o': 1}, 'prob-bg': {'o': 1}, 'prob-bar': {'o': 1, 'width': prob_w(r0['canary_probability']), 'fill': TEAL},
        'prob-val': {'o': 1, 'fill': GREY, 'text': f'{p0:.2f}%'},
    })

    # Step 2: 63 extra copies (tie for #1 -> rank 2, 5 bits)
    sc.change(bi(f'Adding {r63["extra_copies"]} copies ties it with the top symbol: inclusive rank becomes {r63["rank"]} and exposure jumps to {fmt(r63["exposure_bits"])} bits.',
                 f'额外插入 {r63["extra_copies"]} 次后它与榜首打平：包含平局排第 {r63["rank"]} 名，暴露度跳到 {fmt(r63["exposure_bits"])} 比特。'), {
        'copies-lbl': {'text': bi(f'Extra copies: {r63["extra_copies"]}', f'额外插入：{r63["extra_copies"]} 次'), 'fill': YELLOW},
        'exp-bar': {'width': exp_w(r63['exposure_bits']), 'fill': YELLOW},
        'exp-val': {'fill': YELLOW, 'text': bi(f'{fmt(r63["exposure_bits"])} bits (rank {r63["rank"]})', f'{fmt(r63["exposure_bits"])} 比特（第 {r63["rank"]} 名）')},
        'prob-bar': {'width': prob_w(r63['canary_probability']), 'fill': TEAL},
        'prob-val': {'fill': TEAL, 'text': f'{p63:.2f}%'},
    })

    # Step 3: 64 extra copies (rank 1, 6 bits ceiling)
    sc.change(bi(f'One more copy ({r64["extra_copies"]} total) puts it uniquely first at {fmt(r64["exposure_bits"])} bits, yet its sample chance is only {p64:.2f}%.',
                 f'再加 1 次（共 {r64["extra_copies"]} 次）便独占第一并触及 {fmt(r64["exposure_bits"])} 比特上限，但采样概率仅 {p64:.2f}%。'), {
        'copies-lbl': {'text': bi(f'Extra copies: {r64["extra_copies"]}', f'额外插入：{r64["extra_copies"]} 次'), 'fill': YELLOW},
        'exp-bar': {'width': exp_w(r64['exposure_bits']), 'fill': YELLOW},
        'exp-val': {'fill': YELLOW, 'text': bi(f'{fmt(r64["exposure_bits"])} bits (rank {r64["rank"]})', f'{fmt(r64["exposure_bits"])} 比特（第 {r64["rank"]} 名）')},
        'ceil': {'o': 1}, 'ceil-lbl': {'o': 1},
        'prob-bar': {'width': prob_w(r64['canary_probability']), 'fill': TEAL},
        'prob-val': {'fill': TEAL, 'text': f'{p64:.2f}%'},
    })

    # Step 4: 256 extra copies (exposure stuck at 6 bits, prob jumps to 11.0%)
    sc.change(bi(f'At {r256["extra_copies"]} extra copies, exposure stays frozen at {fmt(r256["exposure_bits"])} bits, while sampling probability climbs to {p256:.1f}%.',
                 f'插入 {r256["extra_copies"]} 次时，暴露度停在 {fmt(r256["exposure_bits"])} 比特不再增长，采样概率却升至 {p256:.1f}%。'), {
        'copies-lbl': {'text': bi(f'Extra copies: {r256["extra_copies"]}', f'额外插入：{r256["extra_copies"]} 次'), 'fill': WHITE},
        'exp-bar': {'fill': BLUE},
        'exp-val': {'fill': BLUE},
        'prob-bar': {'width': prob_w(r256['canary_probability']), 'fill': YELLOW},
        'prob-val': {'fill': YELLOW, 'text': f'{p256:.1f}%'},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small count model, rank hits its ceiling once a symbol leads, so rank and sampling chance measure different things.',
                 '在这个小计数模型里，符号登顶后排名就会饱和，因此排名暴露度与采样概率衡量的不是同一件事。'), {
        'prob-bar': {'fill': TEAL}, 'prob-val': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


name = 'canary-rank-vs-probability'
dims[name] = scene_canary_rank_vs_prob().write(OUT, name)
print(json.dumps(dims))
