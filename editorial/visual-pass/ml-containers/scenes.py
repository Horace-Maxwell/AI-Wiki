import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ml-containers')
MB = float(ns['MB'])
build = ns['build']
good = ns['good']
bad = ns['bad']
files = ns['files']
f2 = dict(files, src='v2')

c_bad = {}
b1 = build(bad, files, 0, c_bad)
have_bad = {l[2] for l in b1}
b2 = build(bad, f2, 0, c_bad)
rebuilt_bad = sum(not l[3] for l in b2)                                  # 4
pull_bad_mb = int(round(sum(l[1] for l in b2 if l[2] not in have_bad) / MB))  # 2202

c_good = {}
g1 = build(good, files, 0, c_good)
have_good = {l[2] for l in g1}
g2 = build(good, f2, 0, c_good)
cached_good = sum(l[3] for l in g2)                                     # 5
pull_good_mb = int(round(sum(l[1] for l in g2 if l[2] not in have_good) / MB))  # 2

n_layers = len(good)                                                    # 6
tot_mb = int(round(sum(l[1] for l in g1) / MB))                         # 3772
pkg_mb = int(round(good[3][1] / MB))                                    # 2200
wt_mb = int(round(good[4][1] / MB))                                     # 1400

OUT = R / 'public' / 'anim' / 'ml-containers'
dims = {}


