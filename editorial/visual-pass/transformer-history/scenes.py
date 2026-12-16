import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Worked attention-score accounting from the article: lengths 4 and 8
n1, n2 = 4, 8
dense1, dense2 = n1 * n1, n2 * n2                    # 16, 64
causal1 = n1 * (n1 + 1) // 2                         # 10
causal2 = n2 * (n2 + 1) // 2                         # 36
assert (dense1, causal1, dense2, causal2) == (16, 10, 64, 36)

OUT = R / 'public' / 'anim' / 'transformer-history'
dims = {}


def scene_attention_grid_scaling():
    sc = Scene(bi('Doubling length quadruples the score grid',
                  '序列长度翻倍，注意力方阵变四倍'), h=256)

    cs, gap = 17, 3
    step_px = cs + gap   # 20 px per cell -> 4x4 is 77 px, 8x8 is 157 px

    # Left 4x4 grid (centred vertically with right 8x8 grid)
    x4, y4 = 48, 86
    w4 = n1 * cs + (n1 - 1) * gap
    sc.text('h4', x4 + w4 / 2, y4 - 12,
            bi(f'{n1} tokens', f'{n1} 个词元'), size=14, color=WHITE, weight=700, o=0)
    for r in range(n1):
        for c in range(n1):
            sc.rect(f'g4-{r}-{c}', x4 + c * step_px, y4 + r * step_px, cs, cs,
                    fill=BLUE, stroke=DIM, sw=1.0, rx=3, o=0)
    sc.text('f4', x4 + w4 / 2, y4 + w4 + 22,
            bi(f'{dense1} cells', f'共 {dense1} 格'), size=13, color=BLUE, weight=700, o=0)

    # Right 8x8 grid at exact same cell scale
    x8, y8 = 198, 46
    w8 = n2 * cs + (n2 - 1) * gap
    sc.text('h8', x8 + w8 / 2, y8 - 12,
            bi(f'{n2} tokens', f'{n2} 个词元'), size=14, color=WHITE, weight=700, o=0)
    for r in range(n2):
        for c in range(n2):
            sc.rect(f'g8-{r}-{c}', x8 + c * step_px, y8 + r * step_px, cs, cs,
                    fill=BLUE, stroke=DIM, sw=1.0, rx=3, o=0)
    sc.text('f8', x8 + w8 / 2, y8 + w8 + 22,
            bi(f'{dense2} cells', f'共 {dense2} 格'), size=13, color=BLUE, weight=700, o=0)

    # Step 1: 4 tokens -> 4x4 = 16 dense attention-score entries
    s1 = {'h4': {'o': 1, 'fill': YELLOW}, 'f4': {'o': 1, 'fill': YELLOW}}
    for r in range(n1):
        for c in range(n1):
            s1[f'g4-{r}-{c}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this counting exercise, {n1} tokens (small pieces of text) each get a score with every token, filling a {n1}-by-{n1} grid of {dense1} scores.',
                 f'在这个计数练习里，{n1} 个词元（文本的小块）各自与每个词元配一个分数，填满 {n1} 乘 {n1} 的方格，共 {dense1} 个分数。'), s1)

    # Step 2: Causal mask on 4x4 keeps lower triangle of 10 allowed positions
    s2 = {'h4': {'fill': WHITE},
          'f4': {'text': bi(f'{causal1} / {dense1} allowed', f'允许 {causal1} / {dense1} 格'), 'fill': YELLOW}}
    for r in range(n1):
        for c in range(n1):
            s2[f'g4-{r}-{c}'] = {'fill': YELLOW} if c <= r else {'fill': '#172136'}
    sc.change(bi(f'When writing text, a token may only look at itself and earlier tokens. A mask hides the future, leaving {causal1} of the {dense1} scores.',
                 f'写文本时，一个词元只能看自己和前面的词元。遮罩把后面的藏起来，{dense1} 个分数里只剩 {causal1} 个。'), s2)

    # Step 3: Double length to 8 tokens -> 8x8 = 64 dense entries (4x area!)
    s3 = {'f4': {'fill': TEAL}}
    for r in range(n1):
        for c in range(n1):
            if c <= r:
                s3[f'g4-{r}-{c}'] = {'fill': TEAL}
    s3.update({'h8': {'o': 1, 'fill': YELLOW}, 'f8': {'o': 1, 'fill': YELLOW}})
    for r in range(n2):
        for c in range(n2):
            s3[f'g8-{r}-{c}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Double the length to {n2} tokens and the grid becomes {n2} by {n2}: {dense2} scores, four times as many.',
                 f'把长度翻倍到 {n2} 个词元，方格变成 {n2} 乘 {n2}：{dense2} 个分数，是原来的四倍。'), s3)

    # Step 4: Causal mask on 8x8 keeps 36 allowed entries out of 64
    s4 = {'h8': {'fill': WHITE},
          'f8': {'text': bi(f'{causal2} / {dense2} allowed', f'允许 {causal2} / {dense2} 格'), 'fill': YELLOW}}
    for r in range(n2):
        for c in range(n2):
            s4[f'g8-{r}-{c}'] = {'fill': YELLOW} if c <= r else {'fill': '#172136'}
    sc.change(bi(f'With the mask, {causal2} of the {dense2} scores are allowed. A simple program may still set aside room for all {dense2}.',
                 f'加上遮罩后，{dense2} 个分数里允许 {causal2} 个。但简单的实现仍可能给全部 {dense2} 个留好空间。'), s4)

    # Step 5: Final takeaway frame
    s5 = {'f8': {'fill': TEAL}}
    for r in range(n2):
        for c in range(n2):
            if c <= r:
                s5[f'g8-{r}-{c}'] = {'fill': TEAL}
    sc.change(bi('In this counting exercise, every token can link directly to every other, but doubling the length makes four times as many pairs.',
                 '在这个计数练习里，每个词元都能直接连到其他词元，但长度翻倍，配对数会变成四倍。'), s5)

    return sc


dims['attention-grid-scaling'] = scene_attention_grid_scaling().write(OUT, 'attention-grid-scaling')
print(json.dumps(dims))
