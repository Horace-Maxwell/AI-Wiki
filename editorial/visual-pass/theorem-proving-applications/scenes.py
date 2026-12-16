import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('theorem-proving-applications')
table = ns['table']
mean_u = float(ns['mean_u'])                            # 14.5
mean_l = float(ns['mean_l'])                            # 9.0
n_both = len(ns['both'])                                # 109

c_intro = table[(('imp', False), 'intro')]              # 295
c_dest = table[(('imp', False), 'destruct')]            # 21
c_cases = table[(('imp', False), 'cases')]              # 10
tot_w = (c_intro + 0.5) + (c_dest + 0.5) + (c_cases + 0.5)

p_unif = 100.0 / 3.0                                    # 33.3
p_intro = 100.0 * (c_intro + 0.5) / tot_w               # 90.2
p_dest = 100.0 * (c_dest + 0.5) / tot_w                 # 6.6
p_cases = 100.0 * (c_cases + 0.5) / tot_w               # 3.2

# Verify checker outcomes directly from article_ns
ex_thm = ns['test'][ns['example']]
good_script, _ = ns['search'](ex_thm, table)
ok_good = ns['check'](ex_thm, good_script)[0]
bad_script = list(good_script)
k_app = next(i for i, t in enumerate(bad_script) if t[0] == 'apply')
bad_script[k_app] = ('assumption',)
ok_bad = ns['check'](ex_thm, tuple(bad_script))[0]
assert ok_good and not ok_bad

OUT = R / 'public' / 'anim' / 'theorem-proving-applications'
dims = {}


