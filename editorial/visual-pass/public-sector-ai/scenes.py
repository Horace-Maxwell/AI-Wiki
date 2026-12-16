import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('public-sector-ai')
N = ns['N']                                             # 100000
bad = ns['bad']
flag = ns['flag']
fp = ns['fp']
refused_wrongly = ns['refused_wrongly']
CLEAR_ELIGIBLE = ns['CLEAR_ELIGIBLE']
APPEAL_WIN = ns['APPEAL_WIN']

n_flag = int(flag.sum())                                # 10000
n_elig_flag = int(fp.sum())                             # 8335
n_bad_flag = n_flag - n_elig_flag                       # 1665
pct_elig_flag = 100.0 * n_elig_flag / n_flag            # 83.3
n_refused = int(refused_wrongly.sum())                  # 1209
n_cleared = n_elig_flag - n_refused                     # 7126

# Replay the exact appeal draws from the article's seed (2019)
rng_rep = np.random.default_rng(2019)
_ = rng_rep.uniform(0, 1, N)
_ = rng_rep.uniform(0, 1, N)
_ = rng_rep.normal(0, 1, N)
_ = rng_rep.uniform(0, 1, N)

appeal_stats = {}
for ar in (0.1, 0.3, 0.6):
    ap = refused_wrongly & (rng_rep.uniform(0, 1, N) < ar)
    fx = ap & (rng_rep.uniform(0, 1, N) < APPEAL_WIN)
    appeal_stats[ar] = (int(fx.sum()), n_refused - int(fx.sum()))

fix10, rem10 = appeal_stats[0.1]                        # 109, 1100
fix30, rem30 = appeal_stats[0.3]                        # 322, 887
fix60, rem60 = appeal_stats[0.6]                        # 657, 552

OUT = R / 'public' / 'anim' / 'public-sector-ai'
dims = {}


