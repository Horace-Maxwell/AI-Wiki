import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('prompt-engineering')
demo_out = ns['demo']()
m = demo_out['metrics']

outputs = [0, 1, None, 0]
labels = [0, 1, 1, 1]
n_tot = len(labels)
n_val = sum(x is not None for x in outputs)
n_cor = sum(x is not None and x == y for x, y in zip(outputs, labels))

cov = F(m['coverage']).limit_denominator(16)
acc_val = F(m['accuracy_on_valid']).limit_denominator(16)
acc_end = F(m['end_to_end_accuracy']).limit_denominator(16)
assert cov * acc_val == acc_end

OUT = R / 'public' / 'anim' / 'prompt-engineering'
dims = {}


def scene_coverage_and_honest_denominator():
    sc = Scene(bi('Dropping broken outputs inflates accuracy',
                  '剔除无效输出为何会虚增准确率'), h=260)

    xs = [24, 114, 204, 294]
    bw = 82
    cxs = [x + bw / 2 for x in xs]

    # Top row: 4 response cards
    for i in range(n_tot):
        sc.rect(f'c{i}', xs[i], 20, bw, 40, fill='#182338', stroke=BLUE, sw=1.6, rx=6, o=0)
        sc.text(f'ct{i}', cxs[i], 45,
                bi(f'case {i + 1}', f'样本 {i + 1}'),
                size=13, color=WHITE, weight=700, o=0)

    # Three horizontal bars: coverage (3/4), valid-only accuracy (2/3), end-to-end accuracy (1/2)
    bx, max_w = 168, 196
    rys = [90, 130, 170]

    for k, ry in enumerate(rys):
        sc.rect(f'g{k}', bx, ry, max_w, 22, fill='none', stroke=DIM, sw=1.2, dash='3 3', rx=3, o=0)

    sc.text('l-cov', 158, 106,
            bi(f'valid: {cov}', f'覆盖率：{cov}'),
            size=13, color=BLUE, anchor='end', weight=700, o=0)
    sc.rect('b-cov', bx, 90, 0, 22, fill=BLUE, rx=3, o=0)

    sc.text('l-val', 158, 146,
            bi(f'valid only: {acc_val}', f'仅看合规：{acc_val}'),
            size=13, color=PURPLE, anchor='end', weight=700, o=0)
    sc.rect('b-val', bx, 130, 0, 22, fill=PURPLE, rx=3, o=0)

    sc.text('l-end', 158, 186,
            bi(f'all {n_tot} cases: {acc_end}', f'端到端：{acc_end}'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)
    sc.rect('b-end', bx, 170, max_w * float(acc_val), 22, fill=TEAL, rx=3, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 214, 364, 34, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('bt', 200, 236,
            bi('Count broken outputs as failures, never drop them',
               '无效输出必须计入分母，不能悄悄从评测里剔除'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: 4 test inputs
    s1 = {}
    for i in range(n_tot):
        s1[f'c{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'ct{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this check, {n_tot} hand-written outputs stand in for answers to a prompt that asks for a strict label format.',
                 f'在这个检查里，{n_tot} 条人工写好的输出充当提示的回答，提示要求严格的标签格式。'), s1)

    # Step 2: Format check -> 3 valid, 1 broken => coverage 3/4
    s2 = {
        'g0': {'o': 1},
        'l-cov': {'o': 1, 'fill': YELLOW},
        'b-cov': {'o': 1, 'width': max_w * float(cov), 'fill': YELLOW},
    }
    for i in (0, 1, 3):
        s2[f'c{i}'] = {'stroke': BLUE}
        s2[f'ct{i}'] = {'text': bi('valid ✓', '合规 ✓'), 'fill': BLUE}
    s2['c2'] = {'fill': '#261a26', 'stroke': YELLOW}
    s2['ct2'] = {'text': bi('broken ✗', '无效 ✗'), 'fill': YELLOW}
    sc.change(bi(f'Check format validity first: {n_val} responses parse cleanly, while {n_tot - n_val} is broken—giving coverage {cov}.',
                 f'先检查输出格式：{n_val} 条可正常解析，{n_tot - n_val} 条格式损坏，覆盖率为 {cov}。'), s2)

    # Step 3: Score only the 3 valid responses -> 2/3 (inflated)
    sc.change(bi(f'Among only the {n_val} valid responses, {n_cor} match the true label, giving {acc_val}—an inflated score if the broken case is dropped.',
                 f'若只看 {n_val} 条合规输出，其中 {n_cor} 条答对，得 {acc_val}——剔除损坏样本会虚增分数。'), {
        'c2': {'stroke': RED}, 'ct2': {'fill': RED},
        'l-cov': {'fill': BLUE}, 'b-cov': {'fill': BLUE},
        'c0': {'stroke': YELLOW}, 'ct0': {'text': bi('right ✓', '答对 ✓'), 'fill': YELLOW},
        'c1': {'stroke': YELLOW}, 'ct1': {'text': bi('right ✓', '答对 ✓'), 'fill': YELLOW},
        'c3': {'stroke': PURPLE}, 'ct3': {'text': bi('wrong ✗', '答错 ✗'), 'fill': PURPLE},
        'g1': {'o': 1},
        'l-val': {'o': 1, 'fill': YELLOW},
        'b-val': {'o': 1, 'width': max_w * float(acc_val), 'fill': YELLOW},
    })

    # Step 4: Multiply 3/4 * 2/3 -> compress bar in place to honest end-to-end 1/2
    sc.change(bi(f'Keep all {n_tot} inputs in the denominator: multiplying {cov} coverage by {acc_val} compresses true end-to-end accuracy to {acc_end}.',
                 f'把全部 {n_tot} 条留在分母里：覆盖率 {cov} 乘 {acc_val}，将真实端到端准确率压回 {acc_end}。'), {
        'c0': {'stroke': TEAL}, 'ct0': {'fill': TEAL},
        'c1': {'stroke': TEAL}, 'ct1': {'fill': TEAL},
        'l-val': {'fill': PURPLE}, 'b-val': {'fill': PURPLE},
        'g2': {'o': 1},
        'l-end': {'o': 1, 'fill': YELLOW},
        'b-end': {'o': 1, 'width': max_w * float(acc_end), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small audit, throwing away invalid outputs hid a failure—always report format coverage and end-to-end accuracy together.',
                 '在这个小例子里，丢掉无效输出掩盖了失败——评测提示应同时报告覆盖率与端到端准确率。'), {
        'l-end': {'fill': TEAL}, 'b-end': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('coverage-and-honest-denominator', scene_coverage_and_honest_denominator)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
