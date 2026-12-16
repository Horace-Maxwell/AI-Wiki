import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Worked feedback recurrences from the article at correction strength k = 1, starting at e0 = 1
k_gain = 1
ts = list(range(7))

# Immediate correction: e_{t+1} = (1 - k) e_t
imm_err = [1]
for _ in range(1, len(ts)):
    imm_err.append((1 - k_gain) * imm_err[-1])

# Delayed correction by 1 step: e_{t+1} = e_t - k e_{t-1}, with e_{-1} = e_0 = 1
e_prev = 1
del_err = [1]
for _ in range(1, len(ts)):
    nxt = del_err[-1] - k_gain * e_prev
    e_prev = del_err[-1]
    del_err.append(nxt)

assert imm_err == [1, 0, 0, 0, 0, 0, 0]
assert del_err == [1, 0, -1, -1, 0, 1, 1]

OUT = R / 'public' / 'anim' / 'cybernetics-history'
dims = {}


def scene_feedback_delay_oscillation():
    sc = Scene(bi('Why delayed feedback keeps overshooting',
                  '为什么迟到的反馈会来回超调'), h=262)

    ax = Axes(sc, 'ax', x=52, y=32, w=288, h=170,
              xlim=(0, 6), ylim=(-1.35, 1.35),
              xticks=[0, 2, 4, 6], yticks=[-1, 0, 1],
              xlabel=bi('step', '步数'), ylabel=bi('error', '误差'), shown=False)

    # Zero-error reference line
    sc.line('zero-ln', ax.X(0), ax.Y(0), ax.X(6), ax.Y(0), color=DIM, sw=1.4, dash='4 3', o=0)

    # Immediate feedback path (t = 0..6)
    sc.polyline('imm-ln', ax.pts(ts, imm_err), color=TEAL, sw=2.6, o=0)
    for t, v in zip(ts, imm_err):
        sc.circle(f'imm-p{t}', ax.X(t), ax.Y(v), 4.0, fill=TEAL, o=0)
    sc.text('imm-lbl', ax.X(2.5), ax.Y(0) - 14,
            bi('no delay ✓', '无延迟 ✓'), size=13, color=TEAL, weight=700, o=0)

    # Delayed feedback first half (t = 0..3: overshoots to -1) and second half (t = 3..6: swings back to +1)
    sc.polyline('del-a', ax.pts(ts[:4], del_err[:4]), color=RED, sw=2.6, o=0)
    sc.polyline('del-b', ax.pts(ts[3:], del_err[3:]), color=RED, sw=2.6, o=0)
    for t, v in zip(ts, del_err):
        sc.circle(f'del-p{t}', ax.X(t), ax.Y(v), 4.2, fill=RED, o=0)
    sc.text('del-lbl', ax.X(2.5), ax.Y(-1) + 20,
            bi('1-step delay ✗', '延迟 1 步 ✗'), size=13, color=RED, weight=700, o=0)

    # Starting dot at (0, 1)
    sc.circle('start-p', ax.X(0), ax.Y(1), 5.2, fill=BLUE, o=0)

    # Step 1: Axes + starting error e_0 = 1
    s1 = ax.show(1)
    s1.update({
        'zero-ln': {'o': 1},
        'start-p': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In this made-up example, a system starts at step 0 with an error of 1 above its target of 0.',
                 '在这个虚构例子里，系统在第 0 步偏离目标 0，初始误差为 1。'), s1)

    # Step 2: Immediate correction with strength k = 1 hits 0 in 1 step and stays there
    s2 = {'start-p': {'fill': BLUE}, 'imm-ln': {'o': 1, 'stroke': YELLOW}, 'imm-lbl': {'o': 1, 'fill': YELLOW}}
    s2.update({f'imm-p{t}': {'o': 1, 'fill': YELLOW} for t in range(1, 7)})
    sc.change(bi(f'If the correction acts at once, one correction of strength {k_gain} brings the error to 0 at step 1, and it stays there.',
                 f'如果纠正立刻生效，强度为 {k_gain} 的一次纠正就在第 1 步把误差降到 0，并一直保持。'), s2)

    # Step 3: Add 1-step delay (e_{-1} = e_0 = 1): after hitting 0 at step 1, old error pushes to -1
    s3 = {'imm-ln': {'stroke': TEAL}, 'imm-lbl': {'fill': TEAL}}
    s3.update({f'imm-p{t}': {'fill': TEAL} for t in range(1, 7)})
    s3.update({'del-a': {'o': 1, 'stroke': YELLOW}, 'del-lbl': {'o': 1, 'fill': YELLOW}})
    s3.update({f'del-p{t}': {'o': 1, 'fill': YELLOW} for t in range(1, 4)})
    sc.change(bi('Now correct using the error from one step ago. The error is already 0 at step 1, but the old error still pushes it to −1.',
                 '现在改用一步之前的误差来纠正。第 1 步误差已经是 0，但旧的误差还是把它推到了 −1。'), s3)

    # Step 4: Stale negative error pushes output back up to +1 at steps 5 and 6
    s4 = {'del-a': {'stroke': RED}, 'del-lbl': {'fill': RED}}
    s4.update({f'del-p{t}': {'fill': RED} for t in range(1, 4)})
    s4.update({'del-b': {'o': 1, 'stroke': YELLOW}})
    s4.update({f'del-p{t}': {'o': 1, 'fill': YELLOW} for t in range(4, 7)})
    sc.change(bi('That −1 is also corrected one step late, which swings the error back up to 1 by step 5. The cycle repeats.',
                 '这个 −1 同样晚一步才被纠正，到第 5 步误差又被推回 1。这个循环会重复下去。'), s4)

    # Step 5: Final takeaway frame
    s5 = {'del-b': {'stroke': RED}}
    s5.update({f'del-p{t}': {'fill': RED} for t in range(4, 7)})
    sc.change(bi('In this small example, a correction that is perfect with no delay keeps swinging back and forth when feedback is one step late.',
                 '在这个小例子里，没有延迟时一步到位的纠正，一旦反馈晚一步，误差就会来回摆动，消不掉。'), s5)

    return sc


dims['feedback-delay-oscillation'] = scene_feedback_delay_oscillation().write(OUT, 'feedback-delay-oscillation')
print(json.dumps(dims))
