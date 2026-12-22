import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('supervised-finetuning')
d = ns['demo']()

w_tok = [w for w in d['token']['weights'] if w > 0]       # 6 weights: [1/6]*6
w_seq = [w for w in d['sequence']['weights'] if w > 0]    # 6 weights: [1/4, 1/4, 1/8, 1/8, 1/8, 1/8]
p_tok = float(d['token']['eos_after_y'])                  # ~0.499 -> 0.50
p_seq = float(d['sequence']['eos_after_y'])               # ~0.599 -> 0.60

OUT = R / 'public' / 'anim' / 'supervised-finetuning'


def scene_token_vs_example_weighting():
    sc = Scene(bi('Same answers, a different habit of stopping',
                  '回答相同，停下的习惯却不同'), h=304)

    # Top: 6 supervised response token weight bars (2 short + 4 long)
    sc.text('hdr', 200, 22,
            bi('How much each answer piece counts in training',
               '训练时每个回答词元占多大分量'),
            size=13, fill=GREY, weight=700, o=0)

    BASE_Y = 126
    MAX_H = 74.0  # 0.25 -> 74px
    # Group 1 (Short: Y, EOS): x=54, 102; Group 2 (Long: Y, Y, Y, EOS): x=188, 236, 284, 332
    XS = [54, 102, 188, 236, 284, 332]
    BW = 36
    toks = ['Y', bi('END', '结束'), 'Y', 'Y', 'Y', bi('END', '结束')]

    sc.line('base', 28, BASE_Y, 372, BASE_Y, stroke=GREY, sw=1.4, o=0)
    sc.text('grp1', 78, BASE_Y + 34, bi('Short reply', '短回答'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('grp2', 260, BASE_Y + 34, bi('Long reply', '长回答'), size=13, fill=PURPLE, weight=700, o=0)

    for i, cx in enumerate(XS):
        h = MAX_H * (w_tok[i] / 0.28)
        sc.rect(f'wb-{i}', cx - BW / 2, BASE_Y - h, BW, h, fill=BLUE if i < 2 else PURPLE, rx=4, o=0)
        sc.text(f'wt-{i}', cx, BASE_Y + 16, toks[i], size=13, fill=WHITE, weight=700, o=0)

    sc.text('w-val1', 78, 42, f'{w_tok[0]:.2f} each', size=13, fill=BLUE, weight=700, o=0)
    sc.text('w-val2', 260, 42, f'{w_tok[2]:.2f} each', size=13, fill=PURPLE, weight=700, o=0)

    # Bottom: Learned P(EOS | Y) bar (0..1.0)
    BX, BAR_W = 128, 188
    sc.text('p-lbl', 18, 206, bi('END after Y', 'Y 后结束'), size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.rect('p-tr', BX, 190, BAR_W, 24, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('p-bar', BX, 190, BAR_W * p_tok, 24, fill=TEAL, rx=4, o=0)
    sc.text('p-val', BX + BAR_W + 10, 207, f'{p_tok:.2f}', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('Same answers; the counting rule matters',
               '回答没变，分量怎么分很关键'),
            size=13, fill=YELLOW, weight=700, o=0)

    def w_bars(weights, hi_short=False, hi_long=False):
        u = {}
        for i in range(6):
            h = MAX_H * (weights[i] / 0.28)
            col = YELLOW if ((i < 2 and hi_short) or (i >= 2 and hi_long)) else (BLUE if i < 2 else PURPLE)
            u[f'wb-{i}'] = {'o': 1, 'y': BASE_Y - h, 'height': h, 'fill': col}
        return u

    # Step 1: Token averaging -> all 6 response targets get equal weight 1/6 (0.17)
    s1 = {
        'hdr': {'o': 1}, 'base': {'o': 1}, 'grp1': {'o': 1}, 'grp2': {'o': 1},
        'w-val1': {'o': 1, 'text': bi(f'{w_tok[0]:.2f} each', f'各 {w_tok[0]:.2f}'), 'fill': YELLOW},
        'w-val2': {'o': 1, 'text': bi(f'{w_tok[2]:.2f} each', f'各 {w_tok[2]:.2f}'), 'fill': YELLOW},
    }
    for i in range(6):
        s1[f'wt-{i}'] = {'o': 1}
    s1.update(w_bars(w_tok, True, True))
    sc.change(
        bi(f"Made-up data: a short answer, Y END, and a long one, Y Y Y END. Counting every piece equally gives each {w_tok[0]:.2f}.",
           f"虚构数据：短回答是“Y 结束”，长回答是“Y Y Y 结束”。按词元平均，每个占 {w_tok[0]:.2f}。"),
        s1,
    )

    # Step 2: Token averaging trains P(EOS | Y) to 0.50
    s2 = w_bars(w_tok, False, False)
    s2.update({
        'w-val1': {'fill': BLUE}, 'w-val2': {'fill': PURPLE},
        'p-lbl': {'o': 1}, 'p-tr': {'o': 1},
        'p-bar': {'o': 1, 'width': BAR_W * p_tok, 'fill': YELLOW},
        'p-val': {'o': 1, 'text': f'{p_tok:.2f}', 'fill': YELLOW},
    })
    sc.change(
        bi(f"After a Y, equal counting sees another Y and END equally often, so the model learns to stop half the time: {p_tok:.2f}.",
           f"按此计算，Y 之后接 Y 和接结束一样多，模型学到有一半机会停下：{p_tok:.2f}。"),
        s2,
    )

    # Step 3: Switch to example averaging -> short reply bars grow to 0.25, long reply bars shrink to 0.125!
    s3 = w_bars(w_seq, True, False)
    s3.update({
        'w-val1': {'text': bi(f'{w_seq[0]:.2f} each', f'各 {w_seq[0]:.2f}'), 'fill': YELLOW},
        'w-val2': {'text': bi(f'{w_seq[2]:.3f} each', f'各 {w_seq[2]:.3f}'), 'fill': PURPLE},
        'p-bar': {'fill': TEAL}, 'p-val': {'fill': TEAL},
    })
    sc.change(
        bi(f"Now give each answer the same total instead. The short answer's pieces grow to {w_seq[0]:.2f}; the long one's shrink to {w_seq[2]:.3f}.",
           f"改为让每条回答总分量相同：短回答的词元升到 {w_seq[0]:.2f}，长回答的降到 {w_seq[2]:.3f}。"),
        s3,
    )

    # Step 4: Learned P(EOS | Y) grows in place from 0.50 to 0.60!
    s4 = w_bars(w_seq, False, False)
    s4.update({
        'w-val1': {'fill': BLUE},
        'p-bar': {'width': BAR_W * p_seq, 'fill': YELLOW},
        'p-val': {'text': f'{p_seq:.2f}', 'fill': YELLOW},
    })
    sc.change(
        bi(f"The short answer ends right after one Y and now counts more, so the chance of END after Y rises from {p_tok:.2f} to {p_seq:.2f}.",
           f"短回答在一个 Y 后就结束，如今分量更大，Y 后结束的概率从 {p_tok:.2f} 升到 {p_seq:.2f}。"),
        s4,
    )

    # Step 5: Takeaway
    sc.change(
        bi(f"In this two-answer example, the same answers teach {p_tok:.2f} or {p_seq:.2f}, depending on how they are counted.",
           f"在这个两条回答的例子里，同样的回答学出 {p_tok:.2f} 还是 {p_seq:.2f}，取决于怎么分配分量。"),
        {
            'p-bar': {'fill': TEAL}, 'p-val': {'fill': TEAL},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'token-vs-example-weighting': scene_token_vs_example_weighting().write(OUT, 'token-vs-example-weighting')}
print(json.dumps(dims))
