import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('data-formats')
rows = ns['rows']
Decimal = ns['Decimal']
encode_csv = ns['encode_csv']
decode_csv = ns['decode_csv']
encode_json = ns['encode_json']
decode_json = ns['decode_json']

csv_text = encode_csv(rows)
json_text = encode_json(rows)
assert decode_csv(csv_text) == rows
assert decode_json(json_text) == rows
assert Decimal(float(rows[0].reading)) != rows[0].reading

id_orig = rows[0].identity
id_bad = int(id_orig)
dec_orig = format(rows[0].reading, 'f')
dec_bad = int(Decimal(float(rows[0].reading)))
missing_flag = int(csv_text.splitlines()[2].split(',')[1])
assert rows[1].reading is None and missing_flag == 0

OUT = R / 'public' / 'anim' / 'data-formats'
dims = {}


def scene_preserving_types_and_missingness():
    sc = Scene(bi('How careless imports silently change data',
                  '不严谨的导入如何悄悄改掉数据'), h=266)

    y_rows = [70, 132, 194]

    sc.text('hdr-L', 104, 24,
            bi('guessing types ✗', '靠猜测导入 ✗'),
            size=13, fill=GREY, weight=700, o=0)
    sc.text('hdr-R', 296, 24,
            bi('explicit rules ✓', '按协议读写 ✓'),
            size=13, fill=GREY, weight=700, o=0)

    sc.line('mid', 200, 16, 200, 224, stroke=DIM, width=1.2, dash='4 4', o=0)

    init_labels = [
        f'"{id_orig}"',
        dec_orig,
        bi('missing', '缺失'),
    ]

    for i, yr in enumerate(y_rows):
        sc.rect(f'box-L{i}', 18, yr - 16, 172, 32, rx=6,
                fill='#17243d', stroke=BLUE, sw=1.6, o=0)
        sc.text(f'txt-L{i}', 104, yr + 5, init_labels[i],
                size=13, fill=WHITE, weight=700, o=0)

        sc.rect(f'box-R{i}', 210, yr - 16, 172, 32, rx=6,
                fill='#17243d', stroke=BLUE, sw=1.6, o=0)
        sc.text(f'txt-R{i}', 296, yr + 5, init_labels[i],
                size=13, fill=WHITE, weight=700, o=0)

    sc.text('ver-L', 104, 246,
            bi('✗ meaning changed', '✗ 含义已变'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('ver-R', 296, 246,
            bi('✓ round-trip exact', '✓ 往返一致'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Start with identical original fields on both sides
    s1 = {'hdr-L': {'o': 1}, 'hdr-R': {'o': 1}, 'mid': {'o': 1}}
    for i in range(3):
        s1[f'box-L{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'txt-L{i}'] = {'o': 1}
        s1[f'box-R{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'txt-R{i}'] = {'o': 1}
    sc.change(bi('Start with three tricky values before export: a zero-padded ID, a long decimal and a missing reading.',
                 '导出前先看三项易错数据：带前导零的编号、长十进制读数和缺失值。'), s1)

    # Step 2: Row 0 - ID "0007" becomes 7 on the left, stays "0007" on the right
    s2 = {
        'box-L1': {'stroke': BLUE}, 'box-L2': {'stroke': BLUE},
        'box-R1': {'stroke': BLUE}, 'box-R2': {'stroke': BLUE},
        'box-L0': {'x': 68, 'width': 72, 'fill': '#281a24', 'stroke': YELLOW},
        'txt-L0': {'text': f'{id_bad}', 'fill': YELLOW},
        'box-R0': {'fill': '#15292e', 'stroke': YELLOW},
        'txt-R0': {'fill': YELLOW},
    }
    sc.change(bi(f'Guessing types turns text ID "{id_orig}" into number {id_bad}, dropping the leading zeros.',
                 f'靠猜测导入会把文本编号 "{id_orig}" 当成数字 {id_bad}，丢掉前导零。'), s2)

    # Step 3: Row 1 - Decimal rounds in float on the left, preserved as decimal text on the right
    s3 = {
        'box-L0': {'stroke': RED}, 'txt-L0': {'fill': RED},
        'box-R0': {'stroke': TEAL}, 'txt-R0': {'fill': TEAL},
        'box-L1': {'x': 26, 'width': 156, 'fill': '#281a24', 'stroke': YELLOW},
        'txt-L1': {'text': f'{dec_bad}', 'fill': YELLOW},
        'box-R1': {'fill': '#15292e', 'stroke': YELLOW},
        'txt-R1': {'fill': YELLOW},
    }
    sc.change(bi('Passing the large decimal through binary float rounds off its ending; decimal text keeps it.',
                 '把长十进制数转成二进制浮点会舍入尾数；存为十进制文本才能保住原值。'), s3)

    # Step 4: Row 2 - Missing collapses to 0 on the left, stays missing with explicit flag on the right
    s4 = {
        'box-L1': {'stroke': RED}, 'txt-L1': {'fill': RED},
        'box-R1': {'stroke': TEAL}, 'txt-R1': {'fill': TEAL},
        'box-L2': {'x': 68, 'width': 72, 'fill': '#281a24', 'stroke': YELLOW},
        'txt-L2': {'text': '0', 'fill': YELLOW},
        'box-R2': {'fill': '#15292e', 'stroke': YELLOW},
        'txt-R2': {'text': bi(f'missing (flag {missing_flag})', f'缺失（标记 {missing_flag}）'),
                   'fill': YELLOW},
    }
    sc.change(bi(f'Without a presence marker, a missing reading can turn into {missing_flag}; an explicit marker keeps it missing.',
                 f'没有存在标记时，缺失读数可能被当成 {missing_flag}；明确标记才能区分缺失与零。'), s4)

    # Step 5: Takeaway
    s5 = {
        'box-L2': {'stroke': RED}, 'txt-L2': {'fill': RED},
        'box-R2': {'stroke': TEAL}, 'txt-R2': {'fill': TEAL},
        'hdr-L': {'fill': RED}, 'hdr-R': {'fill': TEAL},
        'ver-L': {'o': 1}, 'ver-R': {'o': 1},
    }
    sc.change(bi('A file that opens without error can still lose meaning unless writer and reader share explicit type rules.',
                 '文件能正常打开不代表数据没变；读写双方约定明确的类型规则才能保住含义。'), s5)

    return sc


dims['preserving-types-and-missingness'] = scene_preserving_types_and_missingness().write(
    OUT, 'preserving-types-and-missingness')
print(json.dumps(dims))
