import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ngram-models')
demo_out = ns['demo']()
train = demo_out['training_sentences']
n_sent = len(train)

alpha = 0.5
m_bi = ns['fit'](train, 2, 0.0)
m_tri = ns['fit'](train, 3, 0.0)
m_sm = ns['fit'](train, 3, alpha)

vocab_n = len(m_sm['vocabulary'])
other_n = vocab_n - 2

bi_d = ns['distribution'](m_bi, ['birds'])
tri_d = ns['distribution'](m_tri, ['blue', 'birds'])
sm_d = ns['distribution'](m_sm, ['blue', 'birds'])

bi_fly, bi_sing = bi_d['fly'], bi_d['sing']
tri_fly, tri_sing = tri_d['fly'], tri_d['sing']
sm_fly, sm_sing = sm_d['fly'], sm_d['sing']
sm_other = 1.0 - sm_fly - sm_sing

f_bi_fly = F(bi_fly).limit_denominator(24)
f_bi_sing = F(bi_sing).limit_denominator(24)
f_sm_fly = F(sm_fly).limit_denominator(24)
f_sm_sing = F(sm_sing).limit_denominator(24)
f_sm_other = F(sm_other).limit_denominator(24)

OUT = R / 'public' / 'anim' / 'ngram-models'
dims = {}


