import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('inter-annotator-agreement')
two_coder = ns['two_coder']

t_bal = np.array([[45, 5], [4, 46]], float)
t_rare = np.array([[90, 5], [4, 1]], float)

ao_bal, kap_bal, _ = two_coder(t_bal)
ao_rare, kap_rare, _ = two_coder(t_rare)

n_items = int(t_bal.sum())
ae_bal = float((t_bal.sum(1) / n_items) @ (t_bal.sum(0) / n_items))
ae_rare = float((t_rare.sum(1) / n_items) @ (t_rare.sum(0) / n_items))
ao_pct = int(round(ao_bal * 100))
rare_hits = int(t_rare[1, 1])

assert round(ao_bal, 2) == 0.91 and round(ao_rare, 2) == 0.91
assert round(kap_bal, 3) == 0.820 and round(kap_rare, 3) == 0.135

OUT = R / 'public' / 'anim' / 'inter-annotator-agreement'
dims = {}


def scene_chance_corrected_agreement():
    sc = Scene(bi('Why 91% agreement can barely beat luck',
                  '为什么 91% 的一致率可能只比运气好一点'), h=288)

    bx, bw = 24, 244

    def W_bar(v):
        return max(2.0, bw * v)

    x_ao = bx + W_bar(ao_bal)

    # Row 1: Balanced classes (50/50)
    y1, y2 = 66, 154
    sc.text('lbl-1', bx, y1 - 10,
            bi('Balanced classes (45 + 46 match)', '类别均衡（45 + 46 一致）'),
            size=13, color=WHITE, anchor='start', weight=700, o=0)
    sc.rect('bg-1', bx, y1, bw, 22, fill='#1b273d', rx=4, o=0)
    sc.rect('ao-1', bx, y1, 2, 22, fill=TEAL, rx=4, o=0)
    sc.rect('ae-1', bx, y1, 2, 22, fill='#41516e', rx=4, o=0)
    sc.text('ae-t1', bx + W_bar(ae_bal) / 2, y1 + 38,
            bi(f'Luck: {ae_bal:.3f}', f'运气：{ae_bal:.3f}'),
            size=13, color=GREY, weight=600, o=0)
    sc.text('k-1', 280, y1 + 16,
            bi(f'κ = {kap_bal:.3f} ✓', f'κ = {kap_bal:.3f} ✓'),
            size=14, color=TEAL, anchor='start', weight=700, o=0)

    # Row 2: Rare positive class (~95% negative)
    sc.text('lbl-2', bx, y2 - 10,
            bi('Rare class (90 + 1 match)', '正类稀有（90 + 1 一致）'),
            size=13, color=WHITE, anchor='start', weight=700, o=0)
    sc.rect('bg-2', bx, y2, bw, 22, fill='#1b273d', rx=4, o=0)
    sc.rect('ao-2', bx, y2, 2, 22, fill=RED, rx=4, o=0)
    sc.rect('ae-2', bx, y2, 2, 22, fill='#41516e', rx=4, o=0)
    sc.text('ae-t2', bx + W_bar(ae_rare) / 2, y2 + 38,
            bi(f'Luck: {ae_rare:.3f}', f'运气：{ae_rare:.3f}'),
            size=13, color=GREY, weight=600, o=0)
    sc.text('k-2', 280, y2 + 16,
            bi(f'κ = {kap_rare:.3f} ✗', f'κ = {kap_rare:.3f} ✗'),
            size=14, color=RED, anchor='start', weight=700, o=0)

    # Shared 91% raw-agreement marker (stops between rows so it crosses no text)
    sc.text('ao-hdr', x_ao, 26,
            bi(f'Raw agreement: {ao_pct}%', f'原始一致率：{ao_pct}%'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.line('ao-ln1', x_ao, 34, x_ao, y1 + 24, color=YELLOW, sw=1.6, dash='3 3', o=0)
    sc.line('ao-ln2', x_ao, y2 - 3, x_ao, y2 + 24, color=YELLOW, sw=1.6, dash='3 3', o=0)

    # Takeaway bar
    sc.rect('bar', 18, 240, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 240 + 17 + 5,
            bi('Measure agreement beyond what luck would give',
               '要看超出纯运气之外真正达成的一致'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Both tables reach 91% raw agreement
    sc.change(bi(f'On {n_items} synthetic items, two pairs of labelers both agree {ao_pct}% of the time. Raw percent agreement treats them identically.',
                 f'在 {n_items} 个合成样本上，两组标注者的原始一致率都是 {ao_pct}%，光看百分比毫无区别。'), {
        'lbl-1': {'o': 1}, 'bg-1': {'o': 1}, 'ao-1': {'o': 1, 'width': W_bar(ao_bal), 'fill': YELLOW},
        'lbl-2': {'o': 1}, 'bg-2': {'o': 1}, 'ao-2': {'o': 1, 'width': W_bar(ao_rare), 'fill': YELLOW},
        'ao-hdr': {'o': 1, 'fill': YELLOW},
        'ao-ln1': {'o': 1, 'stroke': YELLOW},
        'ao-ln2': {'o': 1, 'stroke': YELLOW},
    })

    # Step 2: Balanced classes — chance is only 0.500 -> kappa = 0.820
    sc.change(bi(f'With balanced classes, blind guessing matches {ae_bal:.3f} of items. Filling 82% of the room past luck gives kappa {kap_bal:.3f}.',
                 f'类别均衡时，瞎猜只能撞上 {ae_bal:.3f}；填满超出运气空间的 82%，得 κ = {kap_bal:.3f}。'), {
        'ao-hdr': {'fill': BLUE}, 'ao-ln1': {'stroke': BLUE}, 'ao-ln2': {'stroke': BLUE},
        'ao-1': {'fill': TEAL}, 'ao-2': {'fill': BLUE},
        'ae-1': {'o': 1, 'width': W_bar(ae_bal)},
        'ae-t1': {'o': 1, 'fill': YELLOW},
        'k-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Rare class — chance swallows 0.896 of the bar!
    sc.change(bi(f'When one class dominates, guessing with those rates already matches {ae_rare:.3f} by luck, leaving almost no real gain.',
                 f'当绝大多数样本同属一类时，按该比例瞎猜也有 {ae_rare:.3f} 一致，真正超出运气的只剩一丝。'), {
        'ae-t1': {'fill': GREY}, 'k-1': {'fill': TEAL},
        'ao-2': {'fill': RED},
        'ae-2': {'o': 1, 'width': W_bar(ae_rare)},
        'ae-t2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Kappa exposes rare-class disagreement (0.135)
    sc.change(bi(f'Because the pair agreed on only {rare_hits} rare item and clashed on 9, kappa drops to {kap_rare:.3f} despite {ao_pct}% raw agreement.',
                 f'两人在稀有类别上只一致 {rare_hits} 次、分歧 9 次，尽管总一致率 {ao_pct}%，κ 却只有 {kap_rare:.3f}。'), {
        'ae-t2': {'fill': GREY},
        'k-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Raw percent agreement flatters skewed labels. Chance-corrected scores ask how much room beyond luck was actually won.',
                 '原始百分比会美化偏斜标签；校正运气的系数才看清超出瞎猜的部分究竟达到了多少。'), {
        'k-2': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, fn in [('chance-corrected-agreement', scene_chance_corrected_agreement)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
