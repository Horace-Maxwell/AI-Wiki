import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('speech-recognition')
d = ns['demo']()

er_raw = float(d['normalization']['raw']['micro_error_rate'])        # 1.0
er_norm = float(d['normalization']['normalized']['micro_error_rate']) # 0.0
er_word = float(d['units']['word']['micro_error_rate'])               # 2.0
er_char = float(d['units']['character']['micro_error_rate'])          # 0.0

OUT = R / 'public' / 'anim' / 'speech-recognition'


def scene_rules_change_error_rate():
    sc = Scene(bi('Same text, different scoring rules',
                  '同样的文字，换规则分数就变'), h=304)

    # Top transcript box
    sc.rect('tx-box', 18, 14, 364, 54, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.text('tx-ref', 30, 36,
            bi('Correct: "HELLO, world!"', '正确文本：“HELLO, world!”'),
            size=13, fill=WHITE, anchor='start', weight=700, o=0)
    sc.text('tx-hyp', 30, 56,
            bi('System wrote: "hello world"', '系统输出：“hello world”'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)

    # Active scoring rule pill
    sc.rect('rl-box', 18, 82, 364, 34, fill='#172136', stroke=PURPLE, sw=1.3, rx=6, o=0)
    sc.text('rl-txt', 200, 104,
            bi('Count words; capitals and marks matter',
               '按词计分；大小写和标点都要对'),
            size=13, fill=PURPLE, weight=700, o=0)

    # Live error rate bar (0.0 to 2.0)
    BX, BW, MAX_ER = 110, 210, 2.0
    sc.text('e-lbl', 18, 158, bi('Error rate', '错误率'), size=13, fill=RED, anchor='start', weight=700, o=0)
    sc.rect('e-tr', BX, 142, BW, 26, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('e-bar', BX, 142, BW * (er_raw / MAX_ER), 26, fill=RED, rx=4, o=0)
    sc.text('e-val', BX + BW + 10, 160, f'{er_raw:.2f}', size=13, fill=RED, anchor='start', weight=700, o=0)

    # Scale markers under bar
    sc.text('sc-0', BX, 184, '0.0', size=13, fill=GREY, o=0)
    sc.text('sc-1', BX + BW / 2, 184, '1.0', size=13, fill=GREY, o=0)
    sc.text('sc-2', BX + BW, 184, '2.0', size=13, fill=GREY, o=0)

    sc.text('note-t', 200, 216,
            bi('2 wrong words out of 2',
               '2 个词里错了 2 个'),
            size=13, fill=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 244, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 267,
            bi('Report the counting rules with the score',
               '报告分数时，要写明计分规则'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: HELLO, world! vs hello world (raw -> 1.00)
    sc.change(
        bi(f"Made-up example: the system wrote no capitals or punctuation. If those count, both words are wrong: error rate {er_raw:.2f}.",
           f"虚构例子：系统没写大写和标点。如果这些也算，两个词都错，错误率 {er_raw:.2f}。"),
        {
            'tx-box': {'o': 1}, 'tx-ref': {'o': 1}, 'tx-hyp': {'o': 1},
            'rl-box': {'o': 1, 'stroke': YELLOW}, 'rl-txt': {'o': 1, 'fill': YELLOW},
            'e-lbl': {'o': 1}, 'e-tr': {'o': 1}, 'e-bar': {'o': 1, 'fill': YELLOW}, 'e-val': {'o': 1, 'fill': YELLOW},
            'sc-0': {'o': 1}, 'sc-1': {'o': 1}, 'sc-2': {'o': 1}, 'note-t': {'o': 1},
        },
    )

    # Step 2: Turn on normalization -> drops in place to 0.00!
    sc.change(
        bi(f"Now ignore capitals and punctuation. The two texts are unchanged, yet the error rate drops to {er_norm:.2f}.",
           f"现在忽略大小写和标点。两段文字一字未改，错误率却降到 {er_norm:.2f}。"),
        {
            'rl-box': {'stroke': YELLOW},
            'rl-txt': {'text': bi('Count words; ignore capitals and marks',
                                  '按词计分；忽略大小写和标点'), 'fill': YELLOW},
            'e-bar': {'width': 2.0, 'fill': YELLOW},
            'e-val': {'text': f'{er_norm:.2f}', 'fill': YELLOW},
            'note-t': {'text': bi('0 wrong words out of 2', '2 个词里错了 0 个')},
        },
    )

    # Step 3: Switch to 中文 vs 中 文 in word mode -> 2.00!
    sc.change(
        bi(f"New case: the system puts a space inside 中文 (Chinese). Counting words gives 2 errors on 1 word, a rate of {er_word:.2f}.",
           f"换一例：系统在“中文”中间加了空格。按词算，1 个词出了 2 处错，错误率 {er_word:.2f}。"),
        {
            'tx-ref': {'text': bi('Correct: "中文" (one word)', '正确文本：“中文”')},
            'tx-hyp': {'text': bi('System wrote: "中 文" (a space)', '系统输出：“中 文”（多了空格）')},
            'rl-box': {'stroke': YELLOW},
            'rl-txt': {'text': bi('Count words, split at spaces', '按词计分，以空格分词'), 'fill': YELLOW},
            'e-bar': {'width': BW * (er_word / MAX_ER), 'fill': YELLOW},
            'e-val': {'text': f'{er_word:.2f}', 'fill': YELLOW},
            'note-t': {'text': bi('2 errors against 1 correct word', '正确文本 1 个词，却有 2 处错')},
        },
    )

    # Step 4: Switch to character unit -> drops in place from 2.00 to 0.00!
    sc.change(
        bi(f"Count characters instead and skip spaces: both characters are right, and the rate drops to {er_char:.2f}.",
           f"改为按字计算、不算空格：两个字都对，错误率降到 {er_char:.2f}。"),
        {
            'rl-box': {'stroke': YELLOW},
            'rl-txt': {'text': bi('Count characters; skip spaces', '按字计分，不算空格'), 'fill': YELLOW},
            'e-bar': {'width': 2.0, 'fill': YELLOW},
            'e-val': {'text': f'{er_char:.2f}', 'fill': YELLOW},
            'note-t': {'text': bi('0 errors out of 2 characters', '2 个字里 0 处错')},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi("In these small examples, only the counting rules changed the score. So always report the rules with it.",
           "在这些小例子里，改变分数的只是计分规则。所以报分数时要一并说明规则。"),
        {
            'rl-box': {'stroke': TEAL}, 'rl-txt': {'fill': TEAL},
            'e-bar': {'fill': TEAL}, 'e-val': {'fill': TEAL},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'rules-change-error-rate': scene_rules_change_error_rate().write(OUT, 'rules-change-error-rate')}
print(json.dumps(dims))
