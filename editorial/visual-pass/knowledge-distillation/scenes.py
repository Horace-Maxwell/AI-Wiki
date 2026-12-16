import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('knowledge-distillation')
np = ns['np']
K = int(ns['K'])
softmax = ns['softmax']
zt = ns['z_teacher']
ys = ns['y_small']
n_transfer = len(ys)                                                    # 100
n_student_params = int(sum(w.size for w in ns['student']))              # 69

acc_teacher = round(100.0 * float(ns['accuracy'](ns['teacher'], ns['x_test'], ns['y_test'])), 1)  # 71.9
acc_hard = round(100.0 * float(np.mean(ns['results']['hard labels only'])), 1)                    # 54.6
acc_kd4 = round(100.0 * float(np.mean(ns['results']['distill T=4'])), 1)                          # 71.8

T_low, T_high = 1, 4
q1_all = softmax(zt, T_low)
q4_all = softmax(zt, T_high)
mean_max_t1 = float(q1_all.max(1).mean())
idx = int(np.argmin(np.abs(q1_all.max(1) - mean_max_t1) + (q1_all.argmax(1) != ys) * 10.0))
true_cls = int(ys[idx])                  # 4
sim_cls = int(np.argsort(q1_all[idx])[-2])  # 0
hard_vec = [1.0 if c == true_cls else 0.0 for c in range(K)]
q1_vec = [float(v) for v in q1_all[idx]]
q4_vec = [float(v) for v in q4_all[idx]]
floor_t4 = round(min(q4_vec) - 0.009, 2)  # 0.10

OUT = R / 'public' / 'anim' / 'knowledge-distillation'
dims = {}


