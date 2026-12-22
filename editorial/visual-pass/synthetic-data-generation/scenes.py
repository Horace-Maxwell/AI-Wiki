import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('synthetic-data-generation')
d = ns['demo']()

m_joint = d['models']['joint']
m_ind = d['models']['independent']
m_bal = d['models']['balanced']

tv_j, acc_j = float(m_joint['total_variation']), float(m_joint['heldout_accuracy'])
tv_i, acc_i = float(m_ind['total_variation']), float(m_ind['heldout_accuracy'])
pop_i = float(d['independent_population_accuracy'])
tv_b, acc_b = float(m_bal['total_variation']), float(m_bal['heldout_accuracy'])

OUT = R / 'public' / 'anim' / 'synthetic-data-generation'


def scene_fidelity_vs_utility():
    sc = Scene(bi('Made-up rows can look right and teach wrong',
                  '造出的数据像样，却可能教错'), h=304)

    # Top active generator badge
    sc.rect('g-box', 18, 16, 364, 42, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.text('g-txt', 200, 42,
            bi('Method: copy whole combinations',
               '方法：按整行组合生成'),
            size=13, fill=BLUE, weight=700, o=0)

    # Two live bars: TV distance (0..0.5, lower = closer) and Held-out accuracy (0..1.0, higher = better)
    BX, BW = 132, 184
    sc.text('tv-l', 18, 102, bi('Gap from real', '与真实的差距'), size=13, fill=RED, anchor='start', weight=700, o=0)
    sc.rect('tv-t', BX, 86, BW, 24, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('tv-b', BX, 86, max(3.0, BW * (tv_j / 0.5)), 24, fill=TEAL, rx=4, o=0)
    sc.text('tv-v', BX + BW + 10, 103, f'{tv_j:.2f}', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.text('ac-l', 18, 146, bi('Test accuracy', '测试准确率'), size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.rect('ac-t', BX, 130, BW, 24, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('ac-b', BX, 130, BW * acc_j, 24, fill=TEAL, rx=4, o=0)
    sc.text('ac-v', BX + BW + 10, 147, f'{acc_j:.2f}', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Sub-note card
    sc.rect('n-box', 18, 174, 364, 46, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('n-txt', 200, 202,
            bi('Each column and the link both match',
               '各列比例和列间关系都对得上'),
            size=13, fill=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 244, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 267,
            bi('Keep the link; test on rows set aside',
               '保住关系，并用留出的数据检验'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Joint generator -> TV = 0.00, held-out acc = 0.90
    sc.change(
        bi(f"Made-up table: the answer mostly says if two yes/no inputs differ. Copying whole rows' odds, a model scores {acc_j:.2f}.",
           f"虚构表格：答案多半表示两个是否项是否不同。按整行组合的比例造数据，得分 {acc_j:.2f}。"),
        {
            'g-box': {'o': 1, 'stroke': YELLOW}, 'g-txt': {'o': 1, 'fill': YELLOW},
            'tv-l': {'o': 1}, 'tv-t': {'o': 1}, 'tv-b': {'o': 1, 'fill': YELLOW}, 'tv-v': {'o': 1, 'fill': YELLOW},
            'ac-l': {'o': 1}, 'ac-t': {'o': 1}, 'ac-b': {'o': 1, 'fill': YELLOW}, 'ac-v': {'o': 1, 'fill': YELLOW},
            'n-box': {'o': 1}, 'n-txt': {'o': 1},
        },
    )

    # Step 2: Independent columns -> TV jumps to 0.40, acc drops to 0.74 (pop rule 0.50!)
    sc.change(
        bi(f"Make each column on its own and the link is lost: gap {tv_i:.2f}. The {acc_i:.2f} score is partly luck; exact column mixes give {pop_i:.2f}.",
           f"各列单独生成，关系就丢了：差距 {tv_i:.2f}。{acc_i:.2f} 的得分有运气成分，精确按单列比例只得 {pop_i:.2f}。"),
        {
            'g-box': {'stroke': RED},
            'g-txt': {'text': bi('Method: make each column on its own',
                                 '方法：每一列单独生成'), 'fill': RED},
            'tv-b': {'width': BW * (tv_i / 0.5), 'fill': YELLOW}, 'tv-v': {'text': f'{tv_i:.2f}', 'fill': YELLOW},
            'ac-b': {'width': BW * acc_i, 'fill': YELLOW}, 'ac-v': {'text': f'{acc_i:.2f}', 'fill': YELLOW},
            'n-txt': {'text': bi(f'With exact column mixes, score is {pop_i:.2f}',
                                 f'单列比例完全精确时，只得 {pop_i:.2f}'), 'fill': RED},
        },
    )

    # Step 3: Balanced condition prior (50/50) -> TV stays 0.30, yet held-out accuracy jumps back to 0.90!
    sc.change(
        bi(f"Now make both answers equally common but keep the link. The mix is off by {tv_b:.2f}, yet the score is {acc_b:.2f} again.",
           f"改为让两种答案各占一半、保留关系：整体分布偏了 {tv_b:.2f}，得分却又回到 {acc_b:.2f}。"),
        {
            'g-box': {'stroke': PURPLE},
            'g-txt': {'text': bi('Method: half of each answer, link kept',
                                 '方法：两类答案各半，保留关系'), 'fill': PURPLE},
            'tv-b': {'width': BW * (tv_b / 0.5), 'fill': RED}, 'tv-v': {'text': f'{tv_b:.2f}', 'fill': RED},
            'ac-b': {'width': BW * acc_b, 'fill': YELLOW}, 'ac-v': {'text': f'{acc_b:.2f}', 'fill': YELLOW},
            'n-txt': {'text': bi('Mix shifted, but the link survived ✓',
                                 '分布偏了，但关系还在 ✓'), 'fill': YELLOW},
        },
    )

    # Step 4: Takeaway
    sc.change(
        bi("In this table, keeping the link between inputs and answer mattered more for the score than matching the overall mix.",
           "在这张表里，对得分更要紧的是保住输入与答案的关系，而不是整体比例分毫不差。"),
        {
            'ac-b': {'fill': TEAL}, 'ac-v': {'fill': TEAL},
            'n-txt': {'fill': TEAL},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'fidelity-vs-utility': scene_fidelity_vs_utility().write(OUT, 'fidelity-vs-utility')}
print(json.dumps(dims))
