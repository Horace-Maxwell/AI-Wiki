import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('encoder-decoder')
encode = ns['encode']
dec_step = ns['step']

src = [1, 0]
target = ['A', 'B', 'EOS']

h1 = encode([src[0]])
ctx = encode(src)

s0 = 0.0
p1_map, s1 = dec_step('BOS', s0, ctx)
p2_map, s2 = dec_step('A', s1, ctx)
p3_map, s3 = dec_step('B', s2, ctx)

p1 = p1_map['A']
p2 = p2_map['B']
p3 = p3_map['EOS']
n_in = len(src)
n_out = len(target)

OUT = R / 'public' / 'anim' / 'encoder-decoder'


def scene_encode_then_decode():
    sc = Scene(bi('Reading one length, writing another',
                  '读入一种长度，输出另一种长度'), h=252)

    # Source input tiles (2 items)
    sc.rect('in1-box', 28, 22, 48, 32, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('in1-txt', 52, 43, f'{src[0]}', size=15, fill=BLUE, weight=700, o=0)
    sc.arrow('in1-arr', 52, 58, 52, 88, stroke=BLUE, width=1.8, o=0)

    sc.rect('in2-box', 92, 22, 48, 32, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('in2-txt', 116, 43, f'{src[1]}', size=15, fill=BLUE, weight=700, o=0)
    sc.arrow('in2-arr', 116, 58, 116, 88, stroke=BLUE, width=1.8, o=0)

    # Encoder card with animated state gauge
    sc.rect('enc-card', 20, 94, 128, 110, fill='#172136', stroke=PURPLE, sw=1.6, rx=8, o=0)
    sc.text('enc-lbl', 84, 118, bi('encoder', '编码器'), size=14, fill=WHITE, weight=700, o=0)
    sc.rect('enc-trk', 34, 136, 100, 16, fill='#23304d', rx=5, o=0)
    sc.rect('enc-bar', 34, 136, 1, 16, fill=YELLOW, rx=5, o=0)
    sc.text('enc-val', 84, 182, f'{h1:.2f}', size=15, fill=YELLOW, weight=700, o=0)

    # Bridge arrow passing representation to decoder
    sc.arrow('ctx-arr', 152, 144, 190, 144, stroke=PURPLE, width=2.2, o=0)

    # Decoder card (3 target steps)
    sc.rect('dec-card', 196, 22, 184, 182, fill='#172136', stroke=TEAL, sw=1.6, rx=8, o=0)
    sc.text('dec-lbl', 288, 46, bi(f'decoder ({n_out} steps)', f'解码器（{n_out} 步）'),
            size=14, fill=WHITE, weight=700, o=0)

    rows = [
        (74, bi('start → A', '开始 → A'), p1),
        (120, bi('A → B', 'A → B'), p2),
        (166, bi('B → end', 'B → 结束'), p3),
    ]
    bar_scale = 100.0  # 0..0.54 mapped to 0..54 px
    for k, (ry, lbl, prob) in enumerate(rows):
        sc.text(f'dlbl-{k}', 208, ry + 13, lbl, size=13, fill=WHITE, anchor='start', weight=600, o=0)
        sc.rect(f'dtrk-{k}', 278, ry, 54, 16, fill='#23304d', rx=4, o=0)
        sc.rect(f'dbar-{k}', 278, ry, 1, 16, fill=TEAL, rx=4, o=0)
        sc.text(f'dval-{k}', 370, ry + 13, f'{prob:.2f}', size=13, fill=TEAL, anchor='end', weight=700, o=0)

    # Takeaway line at bottom
    sc.text('takeaway', 200, 234,
            bi(f'{n_in} inputs → representation → {n_out} output steps',
               f'{n_in} 个输入 → 编码表示 → {n_out} 步输出'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Read first input 1 -> encoder state 0.76
    sc.change(bi(f'Start with input [{src[0]}, {src[1]}]. Reading the first number moves the encoder state to {h1:.2f}.',
                 f'输入有两个数 [{src[0]}, {src[1]}]。编码器先读第一个数，状态升到 {h1:.2f}。'), {
        'in1-box': {'o': 1, 'stroke': YELLOW},
        'in1-txt': {'o': 1, 'fill': YELLOW},
        'in1-arr': {'o': 1, 'stroke': YELLOW},
        'in2-box': {'o': 1},
        'in2-txt': {'o': 1},
        'enc-card': {'o': 1},
        'enc-lbl': {'o': 1},
        'enc-trk': {'o': 1},
        'enc-bar': {'o': 1, 'width': 100.0 * h1, 'fill': YELLOW},
        'enc-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Read second input 0 -> encoder state updates in place to 0.36
    sc.change(bi(f'Reading the second number, {src[1]}, updates that state to {ctx:.2f}, representing this input.',
                 f'再读入第二个数 {src[1]}，状态更新为 {ctx:.2f}，作为这段输入的表示。'), {
        'in1-box': {'stroke': BLUE},
        'in1-txt': {'fill': BLUE},
        'in1-arr': {'stroke': BLUE},
        'in2-box': {'stroke': YELLOW},
        'in2-txt': {'fill': YELLOW},
        'in2-arr': {'o': 1, 'stroke': YELLOW},
        'enc-bar': {'width': 100.0 * ctx, 'fill': YELLOW},
        'enc-val': {'text': f'{ctx:.2f}', 'fill': YELLOW},
    })

    # Step 3: Pass representation 0.36 to decoder; step 1 scores target A from start marker
    sc.change(bi(f'The decoder receives {ctx:.2f} and a start marker, giving first target A probability {p1:.2f}.',
                 f'解码器接收 {ctx:.2f} 和开始标记，给第一个目标 A 算出概率 {p1:.2f}。'), {
        'in2-box': {'stroke': BLUE},
        'in2-txt': {'fill': BLUE},
        'in2-arr': {'stroke': BLUE},
        'enc-bar': {'fill': PURPLE},
        'enc-val': {'fill': PURPLE},
        'ctx-arr': {'o': 1, 'stroke': YELLOW},
        'dec-card': {'o': 1},
        'dec-lbl': {'o': 1},
        'dlbl-0': {'o': 1, 'fill': YELLOW},
        'dtrk-0': {'o': 1},
        'dbar-0': {'o': 1, 'width': bar_scale * p1, 'fill': YELLOW},
        'dval-0': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Teacher forcing feeds true target A into step 2 -> scores B at 0.17
    sc.change(bi(f'In training, true target A becomes the next input, giving second target B probability {p2:.2f}.',
                 f'训练时把真实目标 A 作为下一步输入，给第二个目标 B 算出概率 {p2:.2f}。'), {
        'ctx-arr': {'stroke': PURPLE},
        'dlbl-0': {'fill': WHITE},
        'dbar-0': {'fill': TEAL},
        'dval-0': {'fill': TEAL},
        'dlbl-1': {'o': 1, 'fill': YELLOW},
        'dtrk-1': {'o': 1},
        'dbar-1': {'o': 1, 'width': bar_scale * p2, 'fill': YELLOW},
        'dval-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Feed target B into step 3 -> scores end marker at 0.38
    sc.change(bi(f'Target B then becomes the input to score the end marker at {p3:.2f}, completing {n_out} steps.',
                 f'再把 B 作为输入，给结束标记算出概率 {p3:.2f}，完成全部 {n_out} 步。'), {
        'dlbl-1': {'fill': WHITE},
        'dbar-1': {'fill': TEAL},
        'dval-1': {'fill': TEAL},
        'dlbl-2': {'o': 1, 'fill': YELLOW},
        'dtrk-2': {'o': 1},
        'dbar-2': {'o': 1, 'width': bar_scale * p3, 'fill': YELLOW},
        'dval-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('An encoder represents the input so a decoder can produce an output of another length step by step.',
                 '编码器负责表示输入，解码器再据此一步步生成另一种长度的输出。'), {
        'dlbl-2': {'fill': WHITE},
        'dbar-2': {'fill': TEAL},
        'dval-2': {'fill': TEAL},
        'takeaway': {'o': 1, 'fill': YELLOW},
    })

    return sc


dims = {'encode-then-decode': scene_encode_then_decode().write(OUT, 'encode-then-decode')}
print(json.dumps(dims))
