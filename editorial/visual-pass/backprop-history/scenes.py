import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'backprop-history'
dims = {}

# True-distance timeline coordinates (1970..1986 -> x = 132..372, 15 px/year)
y0_yr, y1_yr = 1970, 1986


def X(yr):
    return 132.0 + (yr - y0_yr) / (y1_yr - y0_yr) * 240.0


def scene_converging_lines():
    sc = Scene(bi('Separate threads behind backpropagation',
                  '汇入反向传播的几条不同研究脉络'), h=266)

    # Three achievement tracks
    sc.text('tr1-l', 120, 48, bi('Reverse deriv.', '反向导数计算'), size=13, color=GREY, anchor='end', weight=600, o=0)
    sc.text('tr2-l', 120, 96, bi('Program AD', '程序自动求导'), size=13, color=GREY, anchor='end', weight=600, o=0)
    sc.text('tr3-l', 120, 144, bi('Hidden units', '隐藏层训练'), size=13, color=GREY, anchor='end', weight=600, o=0)

    sc.line('g1', 128, 44, 376, 44, color=DIM, sw=1.2, o=0)
    sc.line('g2', 128, 92, 376, 92, color=DIM, sw=1.2, o=0)
    sc.line('g3', 128, 140, 376, 140, color=DIM, sw=1.2, o=0)

    # Track 1: Linnainmaa 1970 work -> 1976 publication
    sc.line('sp70', X(1970), 44, X(1976), 44, color=BLUE, sw=3.6, o=0)
    sc.circle('d70', X(1970), 44, 5.0, fill=BLUE, o=0)
    sc.circle('d76', X(1976), 44, 4.5, fill=BLUE, o=0)
    sc.text('t70', (X(1970) + X(1976)) / 2, 28,
            bi('Linnainmaa 1970–1976', 'Linnainmaa 1970–1976发表'),
            size=13, color=BLUE, weight=600, o=0)

    # Track 2: Werbos 1974 thesis & Speelpenning 1980 automatic reverse code
    sc.circle('d74', X(1974), 92, 5.0, fill=PURPLE, o=0)
    sc.text('t74', X(1974) - 6, 76, bi('Werbos', 'Werbos论文'), size=13, color=PURPLE, weight=600, o=0)

    sc.circle('d80', X(1980), 92, 5.0, fill=PURPLE, o=0)
    sc.text('t80', X(1980) - 6, 112, bi('Speelpenning', 'Speelpenning实现'),
            size=13, color=PURPLE, anchor='end', weight=600, o=0)

    # Track 3: 1986 Nature paper (Rumelhart, Hinton & Williams)
    sc.circle('d86', X(1986), 140, 6.0, fill=TEAL, o=0)
    sc.text('t86', 360, 159,
            bi('Rumelhart et al. (not a brain model)', 'Rumelhart等（明确非脑模型）'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    # Converging historical threads into 1986
    sc.arrow('ar1', X(1976) + 6, 47, X(1986) - 7, 134, color=BLUE, sw=1.8, dash='4 3', o=0)
    sc.arrow('ar2', X(1980) + 6, 95, X(1986) - 8, 137, color=PURPLE, sw=1.8, dash='4 3', o=0)

    # True-scale bottom timeline axis (1970..1986)
    sc.line('tl', X(1970), 172, X(1986), 172, color=GREY, sw=1.6, o=0)
    for yr in (1970, 1974, 1980, 1986):
        sc.line(f'tk{yr}', X(yr), 168, X(yr), 176, color=GREY, sw=1.6, o=0)
        sc.text(f'yl{yr}', X(yr), 192, str(yr), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 212, 360, 38, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 236,
            bi('Define the achievement before assigning credit',
               '讨论历史优先权前，先界定指的是哪一项贡献'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Reverse differentiation (1970 / 1976)
    s1 = {'tl': {'o': 1}, 'tr1-l': {'o': 1, 'fill': YELLOW}, 'g1': {'o': 1},
          'sp70': {'o': 1, 'stroke': YELLOW}, 'd70': {'o': 1, 'fill': YELLOW},
          'd76': {'o': 1, 'fill': YELLOW}, 't70': {'o': 1, 'fill': YELLOW}}
    for yr in (1970, 1974, 1980, 1986):
        s1[f'tk{yr}'] = {'o': 1}
        s1[f'yl{yr}'] = {'o': 1}
    sc.change(bi("Surveys link Linnainmaa's 1970 work (published 1976) to reverse-order derivative and rounding-error calculations.",
                 '历史综述将 Linnainmaa 1970 年工作（1976 年发表）与逆序导数及舍入误差分析联系起来。'), s1)

    # Step 2: 1974 Werbos thesis & 1980 Speelpenning automatic reverse transformation
    sc.change(bi("Surveys next trace Werbos's 1974 thesis on derivative propagation and Speelpenning's 1980 automatic reverse code.",
                 '综述接着追踪了 Werbos 1974 年导数传播论文，以及 Speelpenning 1980 年的程序自动反向变换。'), {
        'tr1-l': {'fill': GREY}, 'sp70': {'stroke': BLUE},
        'd70': {'fill': BLUE}, 'd76': {'fill': BLUE}, 't70': {'fill': BLUE},
        'tr2-l': {'o': 1, 'fill': YELLOW}, 'g2': {'o': 1},
        'd74': {'o': 1, 'fill': YELLOW}, 't74': {'o': 1, 'fill': YELLOW},
        'd80': {'o': 1, 'fill': YELLOW}, 't80': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 1986 Nature paper on hidden representations
    sc.change(bi('In 1986, Rumelhart, Hinton, and Williams showed hidden-unit learning—noting independent variants and saying it is not a brain model.',
                 '1986 年 Rumelhart 等展示隐藏层表示学习，同时承认独立变体，并明言它不是可信的脑模型。'), {
        'tr2-l': {'fill': GREY}, 'd74': {'fill': PURPLE}, 't74': {'fill': PURPLE},
        'd80': {'fill': PURPLE}, 't80': {'fill': PURPLE},
        'tr3-l': {'o': 1, 'fill': YELLOW}, 'g3': {'o': 1},
        'd86': {'o': 1, 'fill': YELLOW}, 't86': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Distinct threads meeting
    sc.change(bi('Reverse derivatives, automatic differentiation, and hidden-unit training meet here, yet they are distinct historical claims.',
                 '反向求导、自动微分实现与隐藏单元训练在此交汇，但它们对应各自不同的历史归属问题。'), {
        'tr3-l': {'fill': GREY}, 'd86': {'fill': TEAL}, 't86': {'fill': TEAL},
        'ar1': {'o': 1, 'stroke': YELLOW}, 'ar2': {'o': 1, 'stroke': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Before asking who invented backpropagation first, state which ingredient you mean and what record supports it.',
                 '追问“谁最先发明反向传播”之前，应先指明所谈的是哪项成分、依据哪类文献记录。'), {
        'ar1': {'stroke': BLUE}, 'ar2': {'stroke': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['converging-lines'] = scene_converging_lines().write(OUT, 'converging-lines')
print(json.dumps(dims))