def scene_layer_order_cache():
    sc = Scene(bi('Layer order decides what a code edit rebuilds',
                  '层顺序决定改代码要重建多少内容'), h=236)

    # Layer specs: (key, height, optional label)
    spec_map = {
        'FROM python:3.12-slim': (16, None),
        'RUN apt-get install libgomp1': (12, None),
        'COPY requirements.txt /app/': (9, None),
        'RUN pip install -r requirements.txt': (44, bi(f'packages {pkg_mb} MB', f'安装包 {pkg_mb} MB')),
        'COPY weights.bin /app/': (34, bi(f'weights {wt_mb} MB', f'权重 {wt_mb} MB')),
        'COPY src /app/src': (22, bi(f'code {pull_good_mb} MB', f'代码 {pull_good_mb} MB')),
    }

    sw = 156.0
    gap = 3.5
    y_bot = 198.0

    stacks = [
        ('bad', 28.0, bad, b2, bi('Code copied early', '代码放前面')),
        ('good', 216.0, good, g2, bi('Code copied last', '代码放最后')),
    ]

    code_idx = {}
    for tag, x0, order, _, hdr in stacks:
        cx = x0 + sw / 2
        sc.text(f'hdr-{tag}', cx, 24, hdr, size=13, color=WHITE, weight=600, o=0)
        cur_bottom = y_bot
        for i, (instr, _) in enumerate(order):
            h, lbl = spec_map[instr]
            yi = cur_bottom - h
            sc.rect(f'{tag}-r-{i}', x0, yi, sw, h, fill='#22314f', stroke=BLUE, sw=1.4, rx=3, o=0)
            if lbl is not None:
                sc.text(f'{tag}-t-{i}', cx, yi + h / 2 + 5, lbl,
                        size=13, color=WHITE, weight=600, o=0)
            if 'COPY src' in instr:
                code_idx[tag] = i
            cur_bottom = yi - gap

    sc.text('res-bad', 28.0 + sw / 2, 222,
            bi(f'✗ pull {pull_bad_mb} MB', f'✗ 需拉取 {pull_bad_mb} MB'),
            size=13, color=RED, weight=700, o=0)
    sc.text('res-good', 216.0 + sw / 2, 222,
            bi(f'✓ pull {pull_good_mb} MB', f'✓ 仅拉取 {pull_good_mb} MB'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Both stacks hold the same 6 layers (3,772 MB); code sits early on left, last on right
    s1 = {'hdr-bad': {'o': 1}, 'hdr-good': {'o': 1}}
    for tag, _, order, _, _ in stacks:
        for i, (instr, _) in enumerate(order):
            is_code = (i == code_idx[tag])
            s1[f'{tag}-r-{i}'] = {'o': 1, 'stroke': YELLOW if is_code else BLUE,
                                  'fill': '#3b3520' if is_code else '#1c2942'}
            if spec_map[instr][1] is not None:
                s1[f'{tag}-t-{i}'] = {'o': 1, 'fill': YELLOW if is_code else WHITE}
    sc.change(bi(f'In this toy build, both images pack the same {n_layers} layers ({tot_mb} MB total), but the left puts {pull_good_mb} MB of code below the heavy packages.',
                 f'在这个玩具构建里，两份镜像打包同样的 {n_layers} 层（共 {tot_mb} MB），但左边把 {pull_good_mb} MB 代码放在庞大的安装包下面。'), s1)

    # Step 2: Code change on left invalidates layer 2..5 (4 layers rebuild, 2,202 MB pull)
    s2 = {
        'hdr-bad': {'fill': YELLOW},
        'res-bad': {'o': 1, 'fill': YELLOW},
        f'good-r-{code_idx["good"]}': {'stroke': BLUE, 'fill': '#1c2942'},
        f'good-t-{code_idx["good"]}': {'fill': WHITE},
    }
    for i, (instr, _) in enumerate(bad):
        hit = b2[i][3]
        s2[f'bad-r-{i}'] = {'stroke': TEAL if hit else YELLOW,
                            'fill': '#163336' if hit else '#3b3520'}
        if spec_map[instr][1] is not None:
            s2[f'bad-t-{i}'] = {'fill': TEAL if hit else YELLOW}
    sc.change(bi(f'Editing code on the left invalidates that layer and all layers above it: {rebuilt_bad} layers rebuild and ship {pull_bad_mb} MB.',
                 f'左边一改代码，该层及之上的层全部失效：{rebuilt_bad} 层被迫重建，需重新拉取 {pull_bad_mb} MB。'), s2)

    # Step 3: On the right, all 5 heavy lower layers hit cache!
    s3 = {'hdr-bad': {'fill': WHITE}, 'res-bad': {'fill': RED}, 'hdr-good': {'fill': YELLOW}}
    for i, (instr, _) in enumerate(bad):
        if not b2[i][3]:
            s3[f'bad-r-{i}'] = {'stroke': RED, 'fill': '#3a1f28'}
            if spec_map[instr][1] is not None:
                s3[f'bad-t-{i}'] = {'fill': RED}
    for i in range(code_idx['good']):
        instr = good[i][0]
        s3[f'good-r-{i}'] = {'stroke': YELLOW, 'fill': '#3b3520'}
        if spec_map[instr][1] is not None:
            s3[f'good-t-{i}'] = {'fill': YELLOW}
    sc.change(bi(f'With code placed last on the right, all {cached_good} layers underneath stay unchanged and reuse the build cache.',
                 f'右边把代码放在最顶层，底下 {cached_good} 层原封不动，全部直接复用构建缓存。'), s3)

    # Step 4: Only the 2 MB top code layer rebuilds on the right -> pull 2 MB!
    top_i = code_idx['good']
    s4 = {
        'hdr-good': {'fill': WHITE},
        f'good-r-{top_i}': {'stroke': YELLOW, 'fill': '#3b3520'},
        f'good-t-{top_i}': {'fill': YELLOW},
        'res-good': {'o': 1, 'fill': YELLOW},
    }
    for i in range(top_i):
        instr = good[i][0]
        s4[f'good-r-{i}'] = {'stroke': TEAL, 'fill': '#163336'}
        if spec_map[instr][1] is not None:
            s4[f'good-t-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Only the top {pull_good_mb} MB code layer is rebuilt, so machines holding the previous image pull just {pull_good_mb} MB.',
                 f'只有最顶上 {pull_good_mb} MB 的代码层需要重建，已有旧镜像的机器只需拉取 {pull_good_mb} MB。'), s4)

    # Step 5: Takeaway
    sc.change(bi('Put rarely changed packages at the bottom and frequently edited code on top so daily updates ship megabytes, not gigabytes.',
                 '把少变的大依赖放底层、常改的代码放顶层，日常更新就只需传输几兆而不是几吉字节。'), {
        f'good-r-{top_i}': {'stroke': BLUE, 'fill': '#1c2942'},
        f'good-t-{top_i}': {'fill': WHITE},
        'res-good': {'fill': TEAL},
    })

    return sc


dims['layer-order-cache'] = scene_layer_order_cache().write(OUT, 'layer-order-cache')
print(json.dumps(dims))
