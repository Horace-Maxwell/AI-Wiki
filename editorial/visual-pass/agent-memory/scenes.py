import json, random, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('agent-memory')
conversation = ns['conversation']
run = ns['run']
answer = ns['answer']

rng = random.Random(0)
policies = ['fifo', 'recall-first-hit', 'recall-latest', 'working', 'working-missed']
correct = {p: 0 for p in policies}
total = 0
for _ in range(200):
    msgs, truth = conversation(rng)
    for p in policies:
        base = 'working' if p.startswith('working') else p
        q, rec, work = run(msgs, base, miss_every=4 if p == 'working-missed' else 0)
        for k, v in truth.items():
            correct[p] += answer(k, q, rec, work, base) == v
    total += len(truth)

acc_fifo = round(100 * correct['fifo'] / total, 1)
acc_first = round(100 * correct['recall-first-hit'] / total, 1)
acc_latest = round(100 * correct['recall-latest'] / total, 1)
acc_work = round(100 * correct['working'] / total, 1)
acc_miss = round(100 * correct['working-missed'] / total, 1)
cap_win = 12

OUT = R / 'public' / 'anim' / 'agent-memory'
dims = {}


def scene_stale_and_working_memory():
    sc = Scene(bi('Why agents forget or repeat outdated facts',
                  '智能体为何会遗忘或给出过时答案'), h=268)

    # Top half: 3 memory tiers (History log | Active 12-msg window | Editable working slot)
    sc.rect('b-hist', 16, 16, 114, 78, fill='#172136', stroke=DIM, sw=1.4, rx=6, o=0)
    sc.text('h-hist', 73, 36, bi('Saved log', '历史存储'), size=13, color=GREY, weight=600, o=0)
    sc.text('v-hist1', 73, 58, bi('Old: Birch', '旧记录：Birch'), size=13, color=WHITE, o=0)
    sc.text('v-hist2', 73, 80, bi('Reworded: Cedar', '改述：Cedar'), size=13, color=WHITE, o=0)

    sc.rect('b-win', 143, 16, 114, 78, fill='#172136', stroke=DIM, sw=1.4, rx=6, o=0)
    sc.text('h-win', 200, 36, bi(f'Window ({cap_win})', f'当前窗口({cap_win})'), size=13, color=GREY, weight=600, o=0)
    sc.text('v-win', 200, 68, bi('Recent chat...', '近期闲聊…'), size=13, color=WHITE, o=0)

    sc.rect('b-slot', 270, 16, 114, 78, fill='#172136', stroke=DIM, sw=1.4, rx=6, o=0)
    sc.text('h-slot', 327, 36, bi('Working slot', '可编辑槽位'), size=13, color=GREY, weight=600, o=0)
    sc.text('v-slot', 327, 68, bi('Room: Birch', '会议室：Birch'), size=13, color=BLUE, weight=700, o=0)

    # Bottom half: Accuracy bars across 1,600 updated-fact questions (0..100%)
    bx = 128
    scale = 1.95  # 100% -> 195 px (ends at 323, leaving 73 px for % text)
    bars = [
        ('fifo', 118, bi('Window only', '仅看窗口'), acc_fifo),
        ('first', 154, bi('Oldest match', '搜最旧记录'), acc_first),
        ('latest', 190, bi('Newest match', '搜最新记录'), acc_latest),
        ('work', 226, bi('Working slot', '可编辑槽位'), acc_miss),
    ]
    for key, yy, label, val in bars:
        sc.text(f'lbl-{key}', bx - 8, yy + 15, label, size=13, color=WHITE, anchor='end', o=0)
        sc.rect(f'bar-{key}', bx, yy, val * scale, 20, fill=YELLOW, rx=3, o=0)
        sc.text(f'pct-{key}', bx + val * scale + 8, yy + 15, f'{val:.1f}%',
                size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Step 1: Window evicts old facts; window-only gets 24.9%
    sc.change(bi(f'In a made-up chat test, a {cap_win}-message window drops old facts; the window alone answers only {acc_fifo:.1f}% right.',
                 f'虚构聊天测试中，容量 {cap_win} 条的窗口会随闲聊挤出早期事实；只看当前窗口仅能答对 {acc_fifo:.1f}%。'), {
        'b-win': {'o': 1, 'stroke': YELLOW}, 'h-win': {'o': 1}, 'v-win': {'o': 1, 'fill': YELLOW},
        'lbl-fifo': {'o': 1, 'fill': YELLOW}, 'bar-fifo': {'o': 1, 'fill': YELLOW}, 'pct-fifo': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Searching saved log for oldest match returns outdated Birch (38.6%)
    sc.change(bi(f'Searching saved history recovers evicted topics, but taking the first match returns outdated values ({acc_first:.1f}% right).',
                 f'检索历史记录能找回被挤出的主题，但取最旧匹配会拿回过时旧值（仅 {acc_first:.1f}% 正确）。'), {
        'b-win': {'stroke': DIM}, 'v-win': {'fill': GREY},
        'lbl-fifo': {'fill': WHITE}, 'bar-fifo': {'fill': RED}, 'pct-fifo': {'fill': RED},
        'b-hist': {'o': 1, 'stroke': YELLOW}, 'h-hist': {'o': 1},
        'v-hist1': {'o': 1, 'fill': YELLOW},
        'lbl-first': {'o': 1, 'fill': YELLOW}, 'bar-first': {'o': 1, 'fill': YELLOW}, 'pct-first': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Newest match reaches 81.6% but misses reworded updates
    sc.change(bi(f'Taking the newest match reaches {acc_latest:.1f}%, yet keyword search misses reworded updates and falls back to old facts.',
                 f'改取最新匹配可升至 {acc_latest:.1f}%，但精确检索会漏掉换了说法的更新，退回旧答案。'), {
        'v-hist1': {'fill': GREY},
        'lbl-first': {'fill': WHITE}, 'bar-first': {'fill': RED}, 'pct-first': {'fill': RED},
        'v-hist2': {'o': 1, 'fill': YELLOW},
        'lbl-latest': {'o': 1, 'fill': YELLOW}, 'bar-latest': {'o': 1, 'fill': YELLOW}, 'pct-latest': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Editable working slot overwrites Birch -> Cedar in place (97.1% with 1/4 missed writes; 100% ideal)
    sc.change(bi(f'Overwriting an editable slot replaces Birch with Cedar in place, reaching {acc_miss:.1f}% even if 1 in 4 saves is missed ({acc_work:.0f}% ideal).',
                 f'用可编辑槽位原地把旧值替换为 Cedar，即使每 4 次漏写 1 次也达 {acc_miss:.1f}%（无漏写 {acc_work:.0f}%）。'), {
        'b-hist': {'stroke': DIM}, 'v-hist2': {'fill': BLUE},
        'lbl-latest': {'fill': WHITE}, 'bar-latest': {'fill': BLUE}, 'pct-latest': {'fill': BLUE},
        'b-slot': {'o': 1, 'stroke': YELLOW}, 'h-slot': {'o': 1},
        'v-slot': {'o': 1, 'fill': YELLOW, 'text': bi('Room: Cedar ✓', '会议室：Cedar ✓')},
        'lbl-work': {'o': 1, 'fill': YELLOW}, 'bar-work': {'o': 1, 'fill': YELLOW}, 'pct-work': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this test, storing everything was not enough: a write rule that replaces changed facts did best.',
                 '在这个测试里，光存下所有历史不够；事实改变时覆盖旧记录的写入规则效果最好。'), {
        'b-slot': {'stroke': TEAL}, 'v-slot': {'fill': TEAL},
        'lbl-work': {'fill': WHITE}, 'bar-work': {'fill': TEAL}, 'pct-work': {'fill': TEAL},
    })

    return sc


dims['stale-and-working-memory'] = scene_stale_and_working_memory().write(OUT, 'stale-and-working-memory')
print(json.dumps(dims))
