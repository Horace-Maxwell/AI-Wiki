import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from animkit import *

TOPIC = 'ml-testing'


def build(out_dir):
    ns = article_ns(TOPIC)
    failure_rate = ns['failure_rate']
    mft = ns['mft']
    inv = ns['inv']
    dir_ = ns['dir_']
    score = ns['score']
    b_ex, t_ex = ns['b'], ns['t']

    acc_old = float(ns['acc_old'])
    acc_new = float(ns['acc_new'])
    n_mft = len(mft)
    n_inv = len(inv)
    n_dir = len(dir_)
    mft_fail = failure_rate(mft) * 100
    inv_fail = failure_rate(inv) * 100
    dir_fail = failure_rate(dir_) * 100
    s_before = float(score(b_ex))
    s_after = float(score(b_ex + t_ex))
    n_flips = len(ns['flips'])

    sc = Scene(bi('Targeted checks expose what accuracy hides', '针对性测试揪出单一准确率掩盖的缺陷'), h=244)

    # Top overall accuracy banner
    sc.rect('top-b', 14, 16, 372, 42, fill=BG, stroke=YELLOW, stroke_width=1.8, rx=6)
    sc.text('top-t', 200, 42,
            bi(f'Golden-set accuracy: {acc_old:.3f} (looks healthy)',
               f'黄金集总体准确率：{acc_old:.3f}（看似健康）'),
            size=13, fill=YELLOW, weight='600')

    rows = [
        ('r1', 74,
         bi('Negation check', '否定词检查'),
         bi('"never" missed', '漏掉否定词 never'),
         bi(f'{mft_fail:.1f}% fail ✗', f'失败 {mft_fail:.1f}% ✗')),
        ('r2', 116,
         bi('City swap check', '换城市名检查'),
         bi('Paris → Nice', '地名 Nice 误判'),
         bi(f'{inv_fail:.1f}% fail ✗', f'失败 {inv_fail:.1f}% ✗')),
        ('r3', 158,
         bi('Phrase added', '加一句差评'),
         bi(f'{s_before:.2f} → {s_after:.2f} ↑', f'分数 {s_before:.0f} → {s_after:.0f} 反升'),
         bi(f'{dir_fail:.1f}% fail ✗', f'失败 {dir_fail:.1f}% ✗')),
        ('r4', 200,
         bi('Changed answers', '答案变了吗'),
         bi('"don\'t" → "dont"', '撇号丢失致翻转'),
         bi(f'{n_flips} flips ✗', f'翻转 {n_flips} 条 ✗')),
    ]

    px, pw = 128, 146
    fx, fw = 282, 104

    for rid, ry, name_txt, probe_txt, fail_txt in rows:
        sc.text(f'{rid}-n', 14, ry + 21, name_txt, size=13, fill=WHITE, anchor='start', weight='600', o=0)
        sc.rect(f'{rid}-pb', px, ry, pw, 32, fill=BG, stroke=DIM, stroke_width=1.4, rx=5, o=0)
        sc.text(f'{rid}-pt', px + pw / 2, ry + 21, probe_txt, size=13, fill=WHITE, o=0)
        sc.rect(f'{rid}-fb', fx, ry, fw, 32, fill=BG, stroke=YELLOW, stroke_width=1.6, rx=5, o=0)
        sc.text(f'{rid}-ft', fx + fw / 2, ry + 21, fail_txt, size=13, fill=YELLOW, weight='600', o=0)

    # Step 1: High overall accuracy vs Negation MFT
    sc.step(bi(
        f'A toy sentiment scorer gets {acc_old:.3f} on its fixed test set, yet fails {mft_fail:.1f}% of {n_mft} cases containing a word like “don’t”.',
        f'玩具情感打分器在固定测试集上得分 {acc_old:.3f}，但在 {n_mft} 条含“don’t”这类否定词的例子里，有 {mft_fail:.1f}% 答错。'
    ),
        top__b={'stroke': YELLOW},
        top__t={'fill': YELLOW},
        r1__n={'o': 1},
        r1__pb={'o': 1, 'stroke': YELLOW},
        r1__pt={'o': 1},
        r1__fb={'o': 1, 'stroke': YELLOW},
        r1__ft={'o': 1, 'fill': YELLOW},
    )

    # Step 2: Invariance test (city swap)
    sc.step(bi(
        f'Swapping a city name needs no labels: the answer should not change, yet swapping in Nice changes it for {inv_fail:.1f}% of {n_inv} pairs.',
        f'换一个城市名不需要标签：答案本该不变，但换成 Nice 后，{n_inv} 组里有 {inv_fail:.1f}% 的答案变了。'
    ),
        top__b={'stroke': TEAL},
        top__t={'fill': TEAL},
        r1__pb={'stroke': DIM},
        r1__fb={'stroke': RED},
        r1__ft={'fill': RED},
        r2__n={'o': 1},
        r2__pb={'o': 1, 'stroke': YELLOW},
        r2__pt={'o': 1},
        r2__fb={'o': 1, 'stroke': YELLOW},
        r2__ft={'o': 1, 'fill': YELLOW},
    )

    # Step 3: Directional test (adding negative tail)
    sc.step(bi(
        f'Adding a negative phrase should never raise the score, yet in one case it rises from {s_before:.2f} to {s_after:.2f}; {dir_fail:.1f}% of {n_dir} checks fail.',
        f'加一句负面的话，分数绝不该升高，但有一例从 {s_before:.2f} 升到 {s_after:.2f}；{n_dir} 项检查里有 {dir_fail:.1f}% 不通过。'
    ),
        r2__pb={'stroke': DIM},
        r2__fb={'stroke': RED},
        r2__ft={'fill': RED},
        r3__n={'o': 1},
        r3__pb={'o': 1, 'stroke': YELLOW},
        r3__pt={'o': 1},
        r3__fb={'o': 1, 'stroke': YELLOW},
        r3__ft={'o': 1, 'fill': YELLOW},
    )

    # Step 4: Golden-set aggregate gate passes refactor, flip gate catches it
    sc.step(bi(
        f'A code change drops apostrophes. Accuracy slips from {acc_old:.3f} to {acc_new:.3f}, within a 0.05 limit, but a check for changed answers flags {n_flips} cases.',
        f'一次代码改动丢掉了撇号。准确率从 {acc_old:.3f} 降到 {acc_new:.3f}，仍在 0.05 的限度内，但检查“答案是否变了”抓出了 {n_flips} 条。'
    ),
        r3__pb={'stroke': DIM},
        r3__fb={'stroke': RED},
        r3__ft={'fill': RED},
        top__b={'stroke': YELLOW},
        top__t={
            'text': bi(f'Accuracy {acc_old:.3f} → {acc_new:.3f}: aggregate gate passes',
                       f'准确率 {acc_old:.3f} → {acc_new:.3f}：聚合关卡放行'),
            'fill': YELLOW,
        },
        r4__n={'o': 1},
        r4__pb={'o': 1, 'stroke': YELLOW},
        r4__pt={'o': 1},
        r4__fb={'o': 1, 'stroke': YELLOW},
        r4__ft={'o': 1, 'fill': YELLOW},
    )

    # Step 5: Takeaway
    sc.step(bi(
        'One overall score can hide broken abilities. Add targeted checks and a check for answers that changed.',
        '一个总分可能掩盖坏掉的能力。再加上针对性的检查，以及“答案是否变了”的检查。'
    ),
        top__b={'stroke': GREY},
        top__t={'fill': GREY},
        r4__pb={'stroke': DIM},
        r4__fb={'stroke': RED},
        r4__ft={'fill': RED},
    )

    sc.write(out_dir, 'targeted-checks-beat-one-score')


if __name__ == '__main__':
    build(Path(__file__).resolve().parents[3] / 'public' / 'anim' / TOPIC)
