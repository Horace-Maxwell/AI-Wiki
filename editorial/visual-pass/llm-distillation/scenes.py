import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('llm-distillation')
demo = ns['demo']()
teacher = demo['teacher']
fwd = demo['runs']['forward']
rev_r = demo['runs']['reverse_right']
rev_l = demo['runs']['reverse_left']

q_fwd = fwd['sequences']
q_rev_r = rev_r['sequences']
q_rev_l = rev_l['sequences']
off_fwd = fwd['off_mode_mass']
off_rev = rev_r['off_mode_mass']

OUT = R / 'public' / 'anim' / 'llm-distillation'
dims = {}


def scene_cover_vs_pick_mode():
    sc = Scene(bi('Cover both modes or pick one?',
                  '全覆盖模式，还是只保一个？'), h=306)

    # Bar chart for the 4 two-token sequences: 00, 01, 10, 11
    ax = Axes(sc, 'ax', x=44, y=42, w=206, h=156,
              xlim=(0, 4), ylim=(0, 1.05),
              xticks=[], yticks=[0, 0.5, 1.0],
              ylabel=bi('probability', '概率'), shown=False)

    labels = ['00', '01', '10', '11']
    bw = 34
    bx = [ax.X(i + 0.5) - bw / 2 for i in range(4)]
    y_base = ax.Y(0)

    def bh(p):
        return max(2.0, y_base - ax.Y(p))

    def by(p):
        return y_base - bh(p)

    # Teacher ghost outlines (dashed) + live bars + value labels
    for i, lab in enumerate(labels):
        sc.text(f'xl-{i}', bx[i] + bw / 2, y_base + 18, lab, size=13, color=GREY, weight=700, o=0)
        sc.rect(f'tb-{i}', bx[i], by(teacher[i]), bw, bh(teacher[i]),
                fill='none', stroke=GREY, sw=1.3, dash='3 2', rx=3, o=0)
        sc.rect(f'b-{i}', bx[i], by(teacher[i]), bw, bh(teacher[i]),
                fill=BLUE, rx=3, o=0)
        sc.text(f'v-{i}', bx[i] + bw / 2, by(teacher[i]) - 6, f'{teacher[i]:.2f}',
                size=13, color=WHITE, weight=700, o=0)

    # Right info card
    sc.rect('card', 262, 42, 126, 156, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c-mode', 325, 68, bi('Teacher', '教师分布'), size=13, color=BLUE, weight=700, o=0)
    sc.text('c-sub', 325, 104, bi('mismatched', '不匹配概率'), size=13, color=GREY, o=0)
    sc.text('c-off', 325, 130, f'{teacher[1] + teacher[2]:.2f}', size=14, color=TEAL, weight=700, o=0)
    sc.text('c-note', 325, 168, bi('2 peaks', '双峰'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 244, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 19 + 5,
            bi('Forward KL spreads mass; reverse KL picks one peak',
               '正向 KL 摊平概率，反向 KL 只保单峰'),
            size=13, color=YELLOW, weight=700, o=0)

    def bar_update(probs, colors, val_colors):
        s = {}
        for i, p in enumerate(probs):
            s[f'b-{i}'] = {'o': 1, 'y': by(p), 'height': bh(p), 'fill': colors[i]}
            s[f'v-{i}'] = {'o': 1, 'y': by(p) - 6, 'text': f'{p:.2f}', 'fill': val_colors[i]}
        return s

    # Step 1: Teacher distribution (0.49, 0.01, 0.01, 0.49)
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'c-mode': {'o': 1, 'fill': YELLOW},
               'c-sub': {'o': 1}, 'c-off': {'o': 1}, 'c-note': {'o': 1}})
    for i in range(4):
        s1[f'xl-{i}'] = {'o': 1}
    s1.update(bar_update(teacher, [YELLOW, BLUE, BLUE, YELLOW], [YELLOW, GREY, GREY, YELLOW]))
    sc.change(bi(f'In this invented language, the teacher puts {teacher[0]:.2f} on 00 and {teacher[3]:.2f} on 11, almost none on mismatched pairs.',
                 f'在这个虚构语言里，教师把 {teacher[0]:.2f} 给 00、{teacher[3]:.2f} 给 11，几乎不给不匹配序列。'), s1)

    # Step 2: Forward KL student (0.25 each -> 0.50 mismatched)
    s2 = {f'tb-{i}': {'o': 0.7} for i in range(4)}
    s2.update(bar_update(q_fwd, [BLUE, YELLOW, YELLOW, BLUE], [WHITE, YELLOW, YELLOW, WHITE]))
    s2.update({
        'c-mode': {'text': bi('Forward KL', '正向 KL'), 'fill': YELLOW},
        'c-off': {'text': f'{off_fwd:.2f}', 'fill': YELLOW},
        'c-note': {'text': bi('covers both', '覆盖双峰'), 'fill': GREY},
    })
    sc.change(bi(f'Forward KL forces the independent student to cover both peaks, flattening all four bars to {q_fwd[0]:.2f} ({off_fwd:.2f} mismatched).',
                 f'正向 KL 要求覆盖双峰，独立学生只能把四条都摊成 {q_fwd[0]:.2f}，不匹配概率高达 {off_fwd:.2f}。'), s2)

    # Step 3: Reverse KL from +2 -> picks 11 (0.95), off-mode 0.05
    s3 = bar_update(q_rev_r, [RED, BLUE, BLUE, YELLOW], [RED, GREY, GREY, YELLOW])
    s3.update({
        'c-mode': {'text': bi('Reverse KL', '反向 KL'), 'fill': YELLOW},
        'c-off': {'text': f'{off_rev:.3f}', 'fill': TEAL},
        'c-note': {'text': bi('drops 00', '放弃 00'), 'fill': YELLOW},
    })
    sc.change(bi(f'Reverse KL avoids mismatched pairs (down to {off_rev:.3f}) by locking onto 11 ({q_rev_r[3]:.2f}) and dropping 00.',
                 f'反向 KL 避开不匹配序列（降至 {off_rev:.3f}），但集中到 11（{q_rev_r[3]:.2f}）并放弃了 00。'), s3)

    # Step 4: Reverse KL from -2 -> mirrors onto 00 (0.95)
    s4 = bar_update(q_rev_l, [YELLOW, BLUE, BLUE, RED], [YELLOW, GREY, GREY, RED])
    s4.update({
        'c-mode': {'text': bi('Reverse KL', '反向 KL'), 'fill': TEAL},
        'c-off': {'text': f'{off_rev:.3f}', 'fill': TEAL},
        'c-note': {'text': bi('drops 11', '放弃 11'), 'fill': YELLOW},
    })
    sc.change(bi(f'Starting reverse KL on the other side flips the choice onto 00 ({q_rev_l[0]:.2f}) instead, dropping 11.',
                 f'从另一侧启动反向 KL，学生就会改为锁定 00（{q_rev_l[0]:.2f}），转而放弃 11。'), s4)

    # Step 5: Takeaway
    s5 = bar_update(q_rev_l, [TEAL, BLUE, BLUE, RED], [TEAL, GREY, GREY, RED])
    s5.update({'c-note': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1}})
    sc.change(bi('In this small example, a limited student cannot match both peaks—loss direction chooses between spillover or dropping a peak.',
                 '在这个小例子里，受限学生无法兼顾双峰，损失方向决定了是摊出坏样本还是放弃一峰。'), s5)

    return sc


for name, fn in [('cover-vs-pick-mode', scene_cover_vs_pick_mode)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