def scene_history_and_smoothing_tradeoff():
    sc = Scene(bi('How longer history creates zeros',
                  '历史变长为何产生零概率及平滑代价'), h=260)

    # Top row: context tokens ["blue"] ["birds"] -> next?
    sc.rect('t-blue', 62, 22, 78, 30, fill='#182338', stroke=GREY, sw=1.4, rx=5, o=0)
    sc.text('tx-blue', 101, 42, bi('"blue"', '“blue”'), size=13, color=GREY, weight=700, o=0)

    sc.rect('t-birds', 152, 22, 82, 30, fill='#182338', stroke=BLUE, sw=1.4, rx=5, o=0)
    sc.text('tx-birds', 193, 42, bi('"birds"', '“birds”'), size=13, color=WHITE, weight=700, o=0)

    sc.rect('win', 148, 18, 90, 38, fill='none', stroke=BLUE, sw=2.2, dash='4 3', rx=7, o=0)
    sc.text('nx-lbl', 306, 42, bi('→ next?', '→ 下一词？'), size=13, color=GREY, weight=700, o=0)

    # Middle probability bars: "fly", "sing", "other 7"
    base_y, max_h = 182, 94

    def H(p):
        return p * max_h

    sc.line('base', 44, base_y, 356, base_y, stroke=GREY, width=1.5, o=0)

    sc.rect('b-fly', 78, base_y - H(bi_fly), 44, H(bi_fly), fill=BLUE, rx=3, o=0)
    sc.text('v-fly', 100, 74, str(f_bi_fly), size=13, color=BLUE, weight=700, o=0)
    sc.text('l-fly', 100, 200, bi('"fly"', '“fly”'), size=13, color=BLUE, weight=700, o=0)

    sc.rect('b-sing', 178, base_y - H(bi_sing), 44, H(bi_sing), fill=TEAL, rx=3, o=0)
    sc.text('v-sing', 200, 74, str(f_bi_sing), size=13, color=TEAL, weight=700, o=0)
    sc.text('l-sing', 200, 200, bi('"sing"', '“sing”'), size=13, color=TEAL, weight=700, o=0)

    sc.rect('b-oth', 278, base_y, 44, 0, fill=PURPLE, rx=3, o=0)
    sc.text('v-oth', 300, 74, str(f_sm_other), size=13, color=PURPLE, weight=700, o=0)
    sc.text('l-oth', 300, 200,
            bi(f'other {other_n}', f'其余 {other_n} 项'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 216, 364, 34, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('bt', 200, 238,
            bi('More history hits zero; smoothing taxes seen words',
               '历史变长会产生零概率；平滑靠分摊已见词的概率来补零'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: 1-word memory "birds" -> fly 2/3, sing 1/3
    sc.change(bi(f'In {n_sent} made-up sentences, looking back one word at "birds" gives "fly" chance {f_bi_fly} and "sing" chance {f_bi_sing}.',
                 f'在 {n_sent} 句虚构语料里，只记前 1 个词“birds”时，“fly”概率为 {f_bi_fly}，“sing”为 {f_bi_sing}。'), {
        't-blue': {'o': 1}, 'tx-blue': {'o': 1},
        't-birds': {'o': 1}, 'tx-birds': {'o': 1},
        'win': {'o': 1, 'stroke': YELLOW},
        'nx-lbl': {'o': 1}, 'base': {'o': 1},
        'b-fly': {'o': 1, 'fill': YELLOW}, 'v-fly': {'o': 1, 'fill': YELLOW}, 'l-fly': {'o': 1},
        'b-sing': {'o': 1, 'fill': YELLOW}, 'v-sing': {'o': 1, 'fill': YELLOW}, 'l-sing': {'o': 1},
    })

    # Step 2: Stretch window to 2 words "blue birds" -> fly 1, sing 0
    sc.change(bi('Stretch memory to two words ("blue birds"): only "fly" followed it (1), so "sing" drops to 0.',
                 '把记忆拉长到前 2 个词（“blue birds”）：后面只见过“fly”（1），“sing”跌成 0。'), {
        't-blue': {'stroke': BLUE}, 'tx-blue': {'fill': WHITE},
        'win': {'x': 58, 'width': 180, 'stroke': YELLOW},
        'b-fly': {'y': base_y - H(tri_fly), 'height': H(tri_fly), 'fill': BLUE},
        'v-fly': {'text': fmt(tri_fly), 'fill': BLUE},
        'b-sing': {'y': base_y, 'height': 0, 'fill': RED},
        'v-sing': {'text': fmt(tri_sing), 'fill': YELLOW},
        'l-sing': {'fill': YELLOW},
    })

    # Step 3: Add 0.5 smoothing across 9 targets -> sing rises to 1/11, other 7 get 7/11
    sc.change(bi(f'Adding {alpha} to all {vocab_n} targets lifts "sing" from zero to {f_sm_sing} and gives the other seven targets {f_sm_other}.',
                 f'给全部 {vocab_n} 个目标各加 {alpha} 后，“sing”从零升到 {f_sm_sing}，其余七项合计分走 {f_sm_other}。'), {
        'win': {'stroke': BLUE},
        'b-fly': {'y': base_y - H(sm_fly), 'height': H(sm_fly)},
        'v-fly': {'text': str(f_sm_fly)},
        'b-sing': {'y': base_y - H(sm_sing), 'height': H(sm_sing), 'fill': YELLOW},
        'v-sing': {'text': str(f_sm_sing), 'fill': YELLOW},
        'l-sing': {'fill': YELLOW},
        'b-oth': {'o': 1, 'y': base_y - H(sm_other), 'height': H(sm_other), 'fill': YELLOW},
        'v-oth': {'o': 1, 'fill': YELLOW},
        'l-oth': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Spotlight the cost paid by "fly" (1 -> 3/11)
    sc.change(bi(f'That rescue is not free: the seen word "fly" had to drop from 1 down to {f_sm_fly} to pay for those shares.',
                 f'这种补零并非免费：原本观测到的“fly”必须从 1 降到 {f_sm_fly}，才能腾出这些份额。'), {
        'b-sing': {'fill': TEAL}, 'v-sing': {'fill': TEAL}, 'l-sing': {'fill': TEAL},
        'b-oth': {'fill': PURPLE}, 'v-oth': {'fill': PURPLE}, 'l-oth': {'fill': PURPLE},
        'b-fly': {'fill': YELLOW}, 'v-fly': {'fill': YELLOW}, 'l-fly': {'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small made-up corpus, longer history creates empty counts, and smoothing removes zeros by taxing observed words.',
                 '在这个小型虚构语料里，历史越长越容易遇到零计数，而平滑靠分摊已见词的概率来消除零。'), {
        'b-fly': {'fill': BLUE}, 'v-fly': {'fill': BLUE}, 'l-fly': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('history-and-smoothing-tradeoff', scene_history_and_smoothing_tradeoff)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
