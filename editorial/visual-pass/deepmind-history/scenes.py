import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'deepmind-history'
dims = {}


def scene_multi_game_transfer_claims():
    sc = Scene(bi('Three ways a system "handles several games"',
                  '“能处理多个游戏”背后的三种不同实验'), h=252)

    # Column headers for Games 1, 2, 3
    gx = [122, 194, 266]
    gw = 62
    for i, x in enumerate(gx, 1):
        sc.text(f'gh-{i}', x + gw / 2, 26, bi(f'Game {i}', f'游戏 {i}'),
                size=13, color=GREY, weight=700, o=0)

    # Row 1: Same method, separate trained weights per game [w1] [w2] [w3]
    y1, rh = 44, 36
    sc.text('r1-lbl', 108, y1 + 23, bi('1. separate', '1. 分别训练'),
            size=13, color=WHITE, anchor='end', weight=700, o=0)
    for i, x in enumerate(gx, 1):
        sc.rect(f'r1-b{i}', x, y1, gw, rh, fill='#172136', stroke=BLUE, sw=1.7, rx=6, o=0)
        sc.text(f'r1-t{i}', x + gw / 2, y1 + 23, f'w_{i}', size=14, color=BLUE, weight=700, o=0)

    # Row 2: One shared model trained jointly across all 3 games
    y2 = 108
    sc.text('r2-lbl', 108, y2 + 23, bi('2. joint', '2. 联合训练'),
            size=13, color=WHITE, anchor='end', weight=700, o=0)
    w_all = gx[2] + gw - gx[0]
    sc.rect('r2-bar', gx[0], y2, w_all, rh, fill='#172136', stroke=PURPLE, sw=1.8, rx=6, o=0)
    sc.text('r2-txt', gx[0] + w_all / 2, y2 + 23,
            bi('one system, trained on all 3', '一个系统，三个游戏一起训练'),
            size=13, color=PURPLE, weight=700, o=0)

    # Row 3: Frozen weights trained on Games 1-2, tested on held-out Game 3
    y3 = 172
    sc.text('r3-lbl', 108, y3 + 23, bi('3. locked', '3. 锁定后测新'),
            size=13, color=WHITE, anchor='end', weight=700, o=0)
    w_two = gx[1] + gw - gx[0] - 12
    sc.rect('r3-fix', gx[0], y3, w_two, rh, fill='#172136', stroke=TEAL, sw=1.8, rx=6, o=0)
    sc.text('r3-fix-t', gx[0] + w_two / 2, y3 + 23,
            bi('locked w', '锁定的 w'), size=13, color=TEAL, weight=700, o=0)
    sc.arrow('r3-arr', gx[0] + w_two + 3, y3 + 18, gx[2] - 4, y3 + 18, color=TEAL, width=2.0, o=0)
    sc.rect('r3-new', gx[2], y3, gw, rh, fill='#172136', stroke=TEAL, sw=1.8, dash='4 3', rx=6, o=0)
    sc.text('r3-new-t', gx[2] + gw / 2, y3 + 23,
            bi('unseen', '没学过'), size=13, color=TEAL, weight=700, o=0)

    # Bottom check note for Row 3
    sc.text('note', W / 2, 234,
            bi('also ask: how alike? any hints given?', '还要问：两个游戏多像？有没有给提示？'),
            size=13, color=GREY, weight=600, o=0)

    # Step 1: Row 1 — same learning method, separate parameters w1, w2, w3
    s1 = {f'gh-{i}': {'o': 1} for i in (1, 2, 3)}
    s1['r1-lbl'] = {'o': 1, 'fill': YELLOW}
    for i in (1, 2, 3):
        s1[f'r1-b{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'r1-t{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Made-up example. Setup 1 trains a fresh system (w) on each game with one method. It tests the method, not one system.',
                 '虚构例子。安排 1 用同一种方法给每个游戏单独训练一个系统（w），检验的是这种方法，不是某一个系统。'), s1)

    # Step 2: Row 2 — one model jointly trained on all 3 games
    s2 = {'r1-lbl': {'fill': WHITE}}
    for i in (1, 2, 3):
        s2[f'r1-b{i}'] = {'stroke': BLUE}
        s2[f'r1-t{i}'] = {'fill': BLUE}
    s2.update({
        'r2-lbl': {'o': 1, 'fill': YELLOW},
        'r2-bar': {'o': 1, 'stroke': YELLOW},
        'r2-txt': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Setup 2 trains one system on all 3 games together. Its score shows how it does on games it trained on.',
                 '安排 2 用 3 个游戏一起训练同一个系统。它的成绩反映的是在训练过的游戏上的表现。'), s2)

    # Step 3: Row 3 — freeze learned weights and test on held-out Game 3
    sc.step(bi('Setup 3 locks a trained system and tests it on a game it has not seen, with no more training for that game.',
               '安排 3 把训练好的系统锁定，拿去测一个没学过的游戏，不再为这个游戏继续训练。'),
            r2__lbl={'fill': WHITE}, r2__bar={'stroke': PURPLE}, r2__txt={'fill': PURPLE},
            r3__lbl={'o': 1, 'fill': YELLOW},
            r3__fix={'o': 1, 'stroke': YELLOW}, r3__fix__t={'o': 1, 'fill': YELLOW},
            r3__arr={'o': 1, 'stroke': YELLOW},
            r3__new={'o': 1, 'stroke': YELLOW}, r3__new__t={'o': 1, 'fill': YELLOW})

    # Step 4: Even frozen weights require checking task similarity, input demos, and interface tuning
    sc.step(bi('Even then, ask how much the new game looks like the old ones, and whether examples or other hints were slipped in.',
               '即便如此，也要问新游戏和旧游戏有多像，以及有没有悄悄给过示范或其他提示。'),
            r3__lbl={'fill': WHITE},
            r3__fix={'stroke': TEAL}, r3__fix__t={'fill': TEAL},
            r3__arr={'stroke': TEAL},
            r3__new={'stroke': YELLOW}, r3__new__t={'fill': YELLOW},
            note={'o': 1, 'fill': YELLOW})

    # Step 5: Final takeaway frame
    sc.step(bi('"Handles several games" can mean very different tests. Ask what was reused and what stayed locked.',
               '“能玩多个游戏”可能是很不一样的测试。先问：复用了什么，又锁住了什么。'),
            r3__new={'stroke': TEAL}, r3__new__t={'fill': TEAL},
            note={'fill': GREY})

    return sc


dims['multi-game-transfer-claims'] = scene_multi_game_transfer_claims().write(
    OUT, 'multi-game-transfer-claims')
print(json.dumps(dims))