def scene_soft_targets():
    sc = Scene(bi('Softened teacher doubts guide a tiny student',
                  '软化的教师概率引导小模型学习'), h=214)

    # Left panel: 5-class target distribution morphing from hard -> T=1 -> T=4
    base_y = 178.0
    max_h = 122.0
    bw, gap = 24.0, 12.0
    x_bars = 26.0

    sc.text('l-hdr', 110, 25,
            bi('Hard label', '硬标签（只标对错）'),
            size=13, color=WHITE, weight=600, o=0)
    sc.line('l-base', 20, base_y, 202, base_y, color=GREY, sw=1.4, o=0)

    for c in range(K):
        xc = x_bars + c * (bw + gap)
        lbl = f'{c}✓' if c == true_cls else f'{c}'
        sc.text(f'cls-{c}', xc + bw / 2, 197, lbl,
                size=13, color=WHITE if c == true_cls else GREY, weight=600, o=0)
        bh = max(1.5, max_h * hard_vec[c]) if hard_vec[c] > 0 else 0.0
        sc.rect(f'bar-{c}', xc, base_y - bh, bw, bh, fill=BLUE, rx=2.5, o=0)

    # Divider and right panel: test accuracy comparison
    sc.line('div', 216, 16, 216, 200, color=DIM, sw=1.3, o=0)
    sc.text('r-hdr', 232, 25,
            bi('Test accuracy', '测试准确率'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)

    x_acc = 232.0
    w_scale = 88.0 / 80.0  # 88 px at 80%
    acc_rows = [
        ('hard', bi('Labels only', '仅学硬标签'), acc_hard, RED, 54, 60),
        ('kd', bi('Distilled student', '蒸馏小模型'), acc_kd4, TEAL, 104, 110),
        ('tea', bi('Large teacher', '大教师模型'), acc_teacher, PURPLE, 154, 160),
    ]
    for tag, title, val, col, yl, yb in acc_rows:
        w = val * w_scale
        sc.text(f'al-{tag}', x_acc, yl, title, size=13, color=GREY, anchor='start', weight=600, o=0)
        sc.rect(f'ab-{tag}', x_acc, yb, 0, 16, fill=col, rx=2.5, o=0)
        sc.text(f'av-{tag}', x_acc + w + 6, yb + 13, f'{val:.1f}%',
                size=13, color=col, anchor='start', weight=700, o=0)

    # Step 1: Hard one-hot label -> 54.6% student test accuracy
    s1 = {
        'l-hdr': {'o': 1, 'fill': YELLOW},
        'l-base': {'o': 1},
        'div': {'o': 1},
        'r-hdr': {'o': 1},
        'al-hard': {'o': 1, 'fill': WHITE},
        'ab-hard': {'o': 1, 'width': acc_hard * w_scale, 'fill': YELLOW},
        'av-hard': {'o': 1, 'fill': YELLOW},
    }
    for c in range(K):
        s1[f'cls-{c}'] = {'o': 1}
        s1[f'bar-{c}'] = {'o': 1, 'fill': YELLOW if c == true_cls else BLUE}
    sc.change(bi(f'On made-up data, a hard label gives 1 to the true class and 0 to the rest. With {n_transfer} examples a tiny student averages {acc_hard:.1f}%.',
                 f'在合成数据上，硬标签只给正确类别打 1、其余打 0。仅 {n_transfer} 个样本时，小模型平均准确率只有 {acc_hard:.1f}%。'), s1)

    # Step 2: Teacher at T=1 reveals look-alike class 0 (teacher accuracy 71.9%)
    s2 = {
        'l-hdr': {'text': bi(f'Teacher (T = {T_low})', f'教师概率（T = {T_low}）'), 'fill': YELLOW},
        'ab-hard': {'fill': RED},
        'av-hard': {'fill': RED},
        'al-tea': {'o': 1, 'fill': WHITE},
        'ab-tea': {'o': 1, 'width': acc_teacher * w_scale, 'fill': YELLOW},
        'av-tea': {'o': 1, 'fill': YELLOW},
    }
    for c, v in enumerate(q1_vec):
        bh = max(2.0, max_h * v)
        s2[f'bar-{c}'] = {'y': base_y - bh, 'height': bh,
                          'fill': YELLOW if c in (true_cls, sim_cls) else BLUE}
    sc.change(bi(f'The teacher scores {acc_teacher:.1f}% and gives probabilities (temperature {T_low}); for this example it ranks class {sim_cls} second, a hint it is near class {true_cls}.',
                 f'准确率 {acc_teacher:.1f}% 的大教师给出完整概率（温度 {T_low}）；这个样本里类别 {sim_cls} 排第二，暗示它与类别 {true_cls} 接近。'), s2)

    # Step 3: Soften to T=4 -> peak flattens and tiny wrong-class bars rise above 0.10
    s3 = {
        'l-hdr': {'text': bi(f'Soft teacher (T = {T_high})', f'软化教师（T = {T_high}）'), 'fill': YELLOW},
        'ab-tea': {'fill': PURPLE},
        'av-tea': {'fill': PURPLE},
    }
    for c, v in enumerate(q4_vec):
        bh = max_h * v
        s3[f'bar-{c}'] = {'y': base_y - bh, 'height': bh, 'fill': YELLOW}
    sc.change(bi(f'Temperature {T_high} softens the peak and lifts tiny wrong-class probabilities above {floor_t4:.2f}, so the student can compare them.',
                 f'把温度升到 {T_high} 会压低峰值，并把极小的错误类别概率抬到 {floor_t4:.2f} 以上，让小模型看清各错误类别的高低。'), s3)

    # Step 4: Distilled 69-parameter student jumps to 71.8%
    s4 = {
        'l-hdr': {'fill': WHITE},
        'al-kd': {'o': 1, 'fill': WHITE},
        'ab-kd': {'o': 1, 'width': acc_kd4 * w_scale, 'fill': YELLOW},
        'av-kd': {'o': 1, 'fill': YELLOW},
    }
    for c in range(K):
        s4[f'bar-{c}'] = {'fill': TEAL if c == true_cls else BLUE}
    sc.change(bi(f'Trained on these soft targets across the same {n_transfer} examples, the {n_student_params}-parameter student averages {acc_kd4:.1f}%, near the teacher’s {acc_teacher:.1f}%.',
                 f'在同样 {n_transfer} 个样本上学习软目标后，仅 {n_student_params} 个参数的小学生平均达到 {acc_kd4:.1f}%，逼近教师的 {acc_teacher:.1f}%。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this example, the teacher\'s softened probabilities helped a small student learn much more from only 100 examples.',
                 '在这个例子里，教师软化后的概率让小模型仅凭 100 个样本就学到了多得多的东西。'), {
        'ab-kd': {'fill': TEAL},
        'av-kd': {'fill': TEAL},
    })

    return sc


dims['soft-targets'] = scene_soft_targets().write(OUT, 'soft-targets')
print(json.dumps(dims))
