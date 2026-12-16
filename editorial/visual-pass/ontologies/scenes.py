import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ontologies')
V, D = ns['V'], ns['D']
TRIPLES = ns['TRIPLES']
result = ns['result']
works = ns['works']
makers = ns['makers']
missing_explicit = ns['missing_explicit']

miss = missing_explicit(works, V + 'createdBy', TRIPLES)
n_works = len(works)
n_makers = len(makers)
n_miss = len(miss)
assert (D + 'ada', V + 'Person') in result['types']
assert (n_works, n_makers, n_miss) == (2, 1, 2)

OUT = R / 'public' / 'anim' / 'ontologies'


def scene_ontology_inference_vs_record_check():
    sc = Scene(bi('Inferring facts vs. checking raw fields',
                  '本体关系推理与原始记录字段检查'), h=268)

    # Arrows (drawn before boxes and texts)
    sc.arrow('e-pb', 112, 48, 288, 48, stroke=BLUE, width=2.0, o=0)
    sc.arrow('e-cb', 112, 64, 288, 64, stroke=TEAL, width=2.2, dash='4 3', o=0)
    sc.arrow('e-w7t', 68, 74, 68, 96, stroke=TEAL, width=1.8, dash='3 3', o=0)
    sc.arrow('e-adt', 332, 74, 332, 96, stroke=TEAL, width=1.8, dash='3 3', o=0)
    sc.arrow('e-w9t', 112, 163, 140, 163, stroke=TEAL, width=1.8, o=0)

    # Boxes (all rects before texts)
    sc.rect('b-w7', 24, 42, 88, 32, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-ada', 288, 42, 88, 32, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    sc.rect('b-w7c', 20, 96, 96, 28, fill='#172136', stroke=TEAL, sw=1.8, rx=6, o=0)
    sc.rect('b-adc', 284, 96, 96, 28, fill='#172136', stroke=TEAL, sw=1.8, rx=6, o=0)

    sc.rect('b-w9', 24, 148, 88, 30, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-w9c', 140, 148, 120, 30, fill='#172136', stroke=TEAL, sw=1.8, rx=6, o=0)
    sc.rect('b-raw', 272, 148, 108, 30, fill='#2a1a22', stroke=RED, sw=1.8, rx=6, o=0)

    sc.rect('bar', 20, 212, 360, 34, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Texts
    sc.text('t-w7', 68, 63, bi('work 7', '作品 7'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-ada', 332, 63, bi('Ada', '画家 Ada'), size=13, fill=WHITE, weight=700, o=0)

    sc.text('t-pb', 200, 38, bi('paintedBy', '绘制者'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('t-cb', 200, 84, bi('createdBy ✓', '创作者 ✓'), size=13, fill=TEAL, weight=700, o=0)

    sc.text('t-w7c', 68, 115, bi('Work ✓', '作品 ✓'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-adc', 332, 115, bi('Person ✓', '人物 ✓'), size=13, fill=TEAL, weight=700, o=0)

    sc.text('t-w9', 68, 168, bi('work 9', '作品 9'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-w9c', 200, 168, bi('→ Work ✓', '→ 作品 ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-raw', 326, 168, bi(f'raw: {n_miss}/{n_works} miss ✗', f'原表缺项: {n_miss}/{n_works} ✗'),
            size=13, fill=RED, weight=700, o=0)

    sc.text('bar-txt', 200, 234,
            bi(f'Inferred: {n_works} works, {n_makers} creator | Raw miss: {n_miss}',
               f'本体推出 {n_works} 件作品、{n_makers} 条创作 ｜ 原表缺字段: {n_miss}'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Raw asserted data from the two merged files
    sc.change(bi('In a hypothetical gallery, two merged records state only that work 7 was painted by Ada, and work 9 is a Painting with no listed creator.',
                 '假想画廊合并后的两条记录只写了：作品 7 由 Ada 绘制，作品 9 是绘画且未登记创作者。'), {
        'b-w7': {'o': 1, 'stroke': YELLOW}, 't-w7': {'o': 1, 'fill': YELLOW},
        'b-ada': {'o': 1, 'stroke': YELLOW}, 't-ada': {'o': 1, 'fill': YELLOW},
        'e-pb': {'o': 1, 'stroke': YELLOW}, 't-pb': {'o': 1, 'fill': YELLOW},
        'b-w9': {'o': 1, 'stroke': YELLOW}, 't-w9': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Subproperty paintedBy <= createdBy infers createdBy link
    sc.change(bi('Because painting is a subproperty of creating, the ontology infers a creator link from work 7 to Ada.',
                 '本体规定“绘制”是“创作”的子属性，由此自动推出作品 7 的创作者是 Ada。'), {
        'b-w7': {'stroke': BLUE}, 't-w7': {'fill': WHITE},
        'b-ada': {'stroke': BLUE}, 't-ada': {'fill': WHITE},
        'b-w9': {'stroke': BLUE}, 't-w9': {'fill': WHITE},
        'e-pb': {'stroke': BLUE}, 't-pb': {'fill': BLUE},
        'e-cb': {'o': 1, 'stroke': YELLOW}, 't-cb': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Domain, range, and subclass inheritance classify work 7 & 9 as Works and Ada as Person
    sc.change(bi(f'Property domains, ranges, and subclasses classify both items as {n_works} works and classify Ada as a Person.',
                 f'借助属性定义域、值域与子类继承，两件藏品都归入 {n_works} 件作品，Ada 也归入人物。'), {
        'e-cb': {'stroke': TEAL}, 't-cb': {'fill': TEAL},
        'e-w7t': {'o': 1, 'stroke': YELLOW},
        'b-w7c': {'o': 1, 'stroke': YELLOW}, 't-w7c': {'o': 1, 'fill': YELLOW},
        'e-adt': {'o': 1, 'stroke': YELLOW},
        'b-adc': {'o': 1, 'stroke': YELLOW}, 't-adc': {'o': 1, 'fill': YELLOW},
        'e-w9t': {'o': 1, 'stroke': YELLOW},
        'b-w9c': {'o': 1, 'stroke': YELLOW}, 't-w9c': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Separate raw record check flags both work 7 and work 9 as missing explicit createdBy
    sc.change(bi(f'A raw form check asks a separate question: {n_miss} of {n_works} original records lack an explicit creator field.',
                 f'针对原始记录的字段检查则问另一件事：{n_works} 条原记录中有 {n_miss} 条缺少显式创作者字段。'), {
        'e-w7t': {'stroke': TEAL}, 'b-w7c': {'stroke': TEAL}, 't-w7c': {'fill': TEAL},
        'e-adt': {'stroke': TEAL}, 'b-adc': {'stroke': TEAL}, 't-adc': {'fill': TEAL},
        'e-w9t': {'stroke': TEAL}, 'b-w9c': {'stroke': TEAL}, 't-w9c': {'fill': TEAL},
        'b-raw': {'o': 1, 'stroke': YELLOW}, 't-raw': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('An ontology makes shared meanings explicit to infer answers; validating raw record fields is a separate policy.',
                 '本体把类别与关系约定写清楚以推导答案；检查原始记录字段是否齐全则是另一套策略。'), {
        'b-raw': {'stroke': RED}, 't-raw': {'fill': RED},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims = {'ontology-inference-vs-record-check': scene_ontology_inference_vs_record_check().write(OUT, 'ontology-inference-vs-record-check')}
print(json.dumps(dims))
