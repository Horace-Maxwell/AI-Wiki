import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Worked 400-point clue decision model from the article
clue_pts = 400
p_low, p_even, p_high = 0.4, 0.5, 0.6


def expected_score(p):
    return int(round(p * clue_pts - (1 - p) * clue_pts))


ev_0 = expected_score(0.0)       # -400
ev_low = expected_score(p_low)   # -80
ev_even = expected_score(p_even) # 0
ev_high = expected_score(p_high) # +80
ev_1 = expected_score(1.0)       # +400
assert (ev_low, ev_even, ev_high) == (-80, 0, 80)

OUT = R / 'public' / 'anim' / 'watson-history'
dims = {}


def scene_confidence_buzz_threshold():
    sc = Scene(bi('When confidence makes it worth buzzing',
                  '置信度多高时才值得按铃抢答'), h=264)

    ax = Axes(sc, 'ax', x=58, y=30, w=298, h=172,
              xlim=(0, 1.0), ylim=(-440, 440),
              xticks=[0, 0.5, 1], yticks=[-400, 0, 400],
              xlabel=bi('chance of being right (calibrated)', '答对的把握（校准后）'),
              ylabel=bi('average points', '平均得分'), shown=False)

    # Zero-score silence line
    sc.line('zero-ln', ax.X(0), ax.Y(0), ax.X(1.0), ax.Y(0), color=GREY, sw=1.5, dash='4 3', o=0)
    sc.text('zero-lbl', ax.X(0.98), ax.Y(0) - 9,
            bi('stay silent: 0', '不作答：0'), size=13, color=GREY, anchor='end', weight=600, o=0)

    # Expected score line from (0, -400) to (1, +400)
    sc.line('ev-ln', ax.X(0), ax.Y(ev_0), ax.X(1.0), ax.Y(ev_1), color=BLUE, sw=2.6, o=0)

    # Break-even dot at (0.5, 0)
    sc.circle('p-even', ax.X(p_even), ax.Y(ev_even), 4.8, fill=WHITE, o=0)
    sc.text('lbl-even', ax.X(0.46), ax.Y(170),
            bi(f'break-even: {p_even}', f'盈亏平衡：{p_even}'),
            size=13, color=WHITE, anchor='end', weight=700, o=0)

    # High-confidence point (0.6, +80)
    sc.line('seg-hi', ax.X(p_high), ax.Y(0), ax.X(p_high), ax.Y(ev_high), color=TEAL, sw=2.4, o=0)
    sc.circle('p-hi', ax.X(p_high), ax.Y(ev_high), 5.2, fill=TEAL, o=0)
    sc.text('lbl-hi', ax.X(0.55), ax.Y(300),
            bi(f'{p_high} → +{ev_high} buzz ✓', f'{p_high} → +{ev_high} 抢答 ✓'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    # Low-confidence point (0.4, -80)
    sc.line('seg-lo', ax.X(p_low), ax.Y(0), ax.X(p_low), ax.Y(ev_low), color=RED, sw=2.4, o=0)
    sc.circle('p-lo', ax.X(p_low), ax.Y(ev_low), 5.2, fill=RED, o=0)
    sc.text('lbl-lo', ax.X(0.45), ax.Y(-270),
            bi(f'{p_low} → {ev_low} pass ✗', f'{p_low} → {ev_low} 放弃 ✗'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Step 1: 400-point clue rules + staying silent = 0
    s1 = ax.show(1)
    s1.update({
        'zero-ln': {'o': 1, 'stroke': YELLOW},
        'zero-lbl': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In this invented 400-point clue, a right answer adds 400, a wrong one subtracts 400, and staying silent gives 0.',
                 '在这道虚构的 400 分题里，答对加 400，答错扣 400，不作答得 0 分。'), s1)

    # Step 2: Expected value line crosses 0 at p = 0.5
    sc.step(bi('Your average score from answering rises as your chance of being right rises. It crosses 0 at a 0.5 chance: the break-even point.',
                 '你作答的平均得分随答对的把握上升而上升，在把握为 0.5 时越过 0 分：这就是盈亏平衡点。'),
            zero__ln={'stroke': GREY},
            zero__lbl={'fill': GREY},
            ev__ln={'o': 1, 'stroke': YELLOW},
            p__even={'o': 1, 'fill': YELLOW},
            lbl__even={'o': 1, 'fill': YELLOW})

    # Step 3: At p = 0.6, expected gain is +80 -> worth buzzing
    sc.step(bi('If your chance of being right is 0.6, answering averages +80 points. That beats staying silent, so buzz in.',
                 '如果答对的把握是 0.6，作答平均得 +80 分，比不作答好，所以该抢答。'),
            ev__ln={'stroke': BLUE},
            p__even={'fill': WHITE},
            lbl__even={'fill': WHITE},
            seg__hi={'o': 1, 'stroke': YELLOW},
            p__hi={'o': 1, 'fill': YELLOW},
            lbl__hi={'o': 1, 'fill': YELLOW})

    # Step 4: At p = 0.4, expected change is -80 -> pass
    sc.step(bi('If it is only 0.4, answering averages -80 points. A weak guess loses points, so stay silent.',
                 '如果只有 0.4，作答平均得 -80 分。把握不大的猜测会扣分，所以不作答。'),
            seg__hi={'stroke': TEAL},
            p__hi={'fill': TEAL},
            lbl__hi={'fill': TEAL},
            seg__lo={'o': 1, 'stroke': YELLOW},
            p__lo={'o': 1, 'fill': YELLOW},
            lbl__lo={'o': 1, 'fill': YELLOW})

    # Step 5: Final takeaway frame
    sc.step(bi('In this simplified model, having a candidate answer is not enough. You also need a chance of being right that you can trust.',
                 '在这个简化模型里，有候选答案还不够，还需要一个可信的答对把握，才能决定要不要作答。'),
            seg__lo={'stroke': RED},
            p__lo={'fill': RED},
            lbl__lo={'fill': RED})

    return sc


dims['confidence-buzz-threshold'] = scene_confidence_buzz_threshold().write(OUT, 'confidence-buzz-threshold')
print(json.dumps(dims))
