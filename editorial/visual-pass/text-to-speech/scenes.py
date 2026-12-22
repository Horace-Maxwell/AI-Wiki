import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('text-to-speech')
d = ns['demo']()

base_d = [2.0, 2.0, 3.0, 1.0]
scaled_d = [0.5 * v for v in base_d]               # [1.0, 1.0, 1.5, 0.5]
half_up = d['half_up']['counts']                   # [1, 1, 2, 1] -> sum 5
missing = d['missing_phone']                       # [0, 1] from [0.4, 2.0] * 0.5

OUT = R / 'public' / 'anim' / 'text-to-speech'


def scene_length_regulator_and_rounding():
    sc = Scene(bi('Speeding up speech: what rounding does',
                  '语速调快时，取整会带来什么'), h=304)

    sc.text('hdr', 200, 22,
            bi('Length of 4 sounds, in frames · total 8', '4 个音的长度（帧）· 共 8'),
            size=13, fill=WHITE, weight=700, o=0)

    BASE_Y = 166
    MAX_H = 112.0  # 3.0 frames -> 112px
    XS = [68, 156, 244, 332]
    BW = 50
    p_lbls = [bi('Sound 1', '音 1'), bi('Sound 2', '音 2'),
              bi('Sound 3', '音 3'), bi('Sound 4', '音 4')]

    sc.line('base', 28, BASE_Y, 372, BASE_Y, stroke=GREY, sw=1.4, o=0)
    for i, cx in enumerate(XS):
        h = MAX_H * (base_d[i] / 3.2)
        sc.rect(f'pb-{i}', cx - BW / 2, BASE_Y - h, BW, h, fill=BLUE, rx=4, o=0)
        sc.text(f'pv-{i}', cx, BASE_Y - h - 7, f'{base_d[i]:.1f}', size=13, fill=BLUE, weight=700, o=0)
        sc.text(f'pl-{i}', cx, BASE_Y + 18, p_lbls[i], size=13, fill=WHITE, o=0)

    # Deletion callout box at y=198..234
    sc.rect('del-b', 18, 198, 364, 36, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('del-t', 200, 221,
            bi('0.4 × 0.5 = 0.2 → rounds to 0: sound lost',
               '0.4 × 0.5 = 0.2 → 取整为 0：这个音丢了'),
            size=13, fill=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('Rounding can change length or lose a sound',
               '取整会改变总长度，甚至丢掉一个音'),
            size=13, fill=YELLOW, weight=700, o=0)

    def set_bars(vals, cols, fmt='.1f'):
        u = {}
        for i in range(4):
            v = vals[i]
            h = max(2.0, MAX_H * (v / 3.2))
            u[f'pb-{i}'] = {'o': 1, 'y': BASE_Y - h, 'height': h, 'fill': cols[i]}
            u[f'pv-{i}'] = {'o': 1, 'y': BASE_Y - h - 7, 'text': format(v, fmt), 'fill': cols[i]}
        return u

    # Step 1: Base durations [2, 2, 3, 1] -> total 8 frames (alpha = 1.0)
    s1 = {'hdr': {'o': 1, 'fill': YELLOW}, 'base': {'o': 1}}
    for i in range(4):
        s1[f'pl-{i}'] = {'o': 1}
    s1.update(set_bars(base_d, [BLUE, BLUE, YELLOW, BLUE], '.0f'))
    sc.change(
        bi('Made-up example: 4 speech sounds last 8 frames (short slices of time) at normal speed.',
           '虚构例子：常速下 4 个语音共长 8 帧（帧是很短的一小段时间）。'),
        s1,
    )

    # Step 2: Scale by alpha = 0.5 -> bars shrink in place to [1.0, 1.0, 1.5, 0.5] (exact sum 4.0)
    s2 = {'hdr': {'text': bi('Each × 0.5 · total 4.0', '每个 × 0.5 · 共 4.0'), 'fill': YELLOW}}
    s2.update(set_bars(scaled_d, [BLUE, BLUE, YELLOW, YELLOW], '.1f'))
    sc.change(
        bi('To talk twice as fast, halve every length. The exact total is now 4.0 frames.',
           '想快一倍，就把每个长度减半，精确的总长是 4.0 帧。'),
        s2,
    )

    # Step 3: Per-phone half-up rounding -> 1.5 -> 2, 0.5 -> 1! Total jumps from 4 to 5 frames!
    s3 = {'hdr': {'text': bi('Rounded, halves go up · total 5',
                             '取整（半数进一）· 共 5'), 'fill': YELLOW}}
    s3.update(set_bars(half_up, [TEAL, TEAL, YELLOW, YELLOW], '.0f'))
    sc.change(
        bi(f'Frames must be whole. Rounding halves up turns the total into {sum(half_up)}, not 4.',
           f'帧数必须是整数。半数进一后，总数变成 {sum(half_up)}，而不是 4。'),
        s3,
    )

    # Step 4: a new pair of sounds, one very short
    s4 = {
        'hdr': {'text': bi('New example: one very short sound', '新例子：有一个很短的音'), 'fill': YELLOW},
        'pl-0': {'text': bi('short sound', '短音')}, 'pl-1': {'text': bi('other sound', '另一个音')},
        'pl-2': {'o': 0}, 'pl-3': {'o': 0},
    }
    s4.update(set_bars([0.4, 2.0, 0.0, 0.0], [YELLOW, TEAL, DIM, DIM], '.1f'))
    for k in ('pb-2', 'pv-2', 'pb-3', 'pv-3'):
        s4[k] = {'o': 0}
    sc.change(
        bi('A second made-up case: one sound lasts only 0.4 frames, another lasts 2.',
           '另一个虚构例子：一个音只有 0.4 帧长，另一个是 2 帧。'),
        s4,
    )

    # Step 5: halve, round
    s6 = {
        'hdr': {'fill': WHITE}, 'del-b': {'o': 1, 'stroke': YELLOW}, 'del-t': {'o': 1, 'fill': YELLOW},
    }
    s6.update(set_bars([float(missing[0]), float(missing[1]), 0.0, 0.0], [RED, TEAL, DIM, DIM], '.0f'))
    for k in ('pb-2', 'pv-2', 'pb-3', 'pv-3'):
        s6[k] = {'o': 0}
    sc.change(
        bi(f'At double speed the short one is 0.2 frames, which rounds to {missing[0]}. That sound is gone.',
           f'两倍速后短音只剩 0.2 帧，取整为 {missing[0]}。这个音就没了。'),
        s6,
    )

    # Step 6: Takeaway
    s5 = {
        'hdr': {'fill': WHITE}, 'del-b': {'stroke': RED}, 'del-t': {'fill': RED},
        'take-box': {'o': 1}, 'take-txt': {'o': 1},
    }
    sc.change(
        bi('In these examples, rounding one sound at a time changed the total and even erased a short sound.',
           '在这些例子里，逐个取整改变了总长度，甚至让一个短音消失。'),
        s5,
    )

    return sc


dims = {'length-regulator-and-rounding': scene_length_regulator_and_rounding().write(OUT, 'length-regulator-and-rounding')}
print(json.dumps(dims))
