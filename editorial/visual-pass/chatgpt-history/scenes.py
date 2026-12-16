import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Worked 20-prompt evaluation worksheet from the article
n_prompts = 20
n_pref = 14
n_fact = 12
pct_pref = int(round(100 * n_pref / n_prompts))   # 70%
pct_fact = int(round(100 * n_fact / n_prompts))   # 60%
assert (pct_pref, pct_fact) == (70, 60)

OUT = R / 'public' / 'anim' / 'chatgpt-history'
dims = {}


def scene_preference_vs_factual_score():
    sc = Scene(bi('Preferred replies vs factually right replies',
                  '更受偏好的回答不等于事实正确'), h=254)

    bx, bw, bh = 28, 232, 28
    w_pref = round(bw * n_pref / n_prompts, 2)
    w_fact = round(bw * n_fact / n_prompts, 2)

    # Track 1: Panel preference (14 / 20 = 70%)
    y1 = 44
    sc.text('p-head', bx, y1 - 8, bi(f'panel preference ({n_prompts} prompts)', f'评审偏好（共 {n_prompts} 题）'),
            size=13, color=GREY, anchor='start', weight=600, o=0)
    sc.rect('p-bg', bx, y1, bw, bh, fill='#172136', stroke=DIM, sw=1.4, rx=5, o=0)
    sc.rect('p-bar', bx, y1, 3, bh, fill=BLUE, rx=5, o=0)
    sc.text('p-val', bx + bw + 10, y1 + 19, f'{n_pref}/{n_prompts} ({pct_pref}%)',
            size=14, color=BLUE, anchor='start', weight=700, o=0)

    # Track 2: Factual correctness against answer key (12 / 20 = 60%)
    y2 = 116
    sc.text('f-head', bx, y2 - 8, bi('factual answer key', '独立答案表核对'),
            size=13, color=GREY, anchor='start', weight=600, o=0)
    sc.rect('f-bg', bx, y2, bw, bh, fill='#172136', stroke=DIM, sw=1.4, rx=5, o=0)
    sc.rect('f-bar', bx, y2, 3, bh, fill=TEAL, rx=5, o=0)
    sc.text('f-val', bx + bw + 10, y2 + 19, f'{n_fact}/{n_prompts} ({pct_fact}%)',
            size=14, color=TEAL, anchor='start', weight=700, o=0)

    # Multi-turn follow-up check at bottom
    sc.rect('turn-box', 28, 178, 344, 48, fill='#172136', stroke=RED, sw=1.5, rx=7, o=0)
    sc.text('turn-t1', W / 2, 198,
            bi('follow-up: "make it shorter" ✓', '追问：“改短一点” 已按指令缩短 ✓'),
            size=13, color=WHITE, weight=600, o=0)
    sc.text('turn-t2', W / 2, 217,
            bi('false claim can still stay intact ✗', '原本错误的事实说法仍可能保留 ✗'),
            size=13, color=RED, weight=700, o=0)

    # Step 1: 20-prompt evaluation worksheet
    sc.step(bi(f'Invented worksheet: a new assistant answers {n_prompts} prompts. We score which answers people prefer and which are factually right, separately.',
               f'虚构的评测表：一个新助手回答 {n_prompts} 道题。我们分开计分：评审更喜欢哪些回答，哪些回答在事实上是对的。'),
            p__head={'o': 1, 'fill': YELLOW}, p__bg={'o': 1, 'stroke': YELLOW},
            f__head={'o': 1, 'fill': YELLOW}, f__bg={'o': 1, 'stroke': YELLOW})

    # Step 2: 14 / 20 preferred (70%)
    sc.step(bi(f'A panel prefers the new assistant\'s answer over a comparison answer on {n_pref} of {n_prompts} prompts: {pct_pref}% on this small sample.',
               f'评审小组在 {n_prompts} 题中有 {n_pref} 题更喜欢新助手的回答，而不是对照回答。这个小样本上是 {pct_pref}%。'),
            p__head={'fill': GREY}, p__bg={'stroke': DIM},
            f__head={'fill': GREY}, f__bg={'stroke': DIM},
            p__bar={'o': 1, 'width': w_pref, 'fill': YELLOW},
            p__val={'o': 1, 'fill': YELLOW})

    # Step 3: 12 / 20 factually correct (60%)
    sc.step(bi(f'A separate answer key marks {n_fact} of {n_prompts} first answers factually right ({pct_fact}%). This measures being correct, not sounding good.',
               f'另一份独立的答案表判定，{n_prompts} 个首次回答里有 {n_fact} 个事实正确（{pct_fact}%）。这测的是对不对，不是好不好听。'),
            p__bar={'fill': BLUE}, p__val={'fill': BLUE},
            f__bar={'o': 1, 'width': w_fact, 'fill': YELLOW},
            f__val={'o': 1, 'fill': YELLOW})

    # Step 4: Follow-up compliance vs factual correction
    sc.step(bi('Across follow-up turns, a reply can obey "make it shorter" smoothly while keeping a wrong claim unchanged.',
               '在多轮追问中，回答可以顺畅执行“改短一点”，却把错误说法原样留下来。'),
            f__bar={'fill': TEAL}, f__val={'fill': TEAL},
            turn__box={'o': 1, 'stroke': YELLOW},
            turn__t1={'o': 1, 'fill': YELLOW},
            turn__t2={'o': 1, 'fill': YELLOW})

    # Step 5: Final takeaway frame
    sc.step(bi('In this invented example, smooth conversation, preference votes and factual accuracy each need their own check.',
               '在这个虚构的例子里，对话顺畅、偏好投票和事实准确，各需要各自的检验，不能互相代替。'),
            turn__box={'stroke': RED},
            turn__t1={'fill': WHITE},
            turn__t2={'fill': RED})

    return sc


dims['preference-vs-factual-score'] = scene_preference_vs_factual_score().write(
    OUT, 'preference-vs-factual-score')
print(json.dumps(dims))
