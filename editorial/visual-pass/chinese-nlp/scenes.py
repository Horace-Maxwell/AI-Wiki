import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('chinese-nlp')
demo = ns['demo']()

text = demo['text']                          # '南京市长江大桥'
seed_idx = demo['single_seed']['index']      # 3 ('长')
fine_exp = demo['single_seed']['fine']       # [3, 4]
coarse_exp = demo['single_seed']['coarse']   # [3, 4, 5, 6]

e_char = demo['coarse']['expected_selected']   # 1.05
e_fine = demo['fine']['expected_expanded']     # 2.267625
e_coarse = demo['coarse']['expected_expanded'] # 3.0696

OUT = R / 'public' / 'anim' / 'chinese-nlp'
dims = {}


def scene_word_closure_budget():
    sc = Scene(bi('How whole-word expansion inflates masking',
                  '整词扩展如何放大遮盖比例'), h=296)

    # Top row: 7 character tiles for "南京市长江大桥" (fine grouping)
    # Bottom row: same 7 character tiles (coarse grouping)
    x0 = 96
    cw, ch, gap = 36, 34, 4

    def cx(i):
        return x0 + i * (cw + gap)

    # Row 1 (Fine): y=30
    y_fine = 30
    sc.text('lbl-f', 88, y_fine + 22, bi('fine', '细分'), size=13, fill=TEAL, anchor='end', weight=700, o=0)
    for i, ch_txt in enumerate(text):
        sc.rect(f'f-{i}', cx(i), y_fine, cw, ch, fill='#172136', stroke=DIM, sw=1.5, rx=5, o=0)
        sc.text(f'tf-{i}', cx(i) + cw / 2, y_fine + 22, ch_txt, size=14, fill=WHITE, weight=700, o=0)

    # Word boundary dividers for fine: after index 2 (pos 3) and index 4 (pos 5)
    sc.line('div-f1', cx(3) - 2, y_fine - 4, cx(3) - 2, y_fine + ch + 4, stroke=TEAL, width=2.2, dash='3 2', o=0)
    sc.line('div-f2', cx(5) - 2, y_fine - 4, cx(5) - 2, y_fine + ch + 4, stroke=TEAL, width=2.2, dash='3 2', o=0)

    # Row 2 (Coarse): y=90
    y_coarse = 90
    sc.text('lbl-c', 88, y_coarse + 22, bi('coarse', '粗分'), size=13, fill=PURPLE, anchor='end', weight=700, o=0)
    for i, ch_txt in enumerate(text):
        sc.rect(f'c-{i}', cx(i), y_coarse, cw, ch, fill='#172136', stroke=DIM, sw=1.5, rx=5, o=0)
        sc.text(f'tc-{i}', cx(i) + cw / 2, y_coarse + 22, ch_txt, size=14, fill=WHITE, weight=700, o=0)

    # Word boundary divider for coarse: after index 2 (pos 3)
    sc.line('div-c1', cx(3) - 2, y_coarse - 4, cx(3) - 2, y_coarse + ch + 4, stroke=PURPLE, width=2.2, dash='3 2', o=0)

    # Expected masked characters bars (y=158..258)
    bx0 = 112
    scale = 65.0  # 3.07 -> ~200 px (ends at 312, room for label)
    bh = 24

    sc.text('bar-hdr', 200, 148, bi('average characters hidden (15% pick chance)', '平均遮盖字数（抽中概率 15%）'),
            size=13, fill=GREY, weight=700, o=0)

    # Bar 1: char seed only (1.05)
    sc.text('bl-1', 102, 178, bi('picked only', '只算抽中'), size=13, fill=BLUE, anchor='end', o=0)
    sc.rect('b-1', bx0, 161, e_char * scale, bh, fill=BLUE, rx=4, o=0)
    sc.text('bv-1', bx0 + e_char * scale + 8, 178, f'{e_char:.2f}', size=13, fill=BLUE, anchor='start', weight=700, o=0)

    # Bar 2: fine expansion (starts at e_char width, grows to e_fine!)
    sc.text('bl-2', 102, 212, bi('fine words', '细分整词'), size=13, fill=TEAL, anchor='end', o=0)
    sc.rect('b-2', bx0, 195, e_char * scale, bh, fill=TEAL, rx=4, o=0)
    sc.text('bv-2', bx0 + e_char * scale + 8, 212, f'{e_char:.2f}', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Bar 3: coarse expansion (starts at e_char width, grows to e_coarse!)
    sc.text('bl-3', 102, 246, bi('coarse words', '粗分整词'), size=13, fill=PURPLE, anchor='end', o=0)
    sc.rect('b-3', bx0, 229, e_char * scale, bh, fill=PURPLE, rx=4, o=0)
    sc.text('bv-3', bx0 + e_char * scale + 8, 246, f'{e_char:.2f}', size=13, fill=PURPLE, anchor='start', weight=700, o=0)

    # Step 1: Single seed character at index 3 ('长')
    s1 = {'lbl-f': {'o': 1}, 'bar-hdr': {'o': 1}, 'bl-1': {'o': 1}, 'b-1': {'o': 1, 'fill': YELLOW}, 'bv-1': {'o': 1, 'fill': YELLOW}}
    for i in range(len(text)):
        s1[f'f-{i}'] = {'o': 1}; s1[f'tf-{i}'] = {'o': 1}
    s1[f'f-{seed_idx}'] = {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'}
    s1[f'tf-{seed_idx}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Made-up example: training hides characters to guess. Each of 7 is picked with 15% chance, {e_char:.2f} on average.',
                 f'虚构例子：训练时遮住一些字让模型猜。7 个字各有 15% 概率被抽中，平均 {e_char:.2f} 个。'), s1)

    # Step 2: Fine word boundaries expand seed 3 -> positions 3, 4 (2 chars)
    s2 = {
        'b-1': {'fill': BLUE}, 'bv-1': {'fill': BLUE},
        'div-f1': {'o': 1}, 'div-f2': {'o': 1},
        'bl-2': {'o': 1}, 'b-2': {'o': 1, 'width': e_fine * scale, 'fill': YELLOW},
        'bv-2': {'o': 1, 'x': bx0 + e_fine * scale + 8, 'text': f'{e_fine:.2f}', 'fill': YELLOW},
    }
    for i in fine_exp:
        s2[f'f-{i}'] = {'stroke': YELLOW, 'fill': '#2b2818'}
        s2[f'tf-{i}'] = {'fill': YELLOW}
    sc.change(bi(f'Say 长 is picked and its whole short word is hidden: {len(fine_exp)} characters. Over all possible picks, the average is {e_fine:.2f}.',
                 f'假设抽中“长”，并遮住它所在的整个短词，就是 {len(fine_exp)} 个字。把各种抽法平均，是 {e_fine:.2f} 个。'), s2)

    # Step 3: Coarse word boundaries expand same seed 3 -> positions 3, 4, 5, 6 (4 chars)
    s3 = {
        'b-2': {'fill': TEAL}, 'bv-2': {'fill': TEAL},
        'lbl-c': {'o': 1}, 'div-c1': {'o': 1},
        'bl-3': {'o': 1}, 'b-3': {'o': 1, 'width': e_coarse * scale, 'fill': YELLOW},
        'bv-3': {'o': 1, 'x': bx0 + e_coarse * scale + 8, 'text': f'{e_coarse:.2f}', 'fill': YELLOW},
    }
    for i in fine_exp:
        s3[f'f-{i}'] = {'stroke': TEAL, 'fill': '#14332d'}
        s3[f'tf-{i}'] = {'fill': TEAL}
    for i in range(len(text)):
        s3[f'c-{i}'] = {'o': 1}; s3[f'tc-{i}'] = {'o': 1}
    for i in coarse_exp:
        s3[f'c-{i}'] = {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'}
        s3[f'tc-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'With longer words, the same pick hides {len(coarse_exp)} characters, and the average rises to {e_coarse:.2f}.',
                 f'如果词分得更长，同样抽中“长”就要遮 {len(coarse_exp)} 个字，平均升到 {e_coarse:.2f} 个。'), s3)

    # Step 4: Takeaway
    s4 = {'b-3': {'fill': PURPLE}, 'bv-3': {'fill': PURPLE}}
    for i in coarse_exp:
        s4[f'c-{i}'] = {'stroke': PURPLE, 'fill': '#251c3d'}
        s4[f'tc-{i}'] = {'fill': PURPLE}
    sc.change(bi('So hiding the whole word of every picked character hides more than planned, and here longer words hide more.',
                 '所以，抽中一个字就遮整个词，实际遮得比原计划多；本例中词越长，遮得越多。'), s4)

    return sc


dims['word-closure-budget'] = scene_word_closure_budget().write(OUT, 'word-closure-budget')
print(json.dumps(dims))
