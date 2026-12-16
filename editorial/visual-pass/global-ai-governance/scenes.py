import json, sys
from datetime import date
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('global-ai-governance')
INSTRUMENTS = ns['INSTRUMENTS']
count_fn = ns['count']

by_bind = count_fn('binding')
n_no = int(by_bind['no'])
n_ns = int(by_bind['not stated'])
n_yes = int(by_bind['yes'])
n_tot = len(INSTRUMENTS)
n_intl = len(ns['intl'])
n_intl_yes = len(ns['intl_binding'])

d_base = date(2019, 1, 1)


def yr_pos(dt):
    return 2019.0 + (dt - d_base).days / 365.25


by_key = {r['key']: r for r in INSTRUMENTS}

OUT = R / 'public' / 'anim' / 'global-ai-governance'
dims = {}


def scene_governance_timeline_and_force():
    sc = Scene(bi('Nine AI governance texts: do they bind?',
                  '九份 AI 治理文本：有约束力吗'), h=252)

    ax = Axes(sc, 'ax', x=116, y=22, w=264, h=164,
              xlim=(2019.0, 2026.0), ylim=(0.3, 3.7),
              xticks=[2019, 2021, 2023, 2025], yticks=[],
              xlabel=bi('date of each text (true spacing)', '各文本的日期（按真实间距）'),
              shown=False)

    lane_y = {'no': 1.0, 'not stated': 2.0, 'yes': 3.0}

    # Subtle horizontal lane guides and left lane labels
    for key_b, lnum, lab, col in (
        ('yes', 3.0, bi(f'binding ({n_yes})', f'有约束力 ({n_yes})'), TEAL),
        ('not stated', 2.0, bi(f'does not say ({n_ns})', f'没说明 ({n_ns})'), BLUE),
        ('no', 1.0, bi(f'voluntary ({n_no})', f'自称自愿 ({n_no})'), WHITE),
    ):
        py = ax.Y(lnum)
        sc.line(f'gl-{lnum:.0f}', ax.X(2019.0), py, ax.X(2026.0), py,
                color=DIM, sw=1.1, dash='3 3', o=0)
        sc.text(f'lh-{lnum:.0f}', 108, py + 4, lab,
                size=13, color=col, anchor='end', weight=700, o=0)

    # Compute exact stage coordinates for all 9 instruments (small vertical offset for G7-GP vs Bletchley 2 days apart)
    pos = {}
    for r in INSTRUMENTS:
        k = r['key']
        px = ax.X(yr_pos(r['when']))
        ly = lane_y[r['binding']]
        if k == 'G7-GP':
            ly += 0.14
        elif k == 'BLETCHLEY':
            ly -= 0.14
        pos[k] = (px, ax.Y(ly))

    # Curved citation arcs for explicit r['cites'] links
    arc_ids = []
    for r in INSTRUMENTS:
        dst = r['key']
        for src in r['cites']:
            x1, y1 = pos[src]
            x2, y2 = pos[dst]
            mx = round((x1 + x2) / 2.0, 2)
            my = round(min(y1, y2) - 18.0, 2)
            aid = f'arc-{len(arc_ids)}'
            d_str = f'M {round(x1, 2)},{round(y1, 2)} Q {mx},{my} {round(x2, 2)},{round(y2, 2)}'
            sc.path(aid, d_str, stroke=PURPLE, width=1.8, fill='none', o=0)
            arc_ids.append(aid)

    # Instrument dots (domestic CN-GENAI drawn as hollow ring; international texts as filled circles)
    grp_ids = {'no': [], 'not stated': [], 'yes': []}
    for r in INSTRUMENTS:
        k = r['key']
        px, py = pos[k]
        did = 'd-' + k.lower().replace('/', '-')
        b = r['binding']
        col = TEAL if b == 'yes' else (BLUE if b == 'not stated' else WHITE)
        if r['level'] == 'domestic':
            sc.circle(did, px, py, 5.4, fill=BG, stroke=col, sw=2.2, o=0)
        else:
            sc.circle(did, px, py, 4.8, fill=col, o=0)
        grp_ids[b].append((did, r['level'] == 'domestic'))

    # Clean non-overlapping callouts on well-separated anchor texts
    ox, oy = pos['OECD-REC']
    ux, uy = pos['UNESCO-REC']
    cx, cy = pos['CN-GENAI']
    ex, ey = pos['COE-CONV']

    sc.text('tag-oecd', ox, oy + 21,
            bi('OECD', '经合组织'), size=13, color=GREY, anchor='start', weight=600, o=0)
    sc.text('tag-unesco', ux, uy + 21,
            bi('UNESCO', '教科文组织'), size=13, color=GREY, anchor='middle', weight=600, o=0)
    sc.text('tag-cn', cx - 8, cy - 10,
            bi('China (domestic)', '中国办法（国内）'), size=13, color=TEAL, anchor='end', weight=600, o=0)
    sc.text('tag-coe', ex + 6, ey + 22,
            bi('Council of Europe', '欧洲委员会'), size=13, color=TEAL, anchor='end', weight=700, o=0)

    # Step 1: Bottom lane — 3 voluntary / non-binding international texts
    s1 = ax.show(1)
    s1.update({
        'gl-1': {'o': 1},
        'lh-1': {'o': 1, 'fill': YELLOW},
        'tag-oecd': {'o': 1, 'fill': YELLOW},
        'tag-unesco': {'o': 1, 'fill': YELLOW},
    })
    for did, _ in grp_ids['no']:
        s1[did] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Of nine texts, {n_no} international ones say they are voluntary or not legally binding (2019, 2021, 2023).',
                 f'九份文本中，有 {n_no} 份国际文本自己说是自愿的或没有法律约束力（2019、2021、2023）。'), s1)

    # Step 2: Middle lane — 4 international texts that do not state legal force
    s2 = {
        'lh-1': {'fill': WHITE},
        'tag-oecd': {'fill': GREY}, 'tag-unesco': {'fill': GREY},
        'gl-2': {'o': 1},
        'lh-2': {'o': 1, 'fill': YELLOW},
    }
    for did, _ in grp_ids['no']:
        s2[did] = {'fill': WHITE}
    for did, _ in grp_ids['not stated']:
        s2[did] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'{n_ns} more international texts (late 2023 to August 2025) do not say whether they bind. Saying nothing is not the same as "not binding".',
                 f'另有 {n_ns} 份国际文本（2023 年末到 2025 年 8 月）没说自己有没有约束力。没说明，不等于“没有约束力”。'), s2)

    # Step 3: Top lane — 2 texts coded binding (1 domestic rule, 1 CoE treaty per UK page)
    s3 = {
        'lh-2': {'fill': BLUE},
        'gl-3': {'o': 1},
        'lh-3': {'o': 1, 'fill': YELLOW},
        'tag-cn': {'o': 1, 'fill': YELLOW},
        'tag-coe': {'o': 1, 'fill': YELLOW},
    }
    for did, _ in grp_ids['not stated']:
        s3[did] = {'fill': BLUE}
    for did, is_dom in grp_ids['yes']:
        s3[did] = {'o': 1, 'stroke': YELLOW} if is_dom else {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Only {n_yes} texts here count as binding: China\'s 2023 domestic rules, and the 2024 Council of Europe treaty according to a UK government page.',
                 f'这里只有 {n_yes} 份算有约束力：2023 年中国的国内暂行办法，以及据英国政府页面所说的 2024 年欧洲委员会公约。'), s3)

    # Step 4: Explicit layering arcs (OECD -> G7; UNESCO -> UN 78/265 -> UN 79/325)
    s4 = {'lh-3': {'fill': TEAL}, 'tag-cn': {'fill': TEAL}, 'tag-coe': {'fill': TEAL}}
    for did, is_dom in grp_ids['yes']:
        s4[did] = {'stroke': TEAL} if is_dom else {'fill': TEAL}
    for aid in arc_ids:
        s4[aid] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Four texts point back: both G7 texts build on the OECD, UN 78/265 notes UNESCO, UN 79/325 recalls 78/265.',
                 '四处指向更早的文本：两份 G7 文件以 OECD 为基础，联大 78/265 提到教科文组织，79/325 回顾 78/265。'), s4)

    # Step 5: Takeaway frame
    s5 = {aid: {'stroke': PURPLE} for aid in arc_ids}
    sc.change(bi(f'Of the {n_intl} international texts, only {n_intl_yes} is described as binding (by a UK government page), and {n_ns} do not say.',
                 f'{n_intl} 份国际文本里，只有 {n_intl_yes} 份被英国政府页面说成有约束力，另有 {n_ns} 份没说明。'), s5)

    return sc


dims['governance-timeline-and-force'] = scene_governance_timeline_and_force().write(
    OUT, 'governance-timeline-and-force'
)
print(json.dumps(dims))
