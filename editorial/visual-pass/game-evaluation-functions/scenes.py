import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('game-evaluation-functions')
choose = ns['choose']
evaluate = ns['evaluate']
exact = ns['exact']

act1, sc1 = choose(4, 1, 1, evaluate)   # 2, {1: -9/16, 2: 5/12}
act2, sc2 = choose(4, 1, 2, evaluate)   # 1, {1: -5/12, 2: -1}
act3, sc3 = choose(4, 1, 3, evaluate)   # 1, {1: 1, 2: -1}

s1_t1, s1_t2 = sc1[1], sc1[2]           # Fraction(-9, 16), Fraction(5, 12)
s2_t1, s2_t2 = sc2[1], sc2[2]           # Fraction(-5, 12), Fraction(-1, 1)
s3_t1, s3_t2 = sc3[1], sc3[2]           # Fraction(1, 1), Fraction(-1, 1)

OUT = R / 'public' / 'anim' / 'game-evaluation-functions'
dims = {}


def scene_score_sign_vs_move_ranking():
    sc = Scene(bi('Winning moves from an imperfect score',
                  '估值不准，为何仍可能选对走法'), h=304)

    # Top stones + search depth badge
    for i in range(4):
        sc.circle(f'st-{i}', 32 + i * 24, 32, 7.5, fill=BLUE, o=0)
    sc.text('st-lbl', 132, 37, bi('4 stones', '4 颗石子'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    sc.rect('dep-b', 252, 16, 134, 32, fill='#172136', stroke=BLUE, sw=1.5, rx=7, o=0)
    sc.text('dep-t', 319, 16 + 16 + 5,
            bi('true outcome', '真实胜负'),
            size=13, color=BLUE, weight=700, o=0)

    # Horizontal score scale [-1, +1] centered at x0 = 240, unit = 124 px
    x0, u = 240.0, 124.0
    def X(v):
        return x0 + float(v) * u

    y1, y2, ya = 114, 174, 208

    # Guides and axis
    sc.line('z-line', X(0), 78, X(0), ya, color=DIM, width=1.5, dash='3 3', o=0)
    sc.line('tr-1', X(-1), y1, X(1), y1, color=DIM, width=1.6, o=0)
    sc.line('tr-2', X(-1), y2, X(1), y2, color=DIM, width=1.6, o=0)
    sc.line('ax-l', X(-1), ya, X(1), ya, color=GREY, width=1.5, o=0)
    sc.text('tk-m1', X(-1), ya + 18, bi('−1 loss', '−1 负'), size=13, color=GREY, o=0)
    sc.text('tk-0', X(0), ya + 18, '0', size=13, color=GREY, o=0)
    sc.text('tk-p1', X(1), ya + 18, bi('+1 win', '+1 胜'), size=13, color=GREY, o=0)

    # Move row labels on the left
    sc.text('row-1', 96, y1 + 5, bi('take 1', '取 1 颗'),
            size=13, color=WHITE, weight=700, anchor='end', o=0)
    sc.text('row-2', 96, y2 + 5, bi('take 2', '取 2 颗'),
            size=13, color=WHITE, weight=700, anchor='end', o=0)

    # Moving score bars from 0 and dots on each track
    sc.circle('p-1', X(s3_t1), y1, 6.0, fill=TEAL, o=0)
    sc.text('v-1', X(s3_t1) - 10, y1 - 16, f'✓ +{s3_t1}',
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    sc.circle('p-2', X(s3_t2), y2, 6.0, fill=RED, o=0)
    sc.text('v-2', X(s3_t2) + 10, y2 - 16, f'✕ {s3_t2}',
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 252, 372, 36, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bar-txt', 200, 252 + 18 + 5,
            bi('Right order beats exact score; shallow cuts mislead',
               '排对顺序即可选对走法，但过浅截断仍可能误判'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: 4-stone setup and true outcomes (+1 for take 1, -1 for take 2)
    s1 = {
        'st-lbl': {'o': 1}, 'dep-b': {'o': 1}, 'dep-t': {'o': 1},
        'z-line': {'o': 1}, 'tr-1': {'o': 1}, 'tr-2': {'o': 1}, 'ax-l': {'o': 1},
        'tk-m1': {'o': 1}, 'tk-0': {'o': 1}, 'tk-p1': {'o': 1},
        'row-1': {'o': 1}, 'row-2': {'o': 1},
        'p-1': {'o': 1, 'fill': YELLOW}, 'v-1': {'o': 1, 'fill': YELLOW},
        'p-2': {'o': 1, 'fill': YELLOW}, 'v-2': {'o': 1, 'fill': YELLOW},
    }
    for i in range(4):
        s1[f'st-{i}'] = {'o': 1}
    sc.change(bi('Four stones sit on the table: whoever takes the last stone wins. Taking 1 wins (+1), while taking 2 loses (−1).',
                 '桌上有四颗石子，拿走最后一颗获胜：取 1 必胜（+1），取 2 必败（−1）。'), s1)

    # Step 2: Depth 1 rough heuristic picks take 2 (+5/12 > -9/16) -> blunder!
    sc.change(bi(f'Looking one step ahead uses a rough guess: take 2 scores +{s1_t2} above take 1 at {s1_t1}, choosing a losing move.',
                 f'只看一步时依赖粗略估值：取 2 得 +{s1_t2}，高于取 1 的 {s1_t1}，结果选错输棋。'), {
        'dep-b': {'stroke': YELLOW},
        'dep-t': {'fill': YELLOW, 'text': bi('look 1 step', '往前看 1 步')},
        'p-1': {'cx': X(s1_t1), 'fill': BLUE},
        'v-1': {'x': X(s1_t1), 'anchor': 'middle', 'text': f'{s1_t1}', 'fill': BLUE},
        'p-2': {'cx': X(s1_t2), 'fill': YELLOW},
        'v-2': {'x': X(s1_t2) + 8, 'anchor': 'middle',
                'text': bi(f'✕ pick +{s1_t2}', f'✕ 误选 +{s1_t2}'), 'fill': YELLOW},
    })

    # Step 3: Depth 2 exposes opponent's immediate win after take 2 -> drops to -1
    sc.change(bi(f'Look two steps ahead: after take 2, the opponent grabs both remaining stones, dropping take 2 to exact loss {s2_t2}.',
                 f'往前看两步：取 2 后对手直接拿光剩余石子获胜，取 2 跌回精确败局 {s2_t2}。'), {
        'dep-b': {'stroke': YELLOW},
        'dep-t': {'fill': YELLOW, 'text': bi('look 2 steps', '往前看 2 步')},
        'p-2': {'cx': X(s2_t2), 'fill': YELLOW},
        'v-2': {'x': X(s2_t2) + 10, 'anchor': 'start', 'text': f'✕ {s2_t2}', 'fill': YELLOW},
    })

    # Step 4: Depth 2 ranks take 1 (-5/12) above take 2 (-1), choosing right despite negative sign
    sc.change(bi(f'At two steps, take 1 is still guessed negative ({s2_t1}), yet that beats {s2_t2}, so search now picks the winning move.',
                 f'看两步时，取 1 虽仍被估成负数（{s2_t1}），但高于 {s2_t2}，因此能选对必胜走法。'), {
        'dep-b': {'stroke': BLUE}, 'dep-t': {'fill': BLUE},
        'p-2': {'fill': RED}, 'v-2': {'fill': RED},
        'p-1': {'cx': X(s2_t1), 'fill': YELLOW},
        'v-1': {'x': X(s2_t1) - 6, 'anchor': 'middle', 'text': f'✓ {s2_t1}', 'fill': YELLOW},
    })

    # Step 5: Depth 3 resolves the full 4-stone game to +1 (with the article's caveat on larger piles)
    sc.change(bi(f'Looking three steps ahead reaches the end and confirms +{s3_t1}, though deeper cutoffs can still mislead on larger piles.',
                 f'看三步能算到终局并确认 +{s3_t1}；但在更大的石子堆上，仅加深截断仍可能遇到新的误判。'), {
        'dep-b': {'stroke': YELLOW},
        'dep-t': {'fill': YELLOW, 'text': bi('look 3 steps', '往前看 3 步')},
        'p-1': {'cx': X(s3_t1), 'fill': YELLOW},
        'v-1': {'x': X(s3_t1) - 10, 'anchor': 'end', 'text': f'✓ +{s3_t1}', 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('An approximate score only needs to rank the better move higher, yet stopping right before a reply can flip the choice.',
                 '近似估值只要排对动作先后就能选对，但停在对手关键应对前仍可能翻转选择。'), {
        'dep-b': {'stroke': BLUE}, 'dep-t': {'fill': BLUE},
        'p-1': {'fill': TEAL}, 'v-1': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims['score-sign-vs-move-ranking'] = scene_score_sign_vs_move_ranking().write(
    OUT, 'score-sign-vs-move-ranking')
print(json.dumps(dims))
