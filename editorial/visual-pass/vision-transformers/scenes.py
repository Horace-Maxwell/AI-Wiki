import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('vision-transformers')
patchify = ns['patchify']
make_model = ns['make_model']
encode_patches = ns['encode_patches']

x = np.arange(192.0, dtype=float).reshape(8, 8, 3) / 192.0
model = make_model()
patches = patchify(x, 2)
n_patches = len(patches)
n_tokens = n_patches + 1
assert n_patches == 16 and n_tokens == 17

rev_order = np.arange(n_patches)[::-1]
zero_pos = np.zeros_like(model['positions'])
out_orig_nopos = encode_patches(patches, model, zero_pos)
out_shuf_nopos = encode_patches(patches[rev_order], model, zero_pos)
gap_nopos = round(float(np.max(np.abs(out_orig_nopos['logits'] - out_shuf_nopos['logits']))), 12)
assert gap_nopos == 0.0

out_orig_pos = encode_patches(patches, model)
out_shuf_pos = encode_patches(patches[rev_order], model)
gap_pos = round(float(np.max(np.abs(out_orig_pos['logits'] - out_shuf_pos['logits']))), 4)
assert gap_pos > 0.0

OUT = R / 'public' / 'anim' / 'vision-transformers'
dims = {}


def scene_patches_and_position_tags():
    sc = Scene(bi('Why shuffled patches need position tags',
                  '打乱图像块时位置编码为何不可少'), h=246)

    # Left: 2x2 representative mini-grid of patch tiles (standing for the 16 patches of 8x8)
    # Initial positions: A(24,52), B(64,52), C(24,92), D(64,92)
    tile_xy = [(24, 52), (64, 52), (24, 92), (64, 92)]
    tile_cols = ['#1b365d', '#244b7a', '#2e6199', '#3b79bd']
    for i, ((tx, ty), fc) in enumerate(zip(tile_xy, tile_cols)):
        sc.rect(f'tile-{i}', tx, ty, 34, 34, fill=fc, stroke=BLUE, sw=1.5, rx=4, o=0)
    sc.text('grid-lbl', 61, 34, bi(f'{n_patches} patches', f'{n_patches} 个图像块'),
            size=13, color=WHITE, weight=700, o=0)

    # Arrow -> Token sequence row [CLS | p1 | p2 | ... | p16] (shown as CLS + 4 representative slots)
    sc.arrow('a-seq', 106, 88, 130, 88, stroke=GREY, width=1.8, o=0)

    sc.rect('cls-b', 134, 68, 44, 40, fill='#231b36', stroke=PURPLE, sw=1.6, rx=6, o=0)
    sc.text('cls-t', 156, 68 + 20 + 5, bi('CLS', '分类'), size=13, color=PURPLE, weight=700, o=0)

    slot_xs = [184, 210, 236, 262]
    for i, sx in enumerate(slot_xs):
        sc.rect(f'tok-{i}', sx, 68, 22, 40, fill=tile_cols[i], stroke=BLUE, sw=1.4, rx=4, o=0)
        # Position tag pill under each token slot
        sc.rect(f'pos-{i}', sx, 114, 22, 10, fill=TEAL, rx=3, o=0)
    sc.rect('pos-cls', 134, 114, 44, 10, fill=TEAL, rx=3, o=0)
    sc.text('seq-lbl', 210, 34, bi(f'{n_tokens} tokens', f'共 {n_tokens} 个序列项'),
            size=13, color=WHITE, weight=700, o=0)

    # Arrow -> Class token output card
    sc.arrow('a-out', 288, 88, 304, 88, stroke=GREY, width=1.8, o=0)
    sc.rect('out-b', 306, 52, 82, 72, fill='#172136', stroke=DIM, sw=1.5, rx=7, o=0)
    sc.text('out-t', 347, 52 + 36 + 5, bi('CLS out', '分类输出'),
            size=13, color=WHITE, weight=700, o=0)

    # Bottom observation banner
    sc.rect('ban', 18, 176, 368, 42, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.text('ban-t', 202, 176 + 21 + 5,
            bi('8×8 image → 16 patches + 1 CLS = 17 tokens',
               '8×8 图像切成 16 块，加 1 个 CLS 共 17 个序列项'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Cut image into 16 patches and prepend CLS -> 17 tokens
    s1 = {'grid-lbl': {'o': 1, 'fill': YELLOW},
          'a-seq': {'o': 1, 'stroke': YELLOW},
          'cls-b': {'o': 1, 'stroke': YELLOW}, 'cls-t': {'o': 1, 'fill': YELLOW},
          'seq-lbl': {'o': 1, 'fill': YELLOW},
          'ban': {'o': 1, 'stroke': YELLOW}, 'ban-t': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s1[f'tile-{i}'] = {'o': 1}
        s1[f'tok-{i}'] = {'o': 1}
    sc.change(bi(f'Slice the image into {n_patches} patches and prepend 1 class token for {n_tokens} tokens in total.',
                 f'把图像切成 {n_patches} 个小方块，在开头加上 1 个分类标记，组成 {n_tokens} 个序列项。'), s1)

    # Step 2: Remove position embeddings and shuffle patches -> tiles & tokens swap places, CLS gap = 0!
    shuf_xy = [(64, 92), (24, 92), (64, 52), (24, 52)]
    s2 = {'grid-lbl': {'fill': WHITE}, 'a-seq': {'stroke': GREY},
          'cls-b': {'stroke': PURPLE}, 'cls-t': {'fill': PURPLE}, 'seq-lbl': {'fill': WHITE},
          'a-out': {'o': 1, 'stroke': YELLOW},
          'out-b': {'o': 1, 'stroke': YELLOW},
          'out-t': {'o': 1, 'fill': YELLOW, 'text': bi('gap = 0', '差值 = 0')},
          'ban-t': {'fill': YELLOW,
                    'text': bi('no position tags: shuffling changes CLS by 0!',
                               '无位置编码时：打乱方块顺序，分类输出差值为 0！')}}
    for i, (nx, ny) in enumerate(shuf_xy):
        s2[f'tile-{i}'] = {'x': nx, 'y': ny, 'stroke': YELLOW}
        s2[f'tok-{i}'] = {'x': slot_xs[3 - i], 'stroke': YELLOW}
    sc.change(bi('Without position tags, shuffling all patches changes the class output by 0: layout is invisible!',
                 '去掉位置编码后，把所有图像块顺序打乱，分类输出的变化为 0：模型看不出全局排列！'), s2)

    # Step 3: Add fixed position embeddings to every slot -> now shuffling changes the output!
    s3 = {'pos-cls': {'o': 1, 'fill': YELLOW},
          'out-b': {'stroke': YELLOW, 'fill': '#2b2818'},
          'out-t': {'fill': YELLOW, 'text': f'Δ = {gap_pos}'},
          'ban-t': {'fill': YELLOW,
                    'text': bi('add position tags: slot order now changes output',
                               '加上固定位置标签：打乱方块就会改变分类输出')}}
    for i in range(4):
        s3[f'tile-{i}'] = {'stroke': BLUE}
        s3[f'tok-{i}'] = {'stroke': BLUE}
        s3[f'pos-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Adding a learned position vector to each slot breaks that symmetry so patch locations matter.',
                 '给每个槽位加上可学习的位置向量后，对称性被打破，方块处在哪个位置开始影响输出。'), s3)

    # Step 4: Restore true tile order with matching position tags -> takeaway
    s4 = {'pos-cls': {'fill': TEAL},
          'a-out': {'stroke': TEAL},
          'out-b': {'stroke': TEAL, 'fill': '#142c2e'},
          'out-t': {'fill': TEAL, 'text': bi('✓ layout', '✓ 感知位置')},
          'ban': {'stroke': TEAL, 'fill': '#142c2e'},
          'ban-t': {'fill': TEAL,
                    'text': bi('✓ attention mixes patches; position tags supply order',
                               '✓ 自注意力负责全局混合图像块，位置编码负责标记空间顺序')}}
    for i, (ox, oy) in enumerate(tile_xy):
        s4[f'tile-{i}'] = {'x': ox, 'y': oy, 'stroke': TEAL}
        s4[f'tok-{i}'] = {'x': slot_xs[i], 'stroke': TEAL}
        s4[f'pos-{i}'] = {'fill': TEAL}
    sc.change(bi('Attention mixes patches regardless of order; position embeddings are what tell ViT where each patch sat.',
                 '自注意力本身对图块顺序一视同仁；全靠位置编码告诉模型每个图块原本在画面何处。'), s4)

    return sc


dims['patches-and-position-tags'] = scene_patches_and_position_tags().write(OUT, 'patches-and-position-tags')
print(json.dumps(dims))
