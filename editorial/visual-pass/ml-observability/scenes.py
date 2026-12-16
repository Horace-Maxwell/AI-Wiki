import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ml-observability')
np_mod = ns['np']
acc_clean = round(float(np_mod.mean((ns['score_clean'] > 0.5) == ns['y'])), 3)
acc_all = round(float(ns['correct'].mean()), 3)
acc_slice = round(float(ns['rows'][0][3]), 3)
med_ok = round(float(np_mod.median(ns['logged_amount'][~ns['bug']])))
med_bug = round(float(np_mod.median(ns['logged_amount'][ns['bug']])))
unit_factor = 100

OUT = R / 'public' / 'anim' / 'ml-observability'
dims = {}


def scene_slicing_and_logged_features():
    sc = Scene(bi('Slicing logs to uncover a hidden bug',
                  '用日志切片找出被掩盖的缺陷'), h=256)

    x0 = 128
    ascale = 200.0
    w_clean = acc_clean * ascale
    w_all = acc_all * ascale
    w_slice = acc_slice * ascale

    sc.text('hdr-top', 200, 26,
            bi('Accuracy: everyone vs one group', '准确率：全部请求与某一小组'),
            size=13, fill=GREY, weight=700, o=0)

    sc.text('rl-0', x0 - 8, 56, bi('Without bug', '无缺陷基准'),
            size=13, fill=GREY, anchor='end', o=0)
    sc.rect('rb-0', x0, 41, w_clean, 19, fill=TEAL, rx=3, o=0)
    sc.text('rv-0', x0 + w_clean + 8, 56, f'{acc_clean:.3f} ✓',
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.text('rl-1', x0 - 8, 86, bi('All requests', '全部请求'),
            size=13, fill=WHITE, anchor='end', o=0)
    sc.rect('rb-1', x0, 71, w_all, 19, fill=BLUE, rx=3, o=0)
    sc.text('rv-1', x0 + w_all + 8, 86, f'{acc_all:.3f}',
            size=13, fill=BLUE, anchor='start', weight=700, o=0)

    sc.text('rl-2', x0 - 8, 116, bi('Android 4.2', '安卓 4.2'),
            size=13, fill=WHITE, anchor='end', o=0)
    sc.rect('rb-2', x0, 71, w_all, 19, fill=RED, rx=3, o=0)
    sc.text('rv-2', x0 + w_slice + 8, 116, f'{acc_slice:.3f} ✗',
            size=13, fill=RED, anchor='start', weight=700, o=0)

    sc.line('sep', 24, 144, 376, 144, stroke=DIM, width=1.3, dash='4 4', o=0)
    sc.text('hdr-bot', 200, 166,
            bi('Middle purchase amount the model got', '模型收到的金额中间值'),
            size=13, fill=GREY, weight=700, o=0)

    sc.text('fl-0', x0 - 8, 196, bi('Other rows', '其余请求'),
            size=13, fill=GREY, anchor='end', o=0)
    sc.rect('fb-0', x0, 182, 12, 18, fill=TEAL, rx=3, o=0)
    sc.text('fv-0', x0 + 20, 196, f'{med_ok} ✓',
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.text('fl-1', x0 - 8, 226, bi('Android 4.2', '安卓 4.2'),
            size=13, fill=WHITE, anchor='end', o=0)
    sc.rect('fb-1', x0, 212, 12, 18, fill=RED, rx=3, o=0)
    sc.text('fv-1', x0 + 172, 226, f'{med_bug} ✗',
            size=13, fill=RED, anchor='start', weight=700, o=0)

    # Step 1: Overall accuracy barely drops (0.766 -> 0.758)
    sc.change(bi('In this synthetic example, the share of right predictions (accuracy) dips only from 0.766 to 0.758. That hides a bug.',
                 '在这个合成例子里，预测的正确率只从 0.766 降到 0.758，一个故障就被藏住了。'), {
        'hdr-top': {'o': 1},
        'rl-0': {'o': 1}, 'rb-0': {'o': 1}, 'rv-0': {'o': 1},
        'rl-1': {'o': 1}, 'rb-1': {'o': 1, 'fill': YELLOW}, 'rv-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Slicing exposes Android 4.2 collapsing to 0.374
    sc.change(bi('Splitting the records into groups by phone type and app version shows one group, Android 4.2, is right only 0.374 of the time.',
                 '按手机系统和应用版本把记录分成小组后，发现安卓 4.2 这一组只有 0.374 的预测是对的。'), {
        'rb-1': {'fill': BLUE}, 'rv-1': {'fill': BLUE},
        'rl-2': {'o': 1, 'fill': YELLOW},
        'rb-2': {'o': 1, 'y': 101, 'width': w_slice, 'fill': YELLOW},
        'rv-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Check logged feature values -> normal median is 33
    sc.change(bi('Now look at the purchase amount the model was given. For most requests the middle value is 33.',
                 '再看模型拿到的购买金额。大多数请求的中间值是 33。'), {
        'rl-2': {'fill': WHITE}, 'rb-2': {'fill': RED}, 'rv-2': {'fill': RED},
        'sep': {'o': 1}, 'hdr-bot': {'o': 1},
        'fl-0': {'o': 1}, 'fb-0': {'o': 1, 'fill': YELLOW}, 'fv-0': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Android 4.2 logged amount jumps to 3152 (cents instead of dollars, 100x)
    sc.change(bi('For Android 4.2 the middle amount is 3152. That version sent prices in cents, so amounts were 100 times too big.',
                 '安卓 4.2 的金额中间值是 3152。这个版本按美分发送价格，数值大了 100 倍。'), {
        'fb-0': {'fill': TEAL}, 'fv-0': {'fill': TEAL},
        'fl-1': {'o': 1, 'fill': YELLOW},
        'fb-1': {'o': 1, 'width': 164, 'fill': YELLOW},
        'fv-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this example, splitting the records showed which group broke, and the recorded inputs showed why.',
                 '在这个例子里，把记录分组指出了哪一组出了问题，记录下来的输入则说明了原因。'), {
        'fl-1': {'fill': WHITE},
        'fb-1': {'fill': RED},
        'fv-1': {'fill': RED},
    })

    return sc


dims['slicing-and-logged-features'] = scene_slicing_and_logged_features().write(
    OUT, 'slicing-and-logged-features')
print(json.dumps(dims))
