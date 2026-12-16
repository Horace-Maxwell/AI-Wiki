import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('alexnet')
plan = ns['plan']

full = plan()
conv_layers = [l for l in full if l['kind'] == 'conv']
fc_layers = [l for l in full if l['kind'] == 'fc']
total_params = sum(l['parameters'] for l in full)
weight_layers = len(conv_layers) + len(fc_layers)

assert weight_layers == 8 and total_params == 60965224
assert [l['groups'] for l in conv_layers] == [1, 2, 1, 2, 2]
c1_side = conv_layers[0]['shape'][0]
c2_half = conv_layers[1]['cout'] // 2
c3_all = conv_layers[2]['cout']
c5_half = conv_layers[4]['cout'] // 2
fc_hid = fc_layers[0]['cout']
assert c1_side == 55 and c2_half == 128 and c3_all == 384 and c5_half == 128 and fc_hid == 4096

OUT = R / 'public' / 'anim' / 'alexnet'
dims = {}


def scene_two_stream_grouped_graph():
    sc = Scene(bi('How two-GPU grouping shapes AlexNet',
                  '双流分组连接如何塑造 AlexNet'), h=246)

    # Input box on left
    sc.rect('in-b', 12, 82, 52, 54, fill='#182b49', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('in-t', 38, 82 + 27 + 5, '224²', size=13, color=BLUE, weight=700, o=0)

    # Two horizontal GPU streams across conv1, conv2, conv3, conv4-5, then merged FC
    # Stream A (top, y=34) and Stream B (bottom, y=134)
    cols = [
        ('c1', 82, 48, f'{c1_side}²'),
        ('c2', 148, 52, f'{c2_half}ch'),
        ('c3', 218, 52, f'{c3_all // 2}ch'),
        ('c5', 288, 50, f'{c5_half}ch'),
    ]
    for cid, x, w, txt in cols:
        sc.rect(f'{cid}-top', x, 36, w, 40, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        sc.text(f'{cid}-tt', x + w / 2, 36 + 20 + 5, txt, size=13, color=WHITE, weight=600, o=0)
        sc.rect(f'{cid}-bot', x, 142, w, 40, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        sc.text(f'{cid}-tb', x + w / 2, 142 + 20 + 5, txt, size=13, color=WHITE, weight=600, o=0)

    # Final merged FC stack on right
    sc.rect('fc-b', 352, 62, 38, 94, fill='#231b36', stroke=PURPLE, sw=1.5, rx=6, o=0)
    sc.text('fc-t', 371, 62 + 47 + 5, 'FC', size=13, color=PURPLE, weight=700, o=0)

    # Arrows: input -> conv1 split
    sc.arrow('a-in1', 65, 98, 80, 62, stroke=GREY, width=1.7, o=0)
    sc.arrow('a-in2', 65, 120, 80, 156, stroke=GREY, width=1.7, o=0)

    # conv1 -> conv2: ISOLATED parallel lanes (groups = 2)
    sc.arrow('a-12t', 131, 56, 146, 56, stroke=GREY, width=1.9, o=0)
    sc.arrow('a-12b', 131, 162, 146, 162, stroke=GREY, width=1.9, o=0)

    # conv2 -> conv3: FULL CROSSING mix (groups = 1)!
    sc.arrow('a-23t', 201, 56, 216, 56, stroke=GREY, width=1.7, o=0)
    sc.arrow('a-23b', 201, 162, 216, 162, stroke=GREY, width=1.7, o=0)
    sc.arrow('a-23x1', 201, 66, 216, 150, stroke=GREY, width=1.7, o=0)
    sc.arrow('a-23x2', 201, 152, 216, 68, stroke=GREY, width=1.7, o=0)

    # conv3 -> conv4/5: ISOLATED parallel lanes again (groups = 2)
    sc.arrow('a-35t', 271, 56, 286, 56, stroke=GREY, width=1.9, o=0)
    sc.arrow('a-35b', 271, 162, 286, 162, stroke=GREY, width=1.9, o=0)

    # conv5 -> FC: merge both halves
    sc.arrow('a-5ft', 339, 64, 350, 96, stroke=GREY, width=1.7, o=0)
    sc.arrow('a-5fb', 339, 154, 350, 122, stroke=GREY, width=1.7, o=0)

    # Bottom status banner
    sc.rect('ban', 14, 198, 376, 34, fill='#172136', stroke=DIM, sw=1.4, rx=6, o=0)
    sc.text('ban-t', 202, 198 + 17 + 5,
            bi('padding 2 turns 224 into 55×55 across 2 streams',
               '对称填充 2 将 224 输入变为 55×55，分入两条并行通道流'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 224 input -> conv1 (55x55x96 with padding 2) split into 2 streams
    sc.change(bi(f'A 224-pixel image is scanned with stride-4 filters; with padding 2 (our choice here) the side becomes {c1_side}, in two streams.',
                 f'边长 224 的图像经步幅 4 卷积；取填充 2（本文的选择）得到边长 {c1_side} 的特征图并分入两条并行流。'), {
        'in-b': {'o': 1}, 'in-t': {'o': 1},
        'a-in1': {'o': 1, 'stroke': YELLOW}, 'a-in2': {'o': 1, 'stroke': YELLOW},
        'c1-top': {'o': 1, 'stroke': YELLOW}, 'c1-tt': {'o': 1, 'fill': YELLOW},
        'c1-bot': {'o': 1, 'stroke': YELLOW}, 'c1-tb': {'o': 1, 'fill': YELLOW},
        'ban': {'o': 1, 'stroke': YELLOW}, 'ban-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: conv2 uses 2 isolated groups (128 + 128) -> no cross-stream arrows, halves weights!
    sc.change(bi(f'Layer 2 keeps the 2 streams separate ({c2_half} channels each), cutting filter weights in half.',
                 f'第 2 层保持两条流各自独立（每侧 {c2_half} 通道），不跨流通信，卷积核权重减半。'), {
        'a-in1': {'stroke': GREY}, 'a-in2': {'stroke': GREY},
        'c1-top': {'stroke': BLUE}, 'c1-tt': {'fill': WHITE},
        'c1-bot': {'stroke': BLUE}, 'c1-tb': {'fill': WHITE},
        'a-12t': {'o': 1, 'stroke': YELLOW}, 'a-12b': {'o': 1, 'stroke': YELLOW},
        'c2-top': {'o': 1, 'stroke': YELLOW}, 'c2-tt': {'o': 1, 'fill': YELLOW},
        'c2-bot': {'o': 1, 'stroke': YELLOW}, 'c2-tb': {'o': 1, 'fill': YELLOW},
        'ban-t': {'fill': YELLOW,
                  'text': bi('layer 2: 2 isolated groups (no cross-talk)',
                             '第 2 层：2 组各自运算，互不跨流混合')},
    })

    # Step 3: conv3 crosses streams (groups = 1, 384 maps see all 256 inputs)
    sc.change(bi(f'Layer 3 reconnects both halves so all {c3_all} filters mix features across the 2 streams.',
                 f'第 3 层取消分组、交叉相连，让全部 {c3_all} 个滤波器同时混合两条流的信息。'), {
        'a-12t': {'stroke': TEAL}, 'a-12b': {'stroke': TEAL},
        'c2-top': {'stroke': TEAL}, 'c2-tt': {'fill': WHITE},
        'c2-bot': {'stroke': TEAL}, 'c2-tb': {'fill': WHITE},
        'a-23t': {'o': 1, 'stroke': YELLOW}, 'a-23b': {'o': 1, 'stroke': YELLOW},
        'a-23x1': {'o': 1, 'stroke': YELLOW}, 'a-23x2': {'o': 1, 'stroke': YELLOW},
        'c3-top': {'o': 1, 'stroke': YELLOW}, 'c3-tt': {'o': 1, 'fill': YELLOW},
        'c3-bot': {'o': 1, 'stroke': YELLOW}, 'c3-tb': {'o': 1, 'fill': YELLOW},
        'ban-t': {'fill': YELLOW,
                  'text': bi(f'layer 3: full cross-stream mixing ({c3_all} maps)',
                             f'第 3 层：跨流全连接混合（共 {c3_all} 通道）')},
    })

    # Step 4: conv4 & conv5 split back into 2 groups, then merge into dense 4096 FC layers
    sc.change(bi(f'Layers 4 and 5 split into 2 streams again before merging into {fc_hid}-unit dense layers.',
                 f'第 4、5 层再次分回两条独立流，池化后再汇入 {fc_hid} 单元的全连接层。'), {
        'a-23t': {'stroke': PURPLE}, 'a-23b': {'stroke': PURPLE},
        'a-23x1': {'stroke': PURPLE}, 'a-23x2': {'stroke': PURPLE},
        'c3-top': {'stroke': PURPLE}, 'c3-tt': {'fill': WHITE},
        'c3-bot': {'stroke': PURPLE}, 'c3-tb': {'fill': WHITE},
        'a-35t': {'o': 1, 'stroke': YELLOW}, 'a-35b': {'o': 1, 'stroke': YELLOW},
        'c5-top': {'o': 1, 'stroke': YELLOW}, 'c5-tt': {'o': 1, 'fill': YELLOW},
        'c5-bot': {'o': 1, 'stroke': YELLOW}, 'c5-tb': {'o': 1, 'fill': YELLOW},
        'a-5ft': {'o': 1, 'stroke': YELLOW}, 'a-5fb': {'o': 1, 'stroke': YELLOW},
        'fc-b': {'o': 1, 'stroke': YELLOW}, 'fc-t': {'o': 1, 'fill': YELLOW},
        'ban-t': {'fill': YELLOW,
                  'text': bi(f'{weight_layers} weighted layers: isolated vs mixed stages',
                             f'共 {weight_layers} 个带权层：独立分组与跨流混合交替')},
    })

    # Step 5: Takeaway
    sc.change(bi('Splitting across two GPUs shows up in the wiring: grouping changes which inputs a filter sees and how many weights it has.',
                 '分在两块 GPU 上体现在连接方式里：分组会改变滤波器能看到的输入通道和权重数量。'), {
        'a-35t': {'stroke': TEAL}, 'a-35b': {'stroke': TEAL},
        'c5-top': {'stroke': TEAL}, 'c5-tt': {'fill': WHITE},
        'c5-bot': {'stroke': TEAL}, 'c5-tb': {'fill': WHITE},
        'a-5ft': {'stroke': PURPLE}, 'a-5fb': {'stroke': PURPLE},
        'fc-b': {'stroke': PURPLE}, 'fc-t': {'fill': PURPLE},
        'ban': {'stroke': TEAL, 'fill': '#142c2e'},
        'ban-t': {'fill': TEAL,
                  'text': bi(f'✓ {total_params} weights under stated padding & groups',
                             f'✓ 在本例填充与分组约定下共 {total_params} 个参数')},
    })

    return sc


dims['two-stream-grouped-graph'] = scene_two_stream_grouped_graph().write(OUT, 'two-stream-grouped-graph')
print(json.dumps(dims))
