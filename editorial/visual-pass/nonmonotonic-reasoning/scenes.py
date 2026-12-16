import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('nonmonotonic-reasoning')
atoms = ns['atoms']
archive = ns['archive']
stable_models = ns['stable_models']

res_before = stable_models(atoms, archive, query='release')
res_after = stable_models(atoms, archive + (('hold', (), ()),), query='release')

assert res_before['models'] == (('record', 'indexed', 'release'),)
assert res_before['query']['skeptical'] is True
assert res_after['models'] == (('record', 'indexed', 'hold'),)
assert res_after['query']['credulous'] is False

n_cands = res_before['candidates']
n_before = len(res_before['models'][0])
n_after = len(res_after['models'][0])
assert (n_cands, n_before, n_after) == (32, 3, 3)

OUT = R / 'public' / 'anim' / 'nonmonotonic-reasoning'


def scene_archive_hold_retracts_release():
    sc = Scene(bi('How a new fact withdraws an old conclusion',
                  '新增一条事实如何让旧结论退场'), h=266)

    # Pipeline arrows and gate stems (drawn before boxes and texts)
    sc.arrow('e-ri', 106, 110, 158, 110, stroke=GREY, width=2.2, o=0)
    sc.arrow('e-ir', 242, 110, 294, 110, stroke=GREY, width=2.2, o=0)
    sc.line('g-blk', 132, 54, 132, 102, stroke=TEAL, width=1.6, dash='3 3', o=0)
    sc.line('g-hld', 268, 54, 268, 102, stroke=TEAL, width=1.6, dash='3 3', o=0)

    # Boxes (all rects before texts)
    sc.rect('b-blk', 86, 26, 92, 28, fill='#172136', stroke=TEAL, sw=1.7, rx=6, o=0)
    sc.rect('b-hld', 222, 26, 92, 28, fill='#172136', stroke=TEAL, sw=1.7, rx=6, o=0)

    sc.rect('b-rec', 22, 94, 84, 32, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-idx', 158, 94, 84, 32, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-rel', 294, 94, 84, 32, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    sc.rect('m-box', 20, 156, 360, 32, fill='#172136', stroke=DIM, sw=1.6, rx=7, o=0)
    sc.rect('bar', 20, 206, 360, 34, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Texts
    sc.text('t-blk', 132, 45, bi('no block ✓', '无封锁 ✓'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-hld', 268, 45, bi('no hold ✓', '无暂停 ✓'), size=13, fill=TEAL, weight=700, o=0)

    sc.text('t-rec', 64, 115, bi('record ✓', '记录 ✓'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-idx', 200, 115, bi('indexed', '已索引'), size=13, fill=GREY, weight=700, o=0)
    sc.text('t-rel', 336, 115, bi('release', '可发布'), size=13, fill=GREY, weight=700, o=0)

    sc.text('m-txt', 200, 177,
            bi('Stable model: {record, indexed, release}',
               '稳定模型：{记录，已索引，可发布}'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('bar-txt', 200, 228,
            bi('1 added fact retires release while old rules stay ✓',
               '仅新增 1 条事实便撤回旧结论，原有规则无需删除 ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Fact record + two default-negation gates (neither blocked nor hold present)
    sc.change(bi('A made-up archive has one fact: a record arrived. Two rules: index it unless it is blocked; release it unless it is on hold.',
                 '一个虚构的档案库里有一条事实：收到一份记录。有两条规则：没被封锁就索引；没被暂停就发布。'), {
        'b-rec': {'o': 1, 'stroke': YELLOW}, 't-rec': {'o': 1, 'fill': YELLOW},
        'b-idx': {'o': 1}, 't-idx': {'o': 1},
        'b-rel': {'o': 1}, 't-rel': {'o': 1},
        'e-ri': {'o': 1}, 'e-ir': {'o': 1},
        'b-blk': {'o': 1, 'stroke': YELLOW}, 't-blk': {'o': 1, 'fill': YELLOW}, 'g-blk': {'o': 1},
        'b-hld': {'o': 1, 'stroke': YELLOW}, 't-hld': {'o': 1, 'fill': YELLOW}, 'g-hld': {'o': 1},
    })

    # Step 2: Both absence checks hold -> indexed and release derived in the unique stable model
    sc.change(bi(f'Nothing says blocked or on hold, so both rules apply. The archive concludes {n_before} things, including release.',
                 f'没有任何封锁或暂停的信息，两条规则都生效，档案库得出 {n_before} 个结论，包括“可发布”。'), {
        'b-rec': {'stroke': TEAL}, 't-rec': {'fill': TEAL},
        'b-blk': {'stroke': TEAL}, 't-blk': {'fill': TEAL},
        'b-hld': {'stroke': TEAL}, 't-hld': {'fill': TEAL},
        'e-ri': {'stroke': YELLOW}, 'e-ir': {'stroke': YELLOW},
        'b-idx': {'stroke': YELLOW}, 't-idx': {'text': bi('indexed ✓', '已索引 ✓'), 'fill': YELLOW},
        'b-rel': {'stroke': YELLOW}, 't-rel': {'text': bi('release ✓', '可发布 ✓'), 'fill': YELLOW},
        'm-box': {'o': 1, 'stroke': YELLOW}, 'm-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Add fact hold -> gate 2 drops down to block not hold
    sc.change(bi('Now add one new fact: hold. Nothing is erased and no rule is changed.',
                 '现在只新增一条事实：暂停。什么都没删，规则也没改。'), {
        'e-ri': {'stroke': TEAL},
        'b-idx': {'stroke': TEAL}, 't-idx': {'fill': TEAL},
        'b-rel': {'stroke': BLUE}, 't-rel': {'fill': WHITE},
        'm-box': {'stroke': DIM}, 'm-txt': {'fill': GREY},
        'b-hld': {'y': 42, 'fill': '#2a1a22', 'stroke': YELLOW},
        't-hld': {'y': 61, 'text': bi('+ hold ✓', '+ 暂停 ✓'), 'fill': YELLOW},
        'g-hld': {'y1': 70, 'y2': 108, 'stroke': YELLOW, 'width': 2.4, 'dash': ''},
    })

    # Step 4: Reduct drops release rule -> release is withdrawn while record and indexed remain
    sc.change(bi('The release rule only works when there is no hold, so it stops applying. Record and indexed stay, and release is withdrawn.',
                 '发布规则只在没有暂停时才生效，所以现在不再适用：记录和已索引保留，“可发布”被撤回。'), {
        'b-hld': {'stroke': RED}, 't-hld': {'fill': RED},
        'g-hld': {'stroke': RED},
        'e-ir': {'stroke': RED, 'dash': '3 3'},
        'b-rel': {'fill': '#2a1a22', 'stroke': YELLOW, 'dash': '4 3'},
        't-rel': {'text': bi('release ✗', '撤回发布 ✗'), 'fill': YELLOW},
        'm-box': {'stroke': YELLOW},
        'm-txt': {'text': bi('New stable model: {record, indexed, hold}',
                             '新稳定模型：{记录，已索引，暂停}'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'In this small example, adding a fact withdrew an old conclusion, because a rule depended on something being absent.',
                 f'在这个小例子里，新增一条事实就撤回了旧结论，因为有条规则依赖于某件事“不存在”。'), {
        'b-rel': {'stroke': RED}, 't-rel': {'fill': RED},
        'm-box': {'stroke': TEAL}, 'm-txt': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims = {'archive-hold-retracts-release': scene_archive_hold_retracts_release().write(OUT, 'archive-hold-retracts-release')}
print(json.dumps(dims))