def scene_proposer_and_checker():
    sc = Scene(bi('Fast step guesser, strict proof checker',
                  '快速猜步骤，严格验逻辑'), h=298)

    # Top-left: Tactic weights for goal "A -> B"
    sc.text('lh', 18, 22, bi('Goal A → B move share', '目标 A → B 的候选权重'),
            size=13, color=GREY, anchor='start', weight=700, o=0)

    moves = [
        (bi('Assume A', '引入假设'), p_intro),
        (bi('Split AND', '拆解合取'), p_dest),
        (bi('Split OR', '分情况证'), p_cases),
    ]
    bx, bw = 96, 86
    for i, (lbl, _) in enumerate(moves):
        ry = 36 + i * 27
        sc.text(f'ml-{i}', 18, ry + 13, lbl, size=13, color=WHITE, anchor='start', o=0)
        sc.rect(f'mt-{i}', bx, ry, bw, 16, fill='#172136', stroke=DIM, sw=1.0, rx=3, o=0)
        sc.rect(f'mb-{i}', bx, ry, bw * p_unif / 100.0, 16, fill=BLUE, rx=3, o=0)

    # Top-right: Mean search expansions across 109 shared theorems
    rx, rbw = 216, 126
    sc.text('rh', rx, 22, bi('Search steps / proof', '平均每题展开步数'),
            size=13, color=GREY, anchor='start', weight=700, o=0)

    sc.text('ulbl', rx, 50, bi('Equal tries', '均匀盲试'), size=13, color=GREY, anchor='start', o=0)
    sc.rect('ubar', rx, 57, rbw, 16, fill=BLUE, rx=3, o=0)
    sc.text('uval', rx + rbw + 6, 70, f'{mean_u:.1f}', size=13, color=BLUE, anchor='start', weight=700, o=0)

    sc.text('llbl', rx, 94, bi('Learned order', '经验排序'), size=13, color=GREY, anchor='start', o=0)
    sc.rect('lbar', rx, 101, rbw, 16, fill=BLUE, rx=3, o=0)
    sc.text('lval', rx + rbw + 6, 114, f'{mean_u:.1f}', size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Bottom-middle: Independent Formal Checker pipeline
    sc.rect('chk', 152, 148, 96, 68, fill='#172136', stroke=WHITE, sw=1.5, rx=8, o=0)
    sc.text('chk-t1', 200, 177, bi('Formal', '独立形式化'), size=13, color=WHITE, weight=700, o=0)
    sc.text('chk-t2', 200, 197, bi('checker', '检查器'), size=13, color=WHITE, weight=700, o=0)

    # Valid proof row (top of checker) & flawed proof row (bottom of checker)
    sc.text('p-good', 18, 171, bi('Valid proof', '合法证明'), size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.arrow('a-good', 102, 167, 147, 167, color=BLUE, width=2.0, o=0)
    sc.arrow('o-good', 253, 167, 286, 167, color=TEAL, width=2.0, o=0)
    sc.text('v-good', 292, 171, bi('✓ Accepted', '✓ 通过'), size=13, color=TEAL, anchor='start', weight=700, o=0)

    sc.text('p-bad', 18, 203, bi('1 bad step', '错一步的证明'), size=13, color=RED, anchor='start', weight=700, o=0)
    sc.arrow('a-bad', 102, 199, 147, 199, color=RED, width=2.0, o=0)
    sc.arrow('o-bad', 253, 199, 286, 199, color=RED, width=2.0, o=0)
    sc.text('v-bad', 292, 203, bi('✗ Rejected', '✗ 拒绝'), size=13, color=RED, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 244, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 17 + 5,
            bi('Models speed up guessing; checkers enforce truth',
               '模型负责加速猜步骤，检查器负责守住正确性'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Uniform search tries all moves equally -> 14.5 expansions per theorem
    sc.step(bi(f'A toy prover without guidance tries every legal move equally and averages {mean_u:.1f} search steps per proved theorem.',
               f'一个玩具证明器没有经验引导时，对所有合法步骤平均用力，证出一题平均要展开 {mean_u:.1f} 步。'),
            lh={'o': 1}, ml__0={'o': 1}, mt__0={'o': 1}, mb__0={'o': 1, 'fill': YELLOW},
            ml__1={'o': 1}, mt__1={'o': 1}, mb__1={'o': 1, 'fill': YELLOW},
            ml__2={'o': 1}, mt__2={'o': 1}, mb__2={'o': 1, 'fill': YELLOW},
            rh={'o': 1}, ulbl={'o': 1}, ubar={'o': 1, 'fill': YELLOW}, uval={'o': 1, 'fill': YELLOW})

    # Step 2: Learned ranker shifts 90.2% weight onto "Assume A" for "A -> B" goals
    sc.step(bi(f'From proofs its own search found, a step ranker learns that goals shaped A → B usually start by assuming A ({p_intro:.1f}% weight).',
               f'从自己搜索找到的证明里，步骤排序器学到形如 A → B 的目标通常先引入假设 A（权重升至 {p_intro:.1f}%）。'),
            ubar={'fill': BLUE}, uval={'fill': BLUE},
            mb__0={'width': bw * p_intro / 100.0, 'fill': YELLOW},
            mb__1={'width': max(2.5, bw * p_dest / 100.0), 'fill': PURPLE},
            mb__2={'width': max(2.0, bw * p_cases / 100.0), 'fill': PURPLE})

    # Step 3: Search expansions shrink from 14.5 down to 9.0 across the 109 shared theorems
    w_learned = rbw * (mean_l / mean_u)
    sc.step(bi(f'Trying likely steps first cuts average search across {n_both} shared theorems from {mean_u:.1f} expansions down to {mean_l:.1f}.',
               f'优先尝试高概率步骤后，在 {n_both} 道共同证出的定理上，平均搜索从 {mean_u:.1f} 步缩减到 {mean_l:.1f} 步。'),
            mb__0={'fill': PURPLE},
            llbl={'o': 1, 'fill': YELLOW},
            lbar={'o': 1, 'width': w_learned, 'fill': YELLOW},
            lval={'o': 1, 'x': rx + w_learned + 6, 'text': f'{mean_l:.1f}', 'fill': YELLOW})

    # Step 4: Independent formal checker accepts valid proof and blocks 1 bad step
    sc.step(bi('Every finished script goes to a separate rule checker: complete legal proofs pass, while one wrong or missing step is rejected.',
               '每份证明脚本都要过独立检查器：步步合规才算通过，哪怕错一步或少一步也会被当场拒绝。'),
            llbl={'fill': GREY}, lbar={'fill': TEAL}, lval={'fill': TEAL},
            chk={'o': 1, 'stroke': YELLOW}, chk__t1={'o': 1, 'fill': YELLOW}, chk__t2={'o': 1, 'fill': YELLOW},
            p__good={'o': 1}, a__good={'o': 1}, o__good={'o': 1}, v__good={'o': 1},
            p__bad={'o': 1}, a__bad={'o': 1}, o__bad={'o': 1}, v__bad={'o': 1, 'fill': YELLOW})

    # Step 5: Takeaway
    sc.step(bi('A learned model can guess wrong many times without breaking soundness, as long as the formal statement and checker are right.',
               '只要形式化命题和检查器可靠，模型猜错再多次也不会破坏结论的严密性。'),
            chk={'stroke': WHITE}, chk__t1={'fill': WHITE}, chk__t2={'fill': WHITE},
            v__bad={'fill': RED},
            bar={'o': 1}, bt={'o': 1})

    return sc


dims['proposer-and-checker'] = scene_proposer_and_checker().write(OUT, 'proposer-and-checker')
print(json.dumps(dims))
