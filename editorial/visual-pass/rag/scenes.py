import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('rag')
demo_out = ns['demo']()

keys = ['00', '01', '10', '11']
p_orion = [float(demo_out['orion'][k]) for k in keys]
p_swap = [float(demo_out['swapped'][k]) for k in keys]
p_seq = [float(demo_out['ambiguous_sequence'][k]) for k in keys]
p_tok = [float(demo_out['ambiguous_token'][k]) for k in keys]

r_hi, r_lo, r_eq = 0.9, 0.1, 0.5
o00, o11 = p_orion[0], p_orion[3]
s00, s01 = p_seq[0], p_seq[1]
t_all = p_tok[0]

OUT = R / 'public' / 'anim' / 'rag'
dims = {}


def scene_retrieval_steers_and_splices():
    sc = Scene(bi('How retrieval weights steer the answer',
                  '检索权重与合并方式如何左右答案'), h=260)

    base_y, max_h = 182, 108

    def H(val):
        return val * max_h

    # Left panel: 2 retrieval weight bars
    sc.text('l-hdr', 84, 24, bi('retrieval', '检索权重'), size=13, color=GREY, weight=700, o=0)
    sc.text('l-sub', 84, 46, f'({r_hi}, {r_lo})', size=13, color=BLUE, weight=700, o=0)
    sc.line('base-l', 30, base_y, 138, base_y, stroke=GREY, width=1.5, o=0)

    sc.rect('rb0', 44, base_y - H(r_hi), 30, H(r_hi), fill=BLUE, rx=3, o=0)
    sc.rect('rb1', 94, base_y - H(r_lo), 30, H(r_lo), fill=BLUE, rx=3, o=0)
    sc.text('rl0', 59, 200, bi('doc 1', '通知 1'), size=13, color=BLUE, weight=700, o=0)
    sc.text('rl1', 109, 200, bi('doc 2', '通知 2'), size=13, color=BLUE, weight=700, o=0)

    sc.arrow('mid-arr', 146, 128, 174, 128, color=GREY, width=2, o=0)

    # Right panel: 4 answer probability bars (00✓, 01✗, 10✗, 11✓)
    sc.text('r-hdr', 281, 24, bi('4 answer chances', '4 种答案概率'), size=13, color=GREY, weight=700, o=0)
    sc.text('r-sub', 281, 46,
            bi(f'00 wins ({o00:.2f})', f'00 胜出 ({o00:.2f})'),
            size=13, color=TEAL, weight=700, o=0)
    sc.line('base-r', 184, base_y, 380, base_y, stroke=GREY, width=1.5, o=0)

    axs = [194, 242, 290, 338]
    alabs = ['00 ✓', '01 ✗', '10 ✗', '11 ✓']
    acols = [TEAL, RED, RED, TEAL]
    for j in range(4):
        hj = max(2.0, H(p_orion[j]))
        sc.rect(f'ab{j}', axs[j], base_y - hj, 30, hj, fill=acols[j], rx=3, o=0)
        sc.text(f'al{j}', axs[j] + 15, 200, alabs[j], size=13, color=acols[j], weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 216, 364, 34, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('bt', 200, 238,
            bi('Retrieval steers output; per-word sums mix docs',
               '检索权重左右输出；逐词独立求和可能拼串不同材料'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: (0.9, 0.1) selects 00 at 0.89
    s1 = {
        'l-hdr': {'o': 1}, 'l-sub': {'o': 1, 'fill': YELLOW}, 'base-l': {'o': 1},
        'rb0': {'o': 1, 'fill': YELLOW}, 'rb1': {'o': 1},
        'rl0': {'o': 1}, 'rl1': {'o': 1},
        'mid-arr': {'o': 1},
        'r-hdr': {'o': 1}, 'r-sub': {'o': 1, 'fill': YELLOW}, 'base-r': {'o': 1},
    }
    for j in range(4):
        s1[f'ab{j}'] = {'o': 1, 'fill': YELLOW if j == 0 else acols[j]}
        s1[f'al{j}'] = {'o': 1}
    sc.change(bi(f'In this made-up two-notice model, retrieval weights ({r_hi}, {r_lo}) favor the first notice, giving answer 00 chance {o00:.2f}.',
                 f'在这个双通知虚构模型里，检索权重 ({r_hi}, {r_lo}) 偏向第一份通知，令答案 00 概率达 {o00:.2f}。'), s1)

    # Step 2: Swap retrieval to (0.1, 0.9) -> generator stays frozen, answer flips to 11 (0.89)
    s2 = {
        'l-sub': {'text': f'({r_lo}, {r_hi})', 'fill': YELLOW},
        'rb0': {'y': base_y - H(r_lo), 'height': H(r_lo), 'fill': BLUE},
        'rb1': {'y': base_y - H(r_hi), 'height': H(r_hi), 'fill': YELLOW},
        'r-sub': {'text': bi(f'11 wins ({o00:.2f})', f'11 胜出 ({o00:.2f})'), 'fill': YELLOW},
    }
    for j in range(4):
        hj = max(2.0, H(p_swap[j]))
        s2[f'ab{j}'] = {'y': base_y - hj, 'height': hj, 'fill': YELLOW if j == 3 else acols[j]}
    sc.change(bi(f'Keep the generator frozen and flip retrieval to ({r_lo}, {r_hi}): the winning answer flips to 11 at {o00:.2f} from retrieval alone.',
                 f'冻结生成器不变，只把检索翻成 ({r_lo}, {r_hi})：仅因检错材料，输出便翻转为 11（{o00:.2f}）。'), s2)

    # Step 3: Tied retrieval (0.5, 0.5) under whole-answer sequence pooling -> 0.50 on 00 & 11, 0.004 on 01 & 10
    s3 = {
        'l-sub': {'text': f'({r_eq}, {r_eq})', 'fill': BLUE},
        'rb0': {'y': base_y - H(r_eq), 'height': H(r_eq), 'fill': BLUE},
        'rb1': {'y': base_y - H(r_eq), 'height': H(r_eq), 'fill': BLUE},
        'r-sub': {'text': bi(f'by answer: {s00:.2f} each', f'按整答：各 {s00:.2f}'), 'fill': YELLOW},
    }
    for j in range(4):
        hj = max(2.0, H(p_seq[j]))
        s3[f'ab{j}'] = {'y': base_y - hj, 'height': hj, 'fill': YELLOW if j in (0, 3) else RED}
    sc.change(bi(f'At an even ({r_eq}, {r_eq}) tie, summing whole answers per notice gives both valid pairs {s00:.2f} and mixed pairs only {s01:.3f}.',
                 f'当检索平分为 ({r_eq}, {r_eq}) 时，按整段答案汇总会让两组真答案各得 {s00:.2f}，错配组合仅 {s01:.3f}。'), s3)

    # Step 4: Tied retrieval (0.5, 0.5) under per-word token pooling -> all 4 flatten to 0.25
    s4 = {
        'r-sub': {'text': bi(f'by word: all {t_all:.2f}', f'按逐词：全为 {t_all:.2f}'), 'fill': YELLOW},
    }
    for j in range(4):
        hj = H(p_tok[j])
        s4[f'ab{j}'] = {'y': base_y - hj, 'height': hj, 'fill': YELLOW if j in (1, 2) else TEAL}
    sc.change(bi(f'Summing notices separately at each word flattens all 4 pairs to {t_all:.2f}, splicing unsupported combinations just as often.',
                 f'若在每个词位置分别对通知求和，4 种组合全被抹平为 {t_all:.2f}，拼出无依据的混搭答案。'), s4)

    # Step 5: Takeaway
    s5 = {'r-sub': {'fill': PURPLE}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for j in range(4):
        s5[f'ab{j}'] = {'fill': acols[j]}
    sc.change(bi('In this small position-independent table, retrieval weights steer which source speaks, and per-word mixing can splice facts.',
                 '在这个位置独立的小表模型里，检索权重决定采用哪份材料，而逐词混合可能把不同事实拼串。'), s5)

    return sc


for name, fn in [('retrieval-steers-and-splices', scene_retrieval_steers_and_splices)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
