import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('stemming-lemmatization')

tr_feed = ns['stem_trace']('feed')
tr_seated = ns['stem_trace']('seated')

feed_1b = next(s for s in tr_feed['stages'] if s['step'] == '1b')
seated_1b = next(s for s in tr_seated['stages'] if s['step'] == '1b')
seated_5a = next(s for s in tr_seated['stages'] if s['step'] == '5a')
m_f = ns['measure']('f')          # 0
m_seat = ns['measure']('seat')    # 1

OUT = R / 'public' / 'anim' / 'stemming-lemmatization'


def scene_porter_stage_detour():
    sc = Scene(bi('How word-cutting rules work, step by step',
                  '砍词尾的规则怎样一步步执行'), h=304)

    # Current word hero card
    sc.rect('w-box', 60, 18, 280, 56, fill='#172136', stroke=BLUE, sw=1.6, rx=8, o=0)
    sc.text('w-txt', 200, 52, bi('"feed"', '“feed”'), size=20, fill=WHITE, weight=700, o=0)

    # Stage & rule check box
    sc.rect('r-box', 18, 92, 364, 58, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)
    sc.text('r-st', 30, 114,
            bi('Rule step 1b: the ending "eed" matches', '规则步骤 1b：匹配到词尾“eed”'),
            size=13, fill=PURPLE, anchor='start', weight=700, o=0)
    sc.text('r-ck', 30, 138,
            bi('Left over: "f", no vowel-consonant pair',
               '剩下“f”：没有“元音+辅音”组合'),
            size=13, fill=RED, anchor='start', weight=700, o=0)

    # Path trace pills along y=174..208
    sc.rect('p1', 26, 174, 100, 34, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('p1-t', 76, 196, bi('"seated"', '“seated”'), size=13, fill=BLUE, weight=700, o=0)
    sc.arrow('ar1', 128, 191, 148, 191, color=GREY, sw=1.8, o=0)

    sc.rect('p2', 150, 174, 100, 34, fill='#172136', stroke=PURPLE, sw=1.3, rx=6, o=0)
    sc.text('p2-t', 200, 196, bi(f'"{seated_1b["after"]}"', f'“{seated_1b["after"]}”'), size=13, fill=PURPLE, weight=700, o=0)
    sc.arrow('ar2', 252, 191, 272, 191, color=GREY, sw=1.8, o=0)

    sc.rect('p3', 274, 174, 100, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('p3-t', 324, 196, bi(f'"{seated_5a["after"]}"', f'“{seated_5a["after"]}”'), size=13, fill=TEAL, weight=700, o=0)

    sc.text('p-lbl', 200, 226,
            bi('Step 1b adds "e"; step 5a removes it',
               '步骤 1b 加上“e”，步骤 5a 再删掉'),
            size=13, fill=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('Here, the longest ending and step order decide',
               '本例中，最长词尾和步骤顺序起决定作用'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Start with "feed" -> Stage 1b matches longest suffix -eed, root "f" has m=0
    sc.change(
        bi("Porter's 1980 rules cut word endings to make a search key. For \"feed\", they first find the ending \"eed\".",
           "1980 版 Porter 规则砍掉词尾，得到检索用的词干。遇到“feed”，先匹配到词尾“eed”。"),
        {
            'w-box': {'o': 1, 'stroke': YELLOW}, 'w-txt': {'o': 1, 'fill': YELLOW},
            'r-box': {'o': 1, 'stroke': YELLOW}, 'r-st': {'o': 1, 'fill': YELLOW}, 'r-ck': {'o': 1},
        },
    )

    # Step 2: Condition fails -> Stage 1b stops without trying "-ed", so "feed" stays "feed"!
    sc.change(
        bi(f"This rule needs a vowel-then-consonant pair before \"eed\". \"f\" has none, so \"{feed_1b['after']}\" stays as it is.",
           f"这条规则要求“eed”前有“元音+辅音”组合。“f”没有，所以“{feed_1b['after']}”原样保留。"),
        {
            'w-box': {'stroke': TEAL}, 'w-txt': {'fill': TEAL},
            'r-box': {'stroke': RED}, 'r-st': {'fill': PURPLE},
            'r-ck': {'text': bi('Test fails: stop, and do not try "ed"',
                                '条件不满足：停下，也不再试“ed”'), 'fill': YELLOW},
        },
    )

    # Step 3: Switch to "seated" -> Stage 1b strips "-ed" to "seat", then repair adds "e" -> "seate"!
    sc.change(
        bi(f"Now \"seated\": the rules cut \"ed\" to get \"seat\", then add an \"e\" after \"at\", giving \"{seated_1b['after']}\".",
           f"再看“seated”：规则删掉“ed”得到“seat”，又因以“at”结尾补上“e”，变成“{seated_1b['after']}”。"),
        {
            'w-box': {'stroke': YELLOW}, 'w-txt': {'text': bi(f'"{seated_1b["after"]}"', f'“{seated_1b["after"]}”'), 'fill': YELLOW},
            'r-box': {'stroke': YELLOW},
            'r-st': {'text': bi('Step 1b: cut "ed", then turn "at" into "ate"',
                                '步骤 1b：删“ed”，再把“at”补成“ate”'), 'fill': YELLOW},
            'r-ck': {'text': bi(f'"seated" → "{seated_1b["after"]}" (halfway form)',
                                f'“seated” → “{seated_1b["after"]}”（中间形式）'), 'fill': PURPLE},
            'p1': {'o': 1}, 'p1-t': {'o': 1}, 'ar1': {'o': 1, 'stroke': YELLOW},
            'p2': {'o': 1, 'stroke': YELLOW}, 'p2-t': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 4: Stage 5a removes trailing "e" -> "seat"
    sc.change(
        bi(f"A later step tests the word again and removes that added \"e\". The result is \"{seated_5a['after']}\".",
           f"后面的步骤再检查一次，删掉刚补的“e”，结果是“{seated_5a['after']}”。"),
        {
            'w-box': {'stroke': TEAL}, 'w-txt': {'text': bi(f'"{seated_5a["after"]}"', f'“{seated_5a["after"]}”'), 'fill': YELLOW},
            'r-box': {'stroke': TEAL},
            'r-st': {'text': bi('Step 5a: its test passes, so drop the "e"',
                                '步骤 5a：条件满足，删去末尾“e”'), 'fill': YELLOW},
            'r-ck': {'text': bi(f'"{seated_1b["after"]}" → "{seated_5a["after"]}" ✓',
                                f'“{seated_1b["after"]}” → “{seated_5a["after"]}” ✓'), 'fill': TEAL},
            'ar1': {'stroke': GREY}, 'p2': {'stroke': PURPLE}, 'p2-t': {'fill': PURPLE},
            'ar2': {'o': 1, 'stroke': YELLOW},
            'p3': {'o': 1, 'stroke': YELLOW}, 'p3-t': {'o': 1, 'fill': YELLOW},
            'p-lbl': {'o': 1},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi("In these rules, each step works on what the step before left. It is not just chopping until a word looks short.",
           "在这套规则里，每一步处理的是上一步留下的结果，并不是一直删到够短为止。"),
        {
            'w-txt': {'fill': TEAL}, 'r-st': {'fill': PURPLE},
            'ar2': {'stroke': GREY}, 'p3': {'stroke': TEAL}, 'p3-t': {'fill': TEAL},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'porter-stage-detour': scene_porter_stage_detour().write(OUT, 'porter-stage-detour')}
print(json.dumps(dims))
