import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Hypothetical classroom design from the article: 100 independent transcripts, 62 identified correctly
n_total = 100
n_ident = 62

OUT = R / 'public' / 'anim' / 'turing-test'
dims = {}


def scene_protocol_vs_inferences():
    sc = Scene(bi('What a chat test really measures',
                  '对话测试测到了什么，没测到什么'), h=256)

    # Top bar for 100 independent transcripts
    bx, by, bw, bh = 32, 38, 336, 32
    w_ident = round(bw * n_ident / n_total, 2)

    sc.text('bar-head', W / 2, 24,
            bi(f'{n_total} independent transcripts', f'{n_total} 份独立对话'),
            size=14, color=WHITE, weight=700, o=0)
    sc.rect('bar-bg', bx, by, bw, bh, fill='#172136', stroke=DIM, sw=1.6, rx=6, o=0)
    sc.rect('bar-id', bx, by, 2, bh, fill=BLUE, rx=6, o=0)
    sc.text('id-lbl', bx + w_ident / 2, by + bh / 2 + 5,
            bi(f'{n_ident} judged right', f'判对 {n_ident} 份'),
            size=13, color='#0f1626', weight=700, o=0)
    sc.text('rest-lbl', bx + w_ident + (bw - w_ident) / 2, by + bh / 2 + 5,
            bi('not identified', '没判对'),
            size=13, color=GREY, weight=600, o=0)

    # Three distinct propositions below (matching the article's table)
    rows = [
        ('p1', 108, TEAL,
         bi('✓ Counts judge identification in this setup', '✓ 记录该规则下的裁判识别率')),
        ('p2', 156, RED,
         bi('✗ Proves reliable work on every task', '✗ 自动证明具体任务可靠')),
        ('p3', 204, RED,
         bi('✗ Proves understanding or inner experience', '✗ 自动证明拥有理解或体验')),
    ]
    for pid, ry, col, txt in rows:
        sc.rect(f'{pid}-box', 32, ry, 336, 36, fill='#172136', stroke=DIM, sw=1.5, rx=7, o=0)
        sc.text(f'{pid}-txt', W / 2, ry + 18 + 5, txt, size=13, color=col, weight=700, o=0)

    # Step 1: 100 independent transcripts under fixed rules
    sc.step(bi(f'In this hypothetical setup, judges read {n_total} separate chat transcripts under fixed rules and decide: human or machine?',
                 f'在这个假设的实验里，裁判按固定规则阅读 {n_total} 份各自独立的对话，判断：是人还是机器？'),
            bar__head={'o': 1, 'fill': YELLOW},
            bar__bg={'o': 1, 'stroke': YELLOW})

    # Step 2: 62 out of 100 correctly identified
    sc.step(bi(f'Suppose judges get {n_ident} of the {n_total} right. The rest are not identified correctly.',
                 f'假设裁判在 {n_total} 份里判对了 {n_ident} 份，其余的没有判对。'),
            bar__head={'fill': WHITE},
            bar__bg={'stroke': DIM},
            bar__id={'o': 1, 'width': w_ident, 'fill': YELLOW},
            id__lbl={'o': 1},
            rest__lbl={'o': 1})

    # Step 3: Proposition 1 — what this protocol actually measures
    sc.step(bi('Reported together with its rules, that count answers one question: how often judges identified the source in this setup.',
                 '连同规则一起报告时，这个数字只回答一个问题：在这套设置里，裁判有多常认出来源。'),
            bar__id={'fill': BLUE},
            p1__box={'o': 1, 'stroke': YELLOW},
            p1__txt={'o': 1, 'fill': YELLOW})

    # Step 4: Propositions 2 and 3 — task reliability and understanding require separate evidence
    sc.step(bi('That does not show the system does a task reliably. It does not show understanding or inner experience either.',
                 '这并不能说明系统能可靠地完成某项任务，也不能说明它有理解或内在体验。'),
            p1__box={'stroke': TEAL},
            p1__txt={'fill': TEAL},
            p2__box={'o': 1, 'stroke': YELLOW},
            p2__txt={'o': 1, 'fill': YELLOW},
            p3__box={'o': 1, 'stroke': YELLOW},
            p3__txt={'o': 1, 'fill': YELLOW})

    # Step 5: Final takeaway frame
    sc.step(bi('In this hypothetical example, a chat score measures how judges did in one setup. It does not measure reliability or a mind.',
                 '在这个假设的例子里，对话得分衡量的是裁判在一套设置里的表现，不是可靠性，也不是心智。'),
            p2__box={'stroke': RED},
            p2__txt={'fill': RED},
            p3__box={'stroke': RED},
            p3__txt={'fill': RED})

    return sc


dims['protocol-vs-inferences'] = scene_protocol_vs_inferences().write(OUT, 'protocol-vs-inferences')
print(json.dumps(dims))
