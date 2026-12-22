import json, sys

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

ns = article_ns('entity-linking')
d = ns['demo']()

# Extract scores dicts for each context
res_by_ctx = {r['context']: dict(r['scores']) for r in d['results']}
s_unk = res_by_ctx['unknown news']
s_met = res_by_ctx['toxic liquid metal']
s_msg = res_by_ctx['winged roman god']

# Also compute truncated candidate list for toxic liquid metal (metal removed)
descriptions = {"planet": "planet orbit sun space", "metal": "metal liquid element toxic",
                "messenger": "roman god winged messenger"}
model = ns['fit'](descriptions)
truncated = {"mercury": {"planet": 60, "messenger": 10}}
s_trunc = dict(ns['rank']("Mercury", "toxic liquid metal", truncated, model))

thresh = 0.35

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'entity-linking'
dims = {}


def scene_context_overrides_prior():
    sc = Scene(bi('How nearby words decide which Mercury it is',
                  '旁边的词怎样决定指哪个 Mercury'), h=290)

    # Top context banner
    sc.rect('hdr', 18, 10, 364, 30, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 30, bi('Mercury near: "unknown news"',
                                'Mercury 旁边的词："unknown news"'),
            size=13, fill=YELLOW, weight=700, o=0)

    # 3 horizontal candidate score bars (x0=114, max width 210 for score 1.0)
    x0 = 114.0
    scale = 220.0   # 0.85 -> 187 px (ends at 301, room for score text)
    ys = [74, 126, 178]
    bh = 30
    cands = [
        ('planet', bi('planet (60%)', '行星 (60%)'), BLUE),
        ('metal', bi('metal (30%)', '金属 (30%)'), TEAL),
        ('messenger', bi('god (10%)', '神 (10%)'), PURPLE),
    ]

    # Threshold vertical dashed line at 0.35
    tx = x0 + thresh * scale
    sc.line('th-ln', tx, 56, tx, 218, stroke=RED, width=1.6, dash='4 3', o=0)
    sc.text('th-t', tx, 52, bi('threshold 0.35', '阈值 0.35'), size=13, fill=RED, o=0)

    for (key, lbl, col), y in zip(cands, ys):
        val = s_unk[key]
        w = max(4.0, val * scale)
        sc.text(f'lbl-{key}', x0 - 10, y + 20, lbl, size=13, fill=WHITE, anchor='end', weight=700, o=0)
        sc.rect(f'bar-{key}', x0, y, w, bh, fill=col, rx=4, o=0)
        sc.text(f'val-{key}', x0 + w + 8, y + 20, f'{val:.2f}', size=13, fill=WHITE, anchor='start', weight=700, o=0)

    # Decision box at bottom
    sc.rect('dec-box', 18, 232, 364, 40, fill='#172136', stroke=RED, sw=1.4, rx=7, o=0)
    sc.text('dec-txt', 200, 257, bi('no choice (below 0.35)',
                                    '不选（最高分低于 0.35）'),
            size=13, fill=RED, weight=700, o=0)

    def set_scores(score_map, winner=None):
        ch = {}
        for key, _, col in cands:
            if key not in score_map:
                ch[f'bar-{key}'] = {'o': 0.15, 'width': 4.0, 'fill': DIM}
                ch[f'val-{key}'] = {'o': 1, 'x': x0 + 12, 'text': bi('missing', '已缺失'), 'fill': RED}
            else:
                v = score_map[key]
                w = max(4.0, v * scale)
                is_win = (key == winner)
                ch[f'bar-{key}'] = {'o': 1, 'width': w, 'fill': YELLOW if is_win else col}
                ch[f'val-{key}'] = {'o': 1, 'x': x0 + w + 8, 'text': f'{v:.2f}' + (' ✓' if is_win else ''),
                                    'fill': YELLOW if is_win else WHITE}
        return ch

    # Step 1: "unknown news" -> prior only, all below threshold -> abstain
    s1 = {'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1},
          'th-ln': {'o': 1}, 'th-t': {'o': 1},
          'dec-box': {'o': 1, 'stroke': YELLOW}, 'dec-txt': {'o': 1, 'fill': YELLOW}}
    for key, _, _ in cands:
        s1[f'lbl-{key}'] = {'o': 1}; s1[f'bar-{key}'] = {'o': 1}; s1[f'val-{key}'] = {'o': 1}
    sc.change(bi('Which “Mercury” is meant? A made-up table says usually the planet. “Unknown news” gives no clue, so it won’t choose.',
                 '“Mercury”指哪个？虚构的对照表说通常指行星（水星）。“unknown news”没给线索，系统不作选择。'), s1)

    # Step 2: "toxic liquid metal" -> metal surges to 0.78, overtaking planet!
    s2 = {'htxt': {'text': bi('Mercury near: "toxic liquid metal"', 'Mercury 旁边的词："toxic liquid metal"'), 'fill': YELLOW},
          'dec-box': {'stroke': YELLOW},
          'dec-txt': {'text': bi(f'linked: metal ({s_met["metal"]:.2f} ≥ 0.35) ✓', f'链接结果：金属（{s_met["metal"]:.2f} ≥ 0.35）✓'), 'fill': YELLOW}}
    s2.update(set_scores(s_met, winner='metal'))
    sc.change(bi('With “toxic liquid metal” nearby, the metal’s score jumps to 0.78 and passes the more common planet.',
                 '旁边出现“toxic liquid metal”（有毒液态金属）时，金属得分跳到 0.78，超过更常见的行星。'), s2)

    # Step 3: "winged roman god" -> messenger (only 10% prior!) surges to 0.75!
    s3 = {'htxt': {'text': bi('Mercury near: "winged roman god"', 'Mercury 旁边的词："winged roman god"'), 'fill': YELLOW},
          'dec-txt': {'text': bi(f'linked: god ({s_msg["messenger"]:.2f} ≥ 0.35) ✓', f'链接结果：神（{s_msg["messenger"]:.2f} ≥ 0.35）✓'), 'fill': YELLOW}}
    s3.update(set_scores(s_msg, winner='messenger'))
    sc.change(bi('With “winged roman god”, even the rarest meaning, the god, scores 0.75 and wins.',
                 '换成“winged roman god”（带翅膀的罗马神），最少见的含义“神”也得 0.75 胜出。'), s3)

    # Step 4: Remove metal from candidate list on "toxic liquid metal" -> abstains!
    s4 = {'htxt': {'text': bi('"toxic liquid metal", metal removed', '"toxic liquid metal"，名单里删掉金属'), 'fill': YELLOW},
          'dec-box': {'stroke': YELLOW},
          'dec-txt': {'text': bi(f'no choice (top {s_trunc["planet"]:.2f} < 0.35) ✗', f'不选（最高 {s_trunc["planet"]:.2f} < 0.35）✗'), 'fill': YELLOW}}
    s4.update(set_scores(s_trunc, winner=None))
    sc.change(bi('Take the metal off the list and the system cannot pick it. The others stay below 0.35, so it won’t choose.',
                 '把金属从候选名单里删掉，系统就选不到它。其余都低于 0.35，只能不选。'), s4)

    # Step 5: Takeaway
    sc.change(bi('Nearby words can beat the usual meaning. But the system only picks from its list, and holds back on weak clues.',
                 '上下文词语能胜过最常见的含义。但系统只能从名单里挑，线索太弱时就不选。'), {
        'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE},
        'dec-box': {'stroke': RED}, 'dec-txt': {'fill': RED},
    })

    return sc


dims['context-overrides-prior'] = scene_context_overrides_prior().write(OUT, 'context-overrides-prior')
print(json.dumps(dims))
