import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]

# A made-up row of pixels: two cells (1) with a gap two pixels wide (0).
row = [1, 1, 1, 1, 1, 0, 0, 1, 1, 1, 1, 1]
small = [max(row[i:i + 2]) for i in range(0, len(row), 2)]      # max pooling, as U-Net uses
big = [v for v in small for _ in range(2)]                        # stretched back to full width
assert all(v == 1 for v in small) and 0 in row

OUT = R / 'public' / 'anim' / 'unet'
X0, CW = 44, 26


def scene():
    sc = Scene(bi('Why U-Net keeps a shortcut', 'U-Net 为什么要留一条近路'), h=318)
    col = lambda v: TEAL if v else BG
    sc.text('l-in', X0, 24, bi('picture: two cells and a thin gap', '图像：两个细胞和一条窄缝'), size=13, anchor='start', weight=700, o=0)
    for i, v in enumerate(row):
        sc.rect(f'a-{i}', X0 + i * CW, 34, CW - 3, 32, fill=col(v), stroke=DIM, sw=1, rx=3, o=0)
    sc.text('l-sm', X0, 108, bi('shrunk to half', '缩小一半'), size=13, anchor='start', weight=700, o=0)
    for i, v in enumerate(small):
        sc.rect(f's-{i}', X0 + i * CW * 2, 118, CW * 2 - 3, 32, fill=col(v), stroke=DIM, sw=1, rx=3, o=0)
    sc.text('l-up', X0, 192, bi('stretched back to full size', '再放大回原尺寸'), size=13, anchor='start', weight=700, o=0)
    for i, v in enumerate(big):
        sc.rect(f'u-{i}', X0 + i * CW, 202, CW - 3, 32, fill=col(v), stroke=DIM, sw=1, rx=3, o=0)
    sc.arrow('skip', 28, 50, 28, 270, color=YELLOW, o=0)
    sc.text('l-sk', X0, 262, bi('shortcut: the sharp copy, carried over', '近路：把清晰的原样带过来'), size=13, anchor='start', weight=700, o=0)
    for i, v in enumerate(row):
        sc.rect(f'k-{i}', X0 + i * CW, 272, CW - 3, 32, fill=col(v), stroke=DIM, sw=1, rx=3, o=0)

    def show(p, n, label, hot=()):
        u = {label: {'o': 1, 'fill': YELLOW}}
        u.update({f'{p}-{i}': {'o': 1, 'stroke': YELLOW if i in hot else DIM} for i in range(n)})
        return u

    def dim(p, n, label):
        return {label: {'fill': WHITE}, **{f'{p}-{i}': {'stroke': DIM} for i in range(n)}}

    sc.change(bi('A made-up row of dots from a microscope picture. Two cells, with a thin dark gap between them.',
                 '虚构例子：显微图像里的一行点。两个细胞，中间一条很窄的暗缝。'), show('a', 12, 'l-in', (5, 6)))
    sc.change(bi('A network shrinks the picture to take in a wider view. Each pair keeps its brighter dot.',
                 '网络把图缩小，好看到更大的范围。每两个点只留较亮的那个。'),
              {**dim('a', 12, 'l-in'), **show('s', 6, 'l-sm', (2, 3))})
    sc.change(bi('Stretching it back cannot bring the gap back: the two cells now look like one.',
                 '再放大回来，窄缝也回不来了：两个细胞看着像一个。'),
              {**dim('s', 6, 'l-sm'), **show('u', 12, 'l-up', (5, 6))})
    sc.change(bi('So U-Net adds a shortcut: the sharp version from before shrinking is handed straight across.',
                 '所以 U-Net 加了一条近路：缩小之前的清晰版本直接递过去。'),
              {**dim('u', 12, 'l-up'), 'skip': {'o': 1}, **show('k', 12, 'l-sk', (5, 6))})
    sc.change(bi('Now the network has both: the wide view and the fine detail. It can learn to keep the cells apart.',
                 '现在两样都有：大范围的视野和细节。网络就能学会把两个细胞分开。'),
              {**dim('k', 12, 'l-sk'), **{f'u-{i}': {'stroke': YELLOW} for i in (5, 6)}, **{f'k-{i}': {'stroke': YELLOW} for i in (5, 6)}})
    return sc


name = json.loads((Path(__file__).parent / 'placement.json').read_text())[0]['name']
print(json.dumps({name: scene().write(OUT, name)}))
