import json, sys

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

# Front-to-back alpha compositing: two Gaussians with alpha = 0.50 each
alpha = 0.50
w_front = alpha                  # 0.50
w_back = (1.0 - alpha) * alpha   # 0.25
w_bg = (1.0 - alpha) ** 2        # 0.25

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'gaussian-splatting'
dims = {}


def scene_depth_order_swap():
    sc = Scene(bi('Swap which blob is in front: color jumps',
                  '两个色团前后一换，颜色为何突变'), h=290)

    # Top banner
    sc.rect('hdr', 18, 10, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 29, bi('red in front, blue behind (opacity 0.50 each)',
                                '红在前、蓝在后（不透明度都是 0.50）'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Left: two depth slots (Front y=60, Back y=132)
    y_f, y_b = 60, 132
    sc.text('sf-lbl', 24, y_f - 6, bi('front: gets all light', '前方：光线全到'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('sb-lbl', 24, y_b - 6, bi('back: gets half the light', '后方：只剩一半光'), size=13, fill=GREY, anchor='start', o=0)

    # Red Gaussian box (starts in front)
    sc.rect('box-r', 24, y_f, 186, 44, fill='#3b1622', stroke=RED, sw=2.0, rx=7, o=0)
    sc.text('txt-r', 117, y_f + 27, bi(f'Red share {w_front:.2f}', f'红色占 {w_front:.2f}'),
            size=13, fill=WHITE, weight=700, o=0)

    # Blue Gaussian box (starts in back)
    sc.rect('box-b', 24, y_b, 186, 44, fill='#152442', stroke=BLUE, sw=2.0, rx=7, o=0)
    sc.text('txt-b', 117, y_b + 27, bi(f'Blue share {w_back:.2f}', f'蓝色占 {w_back:.2f}'),
            size=13, fill=WHITE, weight=700, o=0)

    # Background residual note below back box
    sc.text('bg-lbl', 117, 204, bi(f'left for background: {w_bg:.2f}', f'留给背景：{w_bg:.2f}'),
            size=13, fill=GREY, o=0)

    # Right: blended output pixel swatch + channel breakdown
    sc.rect('card', 232, 56, 150, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c-hdr', 307, 80, bi('blended pixel', '合成像素'), size=13, fill=WHITE, weight=700, o=0)
    sc.rect('swatch', 256, 92, 102, 54, fill='#b83268', stroke=WHITE, sw=1.4, rx=8, o=0)
    sc.text('c-r', 307, 170, bi(f'red  {w_front:.2f}', f'红通道 {w_front:.2f}'), size=13, fill=RED, weight=700, o=0)
    sc.text('c-b', 307, 194, bi(f'blue {w_back:.2f}', f'蓝通道 {w_back:.2f}'), size=13, fill=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 240, 364, 34, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 262, bi('Same opacity, swapped order → sudden jump',
                                 '不透明度没变，只换前后，颜色突变'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Red in front (w=0.50), Blue behind (attenuated by 1-0.5 -> w=0.25)
    s1 = {'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1},
          'sf-lbl': {'o': 1}, 'sb-lbl': {'o': 1},
          'box-r': {'o': 1, 'stroke': YELLOW}, 'txt-r': {'o': 1, 'fill': YELLOW},
          'box-b': {'o': 1}, 'txt-b': {'o': 1}, 'bg-lbl': {'o': 1},
          'card': {'o': 1, 'stroke': YELLOW}, 'c-hdr': {'o': 1},
          'swatch': {'o': 1}, 'c-r': {'o': 1, 'fill': YELLOW}, 'c-b': {'o': 1}}
    sc.change(bi(f'Two soft color blobs (Gaussians), each half see-through. Red is in front: it gives {w_front:.2f} of the pixel, blue behind only {w_back:.2f}.',
                 f'两个柔和色团（高斯），都是半透明。红色在前，占像素的 {w_front:.2f}；后面的蓝色只占 {w_back:.2f}。'), s1)

    # Step 2: Camera moves so Blue crosses in front of Red -> boxes swap depth slots!
    sc.change(bi('Suppose a small camera move now makes blue the nearer one, so they swap places. Their weights are not yet recalculated.',
                 '假设镜头稍微一动，蓝色变成更近的那个，两者交换位置。此刻权重还没有重算。'), {
        'htxt': {'text': bi('swap: blue moves in front of red', '交换：蓝色移到红色前面'), 'fill': YELLOW},
        'box-r': {'y': y_b, 'stroke': YELLOW},
        'txt-r': {'y': y_b + 27, 'fill': WHITE},
        'box-b': {'y': y_f, 'stroke': YELLOW},
        'txt-b': {'y': y_f + 27, 'fill': YELLOW},
    })

    # Step 3: Recompute front-to-back weights -> weights flip and blended pixel jumps to blue-violet!
    sc.change(bi(f'Recalculated front to back: blue now gets {w_front:.2f} and red {w_back:.2f}, so the pixel color jumps at once.',
                 f'从前往后重算：蓝色变为 {w_front:.2f}，红色变为 {w_back:.2f}，像素颜色一下子变了。'), {
        'htxt': {'text': bi('shares flip → pixel color jumps!', '占比互换 → 像素颜色跳变！'), 'fill': YELLOW},
        'box-r': {'stroke': RED},
        'txt-r': {'text': bi(f'Red share {w_back:.2f}', f'红色占 {w_back:.2f}'), 'fill': WHITE},
        'box-b': {'stroke': YELLOW},
        'txt-b': {'text': bi(f'Blue share {w_front:.2f}', f'蓝色占 {w_front:.2f}'), 'fill': YELLOW},
        'swatch': {'fill': '#4b42c8', 'stroke': YELLOW},
        'c-r': {'text': bi(f'red  {w_back:.2f}', f'红通道 {w_back:.2f}'), 'fill': RED},
        'c-b': {'text': bi(f'blue {w_front:.2f}', f'蓝通道 {w_front:.2f}'), 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Each blob only gets the light left by those in front. So when two swap order, the color jumps instead of changing gradually.',
                 '每个色团只能拿到前面挡剩下的光。所以两者一换前后，颜色是突然跳变，而不是慢慢过渡。'), {
        'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE},
        'box-b': {'stroke': BLUE}, 'txt-b': {'fill': WHITE},
        'card': {'stroke': TEAL}, 'swatch': {'stroke': WHITE}, 'c-b': {'fill': BLUE},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['depth-order-swap'] = scene_depth_order_swap().write(OUT, 'depth-order-swap')
print(json.dumps(dims))