def scene_screening_flags_and_appeals():
    sc = Scene(bi('What happens after a benefit risk flag',
                  '风险评分标记之后，合规申请人经历了什么'), h=298)

    bx, bw = 18, 364

    # Stage 1 bar: 10,000 flagged claims = 1,665 incorrect + 8,335 eligible held for review
    w_bad = bw * (n_bad_flag / n_flag)
    w_el = bw - w_bad
    sc.text('s1-h', 18, 24,
            bi(f'Top 10% flagged ({n_flag:,} claims)', f'评分前 10% 被标记（{n_flag:,} 份申请）'),
            size=13, color=GREY, anchor='start', weight=700, o=0)
    sc.rect('b-bad', bx, 33, w_bad, 18, fill=BLUE, rx=3, o=0)
    sc.rect('b-el', bx + w_bad, 33, w_el, 18, fill=YELLOW, rx=3, o=0)
    sc.text('s1-sub', 18, 69,
            bi(f'{n_elig_flag:,} ({pct_elig_flag:.1f}%) are eligible—payments held',
               f'其中 {n_elig_flag:,} 人（{pct_elig_flag:.1f}%）其实合规，审核期暂停发放'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Stage 2 bar: Caseworker review of the 8,335 eligible people -> 7,126 cleared, 1,209 wrongly refused
    w_clr = bw * (n_cleared / n_elig_flag)
    w_ref = bw - w_clr
    sc.text('s2-h', 18, 102,
            bi('After human review of eligible flags', '人工复核这批合规申请人之后'),
            size=13, color=GREY, anchor='start', weight=700, o=0)
    sc.rect('b-clr', bx, 111, w_clr, 18, fill=TEAL, rx=3, o=0)
    sc.rect('b-ref', bx + w_clr, 111, w_ref, 18, fill=YELLOW, rx=3, o=0)
    sc.text('s2-sub', 18, 147,
            bi(f'✓ {n_cleared:,} cleared    ✗ {n_refused:,} wrongly refused',
               f'✓ {n_cleared:,} 人放行    ✗ {n_refused:,} 人被错误拒发'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Stage 3 bar: Zoom into the 1,209 wrongful refusals — fixed by appeal vs still wrong
    w_fix10 = bw * (fix10 / n_refused)
    w_fix60 = bw * (fix60 / n_refused)
    sc.text('s3-h', 18, 180,
            bi(f'Inside the {n_refused:,} wrongful refusals', f'在这 {n_refused:,} 起错误拒发之中'),
            size=13, color=GREY, anchor='start', weight=700, o=0)
    sc.rect('b-rem', bx, 189, bw, 18, fill='#2b1d28', stroke=RED, sw=1.1, rx=3, o=0)
    sc.rect('b-fix', bx, 189, w_fix10, 18, fill=YELLOW, rx=3, o=0)
    sc.text('s3-sub', 18, 225,
            bi(f'10% appeal: ✓ {fix10} fixed, ✗ {rem10:,} stay wrong',
               f'10% 申诉率：✓ 纠正 {fix10} 人，✗ 仍有 {rem10:,} 人维持错判'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 246, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 17 + 5,
            bi('Appeals fix only challenged errors; audit first',
               '申诉只能纠正被申诉的错判，事前审计与低门槛复核缺一不可'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Flagging top 10% holds up 8,335 eligible people (83.3% of flags)
    sc.step(bi(f'In a made-up benefits office, {n_flag:,} claims are flagged as riskiest. Of these, {n_elig_flag:,} people are actually eligible and have payments held.',
               f'在一个虚构的福利机构里，{n_flag:,} 份申请被标为风险最高。其中 {n_elig_flag:,} 人其实合规，却被暂停发放。'),
            s1__h={'o': 1}, b__bad={'o': 1}, b__el={'o': 1, 'fill': YELLOW},
            s1__sub={'o': 1, 'fill': YELLOW})

    # Step 2: Caseworker review clears 85% but wrongly refuses 1,209 eligible people
    sc.step(bi(f'Staff review them: {n_cleared:,} are cleared, but {n_refused:,} eligible people are refused by mistake.',
               f'工作人员复核后放行了 {n_cleared:,} 人，但仍有 {n_refused:,} 名合规的人被错误拒发。'),
            b__el={'fill': PURPLE}, s1__sub={'fill': GREY},
            s2__h={'o': 1}, b__clr={'o': 1}, b__ref={'o': 1, 'fill': YELLOW},
            s2__sub={'o': 1, 'fill': YELLOW})

    # Step 3: With a 10% appeal rate (90% win rate), only 109 are corrected and 1,100 stay wrong
    sc.step(bi(f'If only 10% of them appeal, and most appeals win, just {fix10} mistakes are fixed. {rem10:,} wrong refusals stay.',
               f'如果只有 10% 的人申诉，且多数申诉会成功，也只纠正 {fix10} 个错误，另有 {rem10:,} 个错误拒发保留下来。'),
            b__ref={'fill': RED}, s2__sub={'fill': WHITE},
            s3__h={'o': 1}, b__rem={'o': 1}, b__fix={'o': 1, 'fill': YELLOW},
            s3__sub={'o': 1, 'fill': YELLOW})

    # Step 4: Even at 60% appeal rate, 657 are fixed and 552 remain wrongly refused
    sc.step(bi(f'Even if 60% appeal, {fix60} mistakes are fixed and {rem60} eligible people stay wrongly refused.',
               f'就算 60% 的人申诉，纠正了 {fix60} 个，仍有 {rem60} 名合规的人被错误拒发。'),
            b__fix={'width': w_fix60, 'fill': YELLOW},
            s3__sub={'text': bi(f'60% appeal: ✓ {fix60} fixed, ✗ {rem60} stay wrong',
                                f'60% 申诉率：✓ 纠正 {fix60} 人，✗ 仍有 {rem60} 人维持错判'),
                     'fill': YELLOW})

    # Step 5: Takeaway
    sc.step(bi('In this made-up office, most flagged people were eligible, and wrong refusals stay unless people appeal.',
               '在这个虚构的机构里，被标记的人大多合规，而错误拒发除非本人申诉，否则不会被纠正。'),
            b__fix={'fill': TEAL}, s3__sub={'fill': WHITE},
            bar={'o': 1}, bt={'o': 1})

    return sc


dims['screening-flags-and-appeals'] = scene_screening_flags_and_appeals().write(OUT, 'screening-flags-and-appeals')
print(json.dumps(dims))
