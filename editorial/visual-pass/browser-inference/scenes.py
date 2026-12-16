import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('browser-inference')
MB = float(ns['MB'])
SHARD = float(ns['SHARD'])
BW = float(ns['BANDWIDTH'])
RTT = float(ns['RTT'])
PAR = int(ns['PARALLEL'])
CACHE = float(ns['CACHE_READ'])
INIT = float(ns['INIT'])

med_params = 25e6
med_m = int(round(med_params / 1e6))  # 25


def timings(bits):
    size = med_params * bits / 8.0
    shards = math.ceil(size / SHARD)
    first = size / BW + math.ceil(shards / PAR) * RTT + INIT
    repeat = size / CACHE + INIT
    return int(round(size / MB)), round(first, 2), round(repeat, 2)


mb32, f32, r32 = timings(32)  # 100, 40.55, 0.50
mb16, f16, r16 = timings(16)  # 50,  20.45, 0.40
mb8, f8, r8 = timings(8)      # 25,  10.40, 0.35

OUT = R / 'public' / 'anim' / 'browser-inference'
dims = {}


def scene_download_vs_cache():
    sc = Scene(bi('First download vs cached reload in a browser',
                  '浏览器首次下载与缓存重载对比'), h=218)

    x_lbl = 116.0
    x_bar = 124.0
    scale = 4.75  # px per second (40.55 s -> 192.6 px)
    ys = [48.0, 108.0, 168.0]

    sc.text('hdr-f', x_bar, 25,
            bi('First visit (network)', '首次访问（下载）'),
            size=13, color=BLUE, anchor='start', weight=600, o=0)
    sc.text('hdr-r', 380, 25,
            bi('Repeat (cache)', '再次访问（缓存）'),
            size=13, color=TEAL, anchor='end', weight=600, o=0)

    items = [
        ('32', bi(f'32-bit ({mb32} MB)', f'32 位 ({mb32} MB)'), f32, r32),
        ('16', bi(f'16-bit ({mb16} MB)', f'16 位 ({mb16} MB)'), f16, r16),
        ('8', bi(f'8-bit ({mb8} MB)', f'8 位 ({mb8} MB)'), f8, r8),
    ]
    for (tag, lbl, fv, rv), y in zip(items, ys):
        sc.text(f'lbl-{tag}', x_lbl, y + 15, lbl, size=13, color=WHITE, anchor='end', weight=600, o=0)
        # Top sub-bar: first visit
        sc.rect(f'bf-{tag}', x_bar, y, 0, 14, fill=BLUE, rx=2, o=0)
        sc.text(f'vf-{tag}', x_bar + fv * scale + 6, y + 12, f'{fv:.2f} s',
                size=13, color=BLUE, anchor='start', weight=700, o=0)
        # Bottom sub-bar: cached repeat visit
        rw = max(2.5, rv * scale)
        sc.rect(f'br-{tag}', x_bar, y + 18, 0, 14, fill=TEAL, rx=2, o=0)
        sc.text(f'vr-{tag}', x_bar + rw + 6, y + 30, f'{rv:.2f} s',
                size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Step 1: 25M model in 32-bit float = 100 MB -> 40.55 s first visit
    sc.change(bi(f'In this made-up web model, 32-bit weights weigh {mb32} MB and take {f32:.2f} s to download on a made-up slow network.',
                 f'在这个虚构模型里，32 位权重达 {mb32} MB，在一个虚构的慢速网络上首次下载需 {f32:.2f} 秒。'), {
        'hdr-f': {'o': 1, 'fill': YELLOW},
        'lbl-32': {'o': 1},
        'bf-32': {'o': 1, 'width': f32 * scale, 'fill': YELLOW},
        'vf-32': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Shrinking to 16-bit (50 MB) and 8-bit (25 MB) cuts first visit to 20.45 s and 10.40 s
    sc.change(bi(f'Halving bits shrinks the download: 16-bit drops to {f16:.2f} s, and 8-bit drops to {f8:.2f} s.',
                 f'降低位宽直接缩小下载量：16 位降至 {f16:.2f} 秒，8 位进一步降至 {f8:.2f} 秒。'), {
        'hdr-f': {'fill': BLUE},
        'bf-32': {'fill': BLUE},
        'vf-32': {'fill': BLUE},
        'lbl-16': {'o': 1},
        'bf-16': {'o': 1, 'width': f16 * scale, 'fill': YELLOW},
        'vf-16': {'o': 1, 'fill': YELLOW},
        'lbl-8': {'o': 1},
        'bf-8': {'o': 1, 'width': f8 * scale, 'fill': YELLOW},
        'vf-8': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Browser cache cuts repeat visits to <= 0.50 s across all three formats
    sc.change(bi(f'Once cached locally, repeat visits read from disk in {r32:.2f} s, {r16:.2f} s, and {r8:.2f} s—mostly the {INIT:.2f} s startup.',
                 f'存入浏览器本地缓存后，再次打开仅需 {r32:.2f}、{r16:.2f} 和 {r8:.2f} 秒，主要是 {INIT:.2f} 秒的启动开销。'), {
        'bf-16': {'fill': BLUE}, 'vf-16': {'fill': BLUE},
        'bf-8': {'fill': BLUE}, 'vf-8': {'fill': BLUE},
        'hdr-r': {'o': 1, 'fill': YELLOW},
        'br-32': {'o': 1, 'width': max(2.5, r32 * scale), 'fill': YELLOW}, 'vr-32': {'o': 1, 'fill': YELLOW},
        'br-16': {'o': 1, 'width': max(2.5, r16 * scale), 'fill': YELLOW}, 'vr-16': {'o': 1, 'fill': YELLOW},
        'br-8': {'o': 1, 'width': max(2.5, r8 * scale), 'fill': YELLOW}, 'vr-8': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Because a web page ships the model to the user, shrinking weights rules the first visit and caching rules every visit after.',
                 '网页推理要把模型送到用户端，因此压缩权重决定首次打开速度，而浏览器缓存决定后续每次访问。'), {
        'hdr-r': {'fill': TEAL},
        'br-32': {'fill': TEAL}, 'vr-32': {'fill': TEAL},
        'br-16': {'fill': TEAL}, 'vr-16': {'fill': TEAL},
        'br-8': {'fill': TEAL}, 'vr-8': {'fill': TEAL},
    })

    return sc


dims['download-vs-cache'] = scene_download_vs_cache().write(OUT, 'download-vs-cache')
print(json.dumps(dims))
