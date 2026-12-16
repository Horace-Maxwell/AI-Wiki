import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'shannon'
dims = {}


def scene_codes_errors_and_meaning():
    yr_comm = 1948

    sc = Scene(bi('Codes, bit errors and message meaning',
                  '编码、检错与消息意义的区别'), h=242)

    # Row 1: full 2-bit code (A=00, B=01, C=10, D=11)
    sc.rect('b-s2', 16, 42, 90, 34, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-s2', 61, 64, bi('Send A: 00', '发 A：00'),
            size=13, color=YELLOW, weight=600, o=0)
    sc.arrow('a-2a', 109, 59, 124, 59, color=GREY, width=2.0, o=0)

    sc.rect('b-p2', 127, 44, 92, 30, fill='#172136', stroke=YELLOW, sw=1.5, rx=5, o=0)
    sc.text('t-p2', 173, 64, '00', size=13, color=YELLOW, weight=700, o=0)
    sc.arrow('a-2b', 222, 59, 237, 59, color=GREY, width=2.0, o=0)

    sc.rect('b-r2', 240, 42, 144, 34, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-r2', 312, 64, bi('✓ Recovers A', '✓ 恢复出 A'),
            size=13, color=YELLOW, weight=700, o=0)

    # Row 2: 3-bit even-parity code (A=000, B=011, C=101, D=110)
    sc.rect('b-s3', 16, 116, 90, 34, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-s3', 61, 138, bi('Send A: 000', '发 A：000'),
            size=13, color=YELLOW, weight=600, o=0)
    sc.arrow('a-3a', 109, 133, 124, 133, color=GREY, width=2.0, o=0)

    sc.rect('b-p3', 127, 118, 92, 30, fill='#172136', stroke=YELLOW, sw=1.5, rx=5, o=0)
    sc.text('t-p3', 173, 138, bi('Flip → 010', '翻转 → 010'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.arrow('a-3b', 222, 133, 237, 133, color=GREY, width=2.0, o=0)

    sc.rect('b-r3', 240, 116, 144, 34, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-r3', 312, 138, bi('✓ Odd 1s: alert', '✓ 奇数个1：报警'),
            size=13, color=YELLOW, weight=700, o=0)

    # Scope note & takeaway
    sc.text('t-mean', 200, 186,
            bi('Catches 1-bit flips; 2-bit flips & meaning stay outside',
               '可检出单比特错；双比特错与消息含义仍在其外'),
            size=13, color=YELLOW, anchor='middle', weight=600, o=0)

    sc.text('t-end', 200, 224,
            bi('Reliable signal delivery is separate from meaning',
               '可靠传递信号与理解消息意义是两回事'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Clean 2-bit transmission
    sc.step(bi('In a made-up four-label code, two clean bits send A as 00 and recover A—without saying what A means.',
               '在虚构的四标签码表中，无差错信道把 A 编成 00 并恢复出 A——但这并不决定 A 的意思。'),
            b__s2={'o': 1, 'stroke': BLUE}, t__s2={'o': 1, 'fill': BLUE},
            a__2a={'o': 1}, b__p2={'o': 1, 'stroke': YELLOW}, t__p2={'o': 1, 'fill': YELLOW},
            a__2b={'o': 1}, b__r2={'o': 1, 'stroke': YELLOW}, t__r2={'o': 1, 'fill': YELLOW})

    # Step 2: Single-bit flip turns 00 into 01 -> silently misread as B
    sc.step(bi('If one bit flips so 00 becomes 01, the receiver outputs B with no warning because 01 is valid too.',
               '若一位翻转使 00 变成 01，接收端会毫无警觉地输出 B，因为 01 本身也是合法编码。'),
            b__p2={'stroke': YELLOW},
            t__p2={'fill': YELLOW, 'text': bi('Flip → 01', '翻转 → 01')},
            b__r2={'stroke': YELLOW},
            t__r2={'fill': YELLOW, 'text': bi('✕ Outputs B', '✕ 误输出 B')})

    # Step 3: Even-parity bit sends A as 000; 1-bit flip -> 010 (odd count) caught!
    sc.step(bi('Add one check bit so the number of 1s is even: A becomes 000. If one bit flips to 010, the count of 1s is odd, so the error is caught.',
               '加一个校验位，让 1 的个数是偶数：A 变成 000。一位翻成 010 时，1 的个数变成奇数，错误就被发现了。'),
            b__p2={'stroke': RED}, t__p2={'fill': RED},
            b__r2={'stroke': RED}, t__r2={'fill': RED},
            b__s3={'o': 1, 'stroke': BLUE}, t__s3={'o': 1, 'fill': BLUE},
            a__3a={'o': 1}, b__p3={'o': 1, 'stroke': YELLOW}, t__p3={'o': 1, 'fill': YELLOW},
            a__3b={'o': 1}, b__r3={'o': 1, 'stroke': YELLOW}, t__r3={'o': 1, 'fill': YELLOW})

    # Step 4: Limits of parity + Shannon's 1948 separation of communication from semantics
    sc.step(bi(f'The check can miss two flipped bits. And even a perfect check says nothing about what A means, a split Shannon made in {yr_comm}.',
               f'这个校验可能漏掉两位同时翻转。而且再好的校验也说不出 A 是什么意思，香农在 {yr_comm} 年就把这两件事分开了。'),
            b__p3={'stroke': PURPLE}, t__p3={'fill': PURPLE},
            b__r3={'stroke': TEAL}, t__r3={'fill': TEAL},
            t__mean={'o': 1, 'fill': YELLOW})

    # Step 5: Takeaway
    sc.step(bi('In this small example, telling messages apart, catching errors and knowing what a message means are three separate problems.',
               '在这个小例子里，区分不同的消息、发现传输错误、知道消息是什么意思，是三件各自独立的事。'),
            t__mean={'fill': GREY},
            t__end={'o': 1})

    return sc


dims['codes-errors-and-meaning'] = scene_codes_errors_and_meaning().write(OUT, 'codes-errors-and-meaning')
print(json.dumps(dims))
