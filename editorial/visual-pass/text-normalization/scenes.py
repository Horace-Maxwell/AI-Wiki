import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('text-normalization')
d = ns['demo']()

n_raw = d['audits']['canonical']['distinct_raw']           # 18
n_nfc = d['audits']['canonical']['distinct_keys']          # 17
n_nfkc = d['audits']['compatibility']['distinct_keys']     # 13
n_srch = d['audits']['search_policy']['distinct_keys']     # 11

off = d['offset_example']
span_raw = off['raw_codepoint_span']                       # [7, 11]
span_norm = off['normalized_codepoint_span']               # [8, 12]

OUT = R / 'public' / 'anim' / 'text-normalization'


def scene_policy_collisions_and_offset_shift():
    sc = Scene(bi('Looser matching merges entries, moves text',
                  '放宽匹配：条目合并，位置移动'), h=304)

    # Top: Distinct-keys meter bar shrinking in place 18 -> 17 -> 13 -> 11
    sc.text('k-hdr', 18, 22, bi('Different entries left, out of 18 strings',
                                '18 个不同字符串，还剩几种写法'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)

    BX, BW, BY = 114, 212, 34
    sc.text('p-lbl', 18, BY + 18, bi('Raw', '原串'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.rect('k-tr', BX, BY, BW, 26, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('k-bar', BX, BY, BW, 26, fill=BLUE, rx=4, o=0)
    sc.text('k-val', BX + BW + 10, BY + 18, f'{n_raw} / {n_raw}',
            size=13, fill=BLUE, anchor='start', weight=700, o=0)

    # Middle: Merged-pair spotlight box
    sc.rect('m-box', 18, 78, 364, 52, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('m-top', 200, 99, bi('No strings merged yet', '尚未合并任何字符串'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('m-sub', 200, 121, bi('Café ≠ Cafe+accent · ① ≠ 1 · ℝ ≠ R', 'Café ≠ Cafe+重音 · ① ≠ 1 · ℝ ≠ R'),
            size=13, fill=GREY, o=0)

    # Offset shift visual (y=148..228): highlight window sliding right when ß -> ss
    sc.text('o-hdr', 18, 152, bi('Where “Café” sits (positions from 0)',
                                 '“Café” 在第几个位置（从 0 数起）'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)
    sc.rect('o-box', 18, 162, 364, 62, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('o-str', 200, 184, bi('"Straße Café" → [7, 11) = "Café"',
                                  '“Straße Café” → [7, 11) = “Café”'),
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('o-slc', 200, 210, bi('Saved position [7, 11) points to it',
                                  '记下的位置 [7, 11) 指向它'),
            size=13, fill=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('Keep the original; recheck positions after changes',
               '保留原文；长度一变，位置要重算'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: 18 raw strings -> NFC merges canonical pair Café/Cafe+accent (18 -> 17)
    sc.change(
        bi(f'A standard cleanup (NFC) treats two ways of typing é as one. {n_raw} different strings become {n_nfc} entries.',
           f'标准整理方式 NFC 把 é 的两种打法视为一样：{n_raw} 种字符串变成 {n_nfc} 种。'),
        {
            'k-hdr': {'o': 1}, 'p-lbl': {'o': 1, 'text': bi('NFC', 'NFC 规范'), 'fill': YELLOW},
            'k-tr': {'o': 1}, 'k-bar': {'o': 1, 'width': BW * (n_nfc / n_raw), 'fill': YELLOW},
            'k-val': {'o': 1, 'text': f'{n_nfc} / {n_raw}', 'fill': YELLOW},
            'm-box': {'o': 1, 'stroke': YELLOW},
            'm-top': {'o': 1, 'text': bi('Same letter typed two ways: merged', '同一字母的两种打法：合并'), 'fill': YELLOW},
            'm-sub': {'o': 1, 'text': bi('Café = Cafe+accent · ① ≠ 1 · ℝ ≠ R', 'Café = Cafe+重音 · ① ≠ 1 · ℝ ≠ R')},
        },
    )

    # Step 2: NFKC merges compatibility pairs (17 -> 13): ①->1, ℝ->R, ＡＩ->AI, NBSP->space
    sc.change(
        bi(f'A looser one (NFKC) also treats ① like 1 and the math letter ℝ like R. {n_nfkc} entries remain.',
           f'更宽的 NFKC 还把 ① 当成 1、把数学字母 ℝ 当成 R，只剩 {n_nfkc} 种。'),
        {
            'p-lbl': {'text': bi('NFKC', 'NFKC 兼容'), 'fill': YELLOW},
            'k-bar': {'width': BW * (n_nfkc / n_raw), 'fill': YELLOW},
            'k-val': {'text': f'{n_nfkc} / {n_raw}', 'fill': YELLOW},
            'm-box': {'stroke': PURPLE},
            'm-top': {'text': bi('Special forms of a character: merged too', '字符的特殊样式：也合并'), 'fill': PURPLE},
            'm-sub': {'text': bi('① → 1 · ℝ → R · ＡＩ → AI', '① → 1 · ℝ → R · ＡＩ → AI'), 'fill': WHITE},
        },
    )

    # Step 3: Search policy (NFKC + casefold + whitespace) -> 13 -> 11 keys (Straße -> strasse)
    sc.change(
        bi(f'Also ignore letter case and extra spaces: Straße now matches STRASSE. {n_srch} entries are left.',
           f'再忽略大小写和多余空格：Straße 与 STRASSE 也算一样，剩 {n_srch} 种。'),
        {
            'p-lbl': {'text': bi('Search', '检索策略'), 'fill': YELLOW},
            'k-bar': {'width': BW * (n_srch / n_raw), 'fill': YELLOW},
            'k-val': {'text': f'{n_srch} / {n_raw}', 'fill': YELLOW},
            'm-box': {'stroke': TEAL},
            'm-top': {'text': bi('Letter case and extra spaces: ignored', '忽略大小写和多余空格'), 'fill': TEAL},
            'm-sub': {'text': bi('Straße → strasse · tabs/spaces → single space', 'Straße → strasse · 空白段 → 单空格'), 'fill': WHITE},
        },
    )

    # Step 4: Expanding ß -> ss shifts code-point span [7,11) -> [8,12); reusing old span gives " caf"!
    sc.change(
        bi('Now suppose we had noted where “Café” sits inside the original text “Straße Café”.',
           '假设我们记下了 “Café” 在原文 “Straße Café” 里的位置。'),
        {
            'p-lbl': {'fill': TEAL}, 'k-bar': {'fill': TEAL}, 'k-val': {'fill': TEAL},
            'o-hdr': {'o': 1}, 'o-box': {'o': 1, 'stroke': YELLOW},
            'o-str': {'o': 1, 'fill': YELLOW}, 'o-slc': {'o': 1},
        },
    )

    sc.change(
        bi(f'That ß → ss expansion makes the text longer, so “café” moves one place. The old position now gives “{off["wrong_slice_if_reused"]}”.',
           f'ß 变成 ss 后文本变长，“café” 后移一位。旧位置现在取出的是 “{off["wrong_slice_if_reused"]}”。'),
        {
            'p-lbl': {'fill': TEAL}, 'k-bar': {'fill': TEAL}, 'k-val': {'fill': TEAL},
            'o-hdr': {'o': 1}, 'o-box': {'o': 1, 'stroke': YELLOW},
            'o-str': {'o': 1, 'text': bi('"strasse café" → now [8, 12) = "café"',
                                         '“strasse café” → 现在是 [8, 12)'), 'fill': YELLOW},
            'o-slc': {'o': 1, 'text': bi(f'Old [7, 11) gives "{off["wrong_slice_if_reused"]}" ✗',
                                         f'旧的 [7, 11) 取出 “{off["wrong_slice_if_reused"]}” ✗'), 'fill': RED},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi('Keep the original text, check what got merged, and recompute positions when the length changes.',
           '保留原文，检查哪些内容被合并了；长度一变，就重新计算位置。'),
        {
            'o-box': {'stroke': DIM}, 'o-str': {'fill': TEAL},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'policy-collisions-and-offset-shift': scene_policy_collisions_and_offset_shift().write(OUT, 'policy-collisions-and-offset-shift')}
print(json.dumps(dims))
