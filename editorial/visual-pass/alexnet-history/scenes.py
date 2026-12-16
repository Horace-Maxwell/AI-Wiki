import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

n_imgs = 10
n_ranks = 5
# True-label rank on 10 made-up images: 5 at rank 1, 3 in ranks 2..5, 2 outside top 5
true_ranks = [1, 1, 1, 1, 1, 3, 2, 5, 0, 0]
hits_top1 = sum(1 for r in true_ranks if r == 1)             # 5
hits_top5 = sum(1 for r in true_ranks if 1 <= r <= n_ranks)  # 8
rescued = hits_top5 - hits_top1                              # 3
miss_top1 = n_imgs - hits_top1                               # 5
miss_top5 = n_imgs - hits_top5                               # 2
err_top1 = int(round(miss_top1 / n_imgs * 100))              # 50
err_top5 = int(round(miss_top5 / n_imgs * 100))              # 20

yr_2012 = 2012
err_1cnn_val = 18.2
err_7cnn_test = 15.3
err_runner_test = 26.2

assert (err_top1, err_top5, rescued) == (50, 20, 3)

OUT = R / 'public' / 'anim' / 'alexnet-history'
dims = {}


def scene_top5_and_2012_protocol():
    sc = Scene(bi('What a top-five error score actually counts',
                  '前五错误率到底在数什么'), h=292)

    gx0, gy0 = 116.0, 22.0
    cw, ch, gapx, gapy = 18.0, 18.0, 6.0, 4.0

    # Row labels on left
    sc.text('rl-1', 104, gy0 + 13, bi('Rank 1', '第 1 猜'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.text('rl-5', 104, gy0 + 3 * (ch + gapy) + 6, bi('Ranks 2-5', '第 2-5 猜'),
            size=13, color=GREY, anchor='end', weight=700, o=0)

    # 10 columns x 5 ranked guess slots
    for c in range(n_imgs):
        cx = gx0 + c * (cw + gapx)
        tr = true_ranks[c]
        for r in range(1, n_ranks + 1):
            ry = gy0 + (r - 1) * (ch + gapy)
            is_true = (tr == r)
            sc.rect(f'g-{c}-{r}', cx, ry, cw, ch,
                    fill=TEAL if is_true else '#172136',
                    stroke=TEAL if is_true else DIM, sw=1.2, rx=3, o=0)
        # Bottom status symbol under each image column (✓ or ✗)
        sc.text(f'st-{c}', cx + cw / 2, gy0 + 5 * (ch + gapy) + 14,
                '✓' if tr == 1 else '✗',
                size=13, color=TEAL if tr == 1 else RED, weight=700, o=0)

    # Expanding scoring window around row 1 -> rows 1..5
    win_w = n_imgs * cw + (n_imgs - 1) * gapx + 8
    sc.rect('win', gx0 - 4, gy0 - 3, win_w, ch + 6,
            fill='none', stroke=YELLOW, sw=2.0, rx=5, o=0)

    # Live error meter bar below the 10-image grid
    sc.text('em-lbl', 22, 168,
            bi(f'Error: {err_top1}% ({miss_top1}/{n_imgs})',
               f'错误率：{err_top1}%（{miss_top1}/{n_imgs}）'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.rect('em-bg', 176, 155, 196, 16, fill='#172136', rx=4, o=0)
    sc.rect('em-bar', 176, 155, 196 * (err_top1 / 100.0), 16, fill=RED, rx=4, o=0)

    # 2012 reported benchmark context strip (Table 2: 1-CNN val 18.2%, 7-CNN test 15.3%, runner-up 26.2%)
    sc.rect('b2012', 12, 186, 376, 36, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)
    sc.text('t2012', 200, 209,
            bi(f'{yr_2012}: 1-CNN {err_1cnn_val}% val | 7-CNN {err_7cnn_test}% vs {err_runner_test}%',
               f'{yr_2012}：单模型验证 {err_1cnn_val}%｜七网络 {err_7cnn_test}% 对 {err_runner_test}%'),
            size=13, color=BLUE, weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 236, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 259,
            bi('Keep list length, split and ensemble with the score',
               '读懂分数必须保留候选长度、数据划分与模型集成'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First-guess (top-1) window on 10 made-up predictions -> 5 hits, 5 misses = 50% error
    s1 = {'rl-1': {'o': 1, 'fill': YELLOW}, 'rl-5': {'o': 1},
          'win': {'o': 1, 'stroke': YELLOW},
          'em-lbl': {'o': 1, 'fill': YELLOW}, 'em-bg': {'o': 1}, 'em-bar': {'o': 1, 'fill': YELLOW}}
    for c in range(n_imgs):
        s1[f'st-{c}'] = {'o': 1}
        for r in range(1, n_ranks + 1):
            s1[f'g-{c}-{r}'] = {'o': 1 if r == 1 else 0.45}
    sc.change(bi(f'Made-up test: a model makes five guesses for each of ten pictures. Counting only the first guess, half are wrong: {err_top1}% error.',
                 f'虚构测试：模型给十张图各猜五个标签。只算第一个猜测，有一半猜错，错误率 {err_top1}%。'), s1)

    # Step 2: Expand window from 1 guess to 5 guesses -> 3 lower-ranked hits rescued!
    full_h = n_ranks * ch + (n_ranks - 1) * gapy + 6
    s2 = {'rl-1': {'fill': GREY}, 'rl-5': {'fill': YELLOW},
          'em-lbl': {'fill': RED}, 'em-bar': {'fill': RED},
          'win': {'height': full_h, 'stroke': YELLOW}}
    for c in range(n_imgs):
        tr = true_ranks[c]
        for r in range(2, n_ranks + 1):
            if tr == r:
                s2[f'g-{c}-{r}'] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
            else:
                s2[f'g-{c}-{r}'] = {'o': 1}
        if 2 <= tr <= n_ranks:
            s2[f'st-{c}'] = {'text': '✓', 'fill': YELLOW}
    sc.change(bi(f'Now a picture counts as right if its true label is anywhere in the {n_ranks} guesses. {rescued} more pictures now count.',
                 f'现在只要正确标签出现在 {n_ranks} 个猜测中的任何位置，就算对。于是又有 {rescued} 张图算对。'), s2)

    # Step 3: Error bar shrinks from 50% to 20% on the exact same rankings
    s3 = {'rl-5': {'fill': GREY}, 'win': {'stroke': TEAL},
          'em-lbl': {'text': bi(f'Error: {err_top5}% ({miss_top5}/{n_imgs})',
                                f'错误率：{err_top5}%（{miss_top5}/{n_imgs}）'),
                     'fill': YELLOW},
          'em-bar': {'width': 196 * (err_top5 / 100.0), 'fill': YELLOW}}
    for c in range(n_imgs):
        tr = true_ranks[c]
        if 2 <= tr <= n_ranks:
            s3[f'g-{c}-{tr}'] = {'fill': TEAL, 'stroke': TEAL}
            s3[f'st-{c}'] = {'fill': TEAL}
    sc.change(bi(f'Only {miss_top5} of {n_imgs} pictures miss in all five guesses, so error falls from {err_top1}% to {err_top5}%. The guesses did not change.',
                 f'{n_imgs} 张图里只有 {miss_top5} 张五个猜测都没猜中，错误率从 {err_top1}% 降到 {err_top5}%。模型的猜测并没有变。'), s3)

    # Step 4: Reveal real 2012 Table 2 context (7-CNN test 15.3% vs 26.2%, 1-CNN val 18.2%)
    sc.change(bi(f'In {yr_2012}, the winning {err_7cnn_test}% test score counted five guesses and averaged seven networks. The runner-up scored {err_runner_test}%.',
                 f'{yr_2012} 年获胜的 {err_7cnn_test}% 测试成绩，按五个猜测计分，并把七个网络的结果取了平均。第二名是 {err_runner_test}%。'), {
        'em-lbl': {'fill': TEAL}, 'em-bar': {'fill': TEAL},
        'b2012': {'o': 1, 'stroke': YELLOW},
        't2012': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'In this small test and in {yr_2012}, an error rate means something only with how many guesses count, which data, and how many networks.',
                 f'无论在这个小例子还是 {yr_2012} 年，错误率只有连同“算几个猜测”“用哪部分数据”“用几个网络”一起说，才有意义。'), {
        'b2012': {'stroke': DIM}, 't2012': {'fill': BLUE},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['top5-and-2012-protocol'] = scene_top5_and_2012_protocol().write(OUT, 'top5-and-2012-protocol')
print(json.dumps(dims))
