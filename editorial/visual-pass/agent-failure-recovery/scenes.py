import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('agent-failure-recovery')
POLICIES = ns['POLICIES']
JOBS = ns['JOBS']
run_job = ns['run_job']

stats = []
for name, keys, ckpt, comp in POLICIES:
    res = [run_job(j, keys, ckpt, comp) for j in range(JOBS)]
    stats.append(dict(
        succ=round(100 * sum(r[0] for r in res) / JOBS, 1),
        dup=sum(r[1] for r in res),
        leak=sum(r[2] for r in res),
        calls=round(sum(r[3] for r in res) / JOBS, 2),
        rest=sum(r[4] for r in res),
        undone=sum(r[5] for r in res),
    ))

sA, sB, sC, sD = stats
max_dup = sA['dup']    # 2697
max_leak = sA['leak']  # 362

OUT = R / 'public' / 'anim' / 'agent-failure-recovery'
dims = {}


def scene_booking_recovery_layers():
    sc = Scene(bi('Retry, resume and undo without duplicates',
                  '重试、续跑与补偿：消除重复与遗留副作用'), h=256)

    # Top 5-step booking chain (x=16..384, 5 boxes of w=64, gap=12)
    steps_ui = [
        ('st0', 'stt0', 16, bi('Search', '搜索')),
        ('st1', 'stt1', 92, bi('Seat', '留座')),
        ('st2', 'stt2', 168, bi('Room', '留房')),
        ('st3', 'stt3', 244, bi('Charge', '扣款')),
        ('st4', 'stt4', 320, bi('Confirm', '确认')),
    ]
    for bid, tid, xx, label in steps_ui:
        sc.rect(bid, xx, 12, 64, 30, fill='#172136', stroke=BLUE, sw=1.5, rx=5, o=0)
        sc.text(tid, xx + 32, 32, label, size=13, color=WHITE, weight=600, o=0)
    for i in range(4):
        xL = 16 + 64 + i * 76
        sc.arrow(f'sa-{i}', xL + 1, 27, xL + 11, 27, color=DIM, sw=1.6, o=0)

    # Four cumulative policy rows (y=64, 104, 144, 184)
    rows_ui = [
        ('A', 64, bi('Plain retry', '普通重试'), sA,
         bi(f'{sA["dup"]} dup · {sA["leak"]} leak', f'重复{sA["dup"]} · 遗留{sA["leak"]}')),
        ('B', 104, bi('+ Key', '+ 幂等键'), sB,
         bi(f'0 dup · {sB["leak"]} leak', f'重复 0 · 遗留{sB["leak"]}')),
        ('C', 144, bi('+ Savepoint', '+ 检查点'), sC,
         bi(f'{sC["calls"]:.2f} calls/job ↓', f'降至每单 {sC["calls"]:.2f} 次调用')),
        ('D', 184, bi('+ Undo saga', '+ 补偿撤销'), sD,
         bi(f'0 dup · 0 leak · {sD["succ"]:.1f}% ✓', f'0重复 · 0遗留 · {sD["succ"]:.1f}% ✓')),
    ]
    bx0 = 108
    for tag, yy, lbl, st, val_txt in rows_ui:
        sc.text(f'rl-{tag}', 98, yy + 19, lbl, size=13, color=WHITE, anchor='end', weight=600, o=0)
        dw = max(2, round(st['dup'] / max_dup * 110))
        lw = max(2, round(st['leak'] / max_leak * 68))
        sc.rect(f'bd-{tag}', bx0, yy + 2, dw, 11, fill=RED, rx=2, o=0)
        sc.rect(f'bl-{tag}', bx0, yy + 15, lw, 11, fill=PURPLE, rx=2, o=0)
        sc.text(f'rv-{tag}', 228, yy + 19, val_txt, size=13, color=WHITE, anchor='start', weight=600, o=0)

    # Legend at bottom (y=232)
    sc.rect('kd', 62, 222, 12, 10, fill=RED, rx=2, o=0)
    sc.text('kdt', 80, 232, bi('Duplicate effect', '重复扣款/保留'), size=13, color=GREY, anchor='start', o=0)
    sc.rect('kl', 218, 222, 12, 10, fill=PURPLE, rx=2, o=0)
    sc.text('klt', 236, 232, bi('Leaked hold', '失败遗留占用'), size=13, color=GREY, anchor='start', o=0)

    # Step 1: Plain retry & restart from step 1
    s1 = {'rl-A': {'o': 1, 'fill': YELLOW}, 'bd-A': {'o': 1}, 'bl-A': {'o': 1},
          'rv-A': {'o': 1, 'fill': YELLOW},
          'kd': {'o': 1}, 'kdt': {'o': 1}, 'kl': {'o': 1}, 'klt': {'o': 1}}
    for bid, tid, _, _ in steps_ui:
        s1[bid] = {'o': 1, 'stroke': YELLOW if bid == 'st3' else BLUE}
        s1[tid] = {'o': 1}
    for i in range(4):
        s1[f'sa-{i}'] = {'o': 1}
    sc.change(bi(f'Across {JOBS} made-up five-step bookings, plain retries cause {sA["dup"]} duplicate actions and leave {sA["leak"]} holds stranded.',
                 f'在 {JOBS} 次虚构的五步预订中，普通重试与从头重启造成 {sA["dup"]} 次重复操作，并留下 {sA["leak"]} 个未清理占用。'), s1)

    # Step 2: Add idempotency keys -> duplicates drop 2697 -> 0
    sc.change(bi(f'Attaching an idempotency key per step replays stored receipts after lost replies, cutting duplicate effects from {sA["dup"]} to {sB["dup"]}.',
                 f'为每步附上幂等键后，回复丢失时的重试只会重放已存收据，重复副作用从 {sA["dup"]} 彻底降为 {sB["dup"]}。'), {
        'rl-A': {'fill': WHITE}, 'rv-A': {'fill': RED},
        'st3': {'stroke': YELLOW},
        'rl-B': {'o': 1, 'fill': YELLOW},
        'bd-B': {'o': 0.25}, 'bl-B': {'o': 1},
        'rv-B': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Add checkpoint resume -> calls/job drop 6.49 -> 5.99
    sc.change(bi(f'Saving a checkpoint after each step lets crashes resume instead of restarting at step one, trimming calls per job from {sB["calls"]:.2f} to {sC["calls"]:.2f}.',
                 f'每步完成后保存检查点，崩溃重启时无需回到第一步，每单平均调用从 {sB["calls"]:.2f} 次降至 {sC["calls"]:.2f} 次。'), {
        'st3': {'stroke': BLUE}, 'st1': {'stroke': YELLOW},
        'rl-B': {'fill': WHITE}, 'rv-B': {'fill': WHITE},
        'rl-C': {'o': 1, 'fill': YELLOW},
        'bd-C': {'o': 0.25}, 'bl-C': {'o': 1},
        'rv-C': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Add saga compensation -> leaked holds drop 290 -> 0 (success 94.3%, capped by 5% sold-out rooms)
    sc.change(bi(f'When a sold-out room blocks completion, compensating actions release earlier holds, dropping stranded effects from {sC["leak"]} to {sD["leak"]} ({sD["succ"]:.1f}% finish).',
                 f'遇到满房等永久失败时，反向补偿动作会释放先前锁定的座位，把遗留占用从 {sC["leak"]} 清零（成功率 {sD["succ"]:.1f}%）。'), {
        'st1': {'stroke': YELLOW}, 'st2': {'stroke': RED},
        'rl-C': {'fill': WHITE}, 'rv-C': {'fill': BLUE},
        'rl-D': {'o': 1, 'fill': YELLOW},
        'bd-D': {'o': 0.25}, 'bl-D': {'o': 0.25},
        'rv-D': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Lesson
    sc.change(bi('In this synthetic run, keys stop double charges, checkpoints skip finished steps, and compensation cleans up jobs that cannot finish.',
                 '在这个合成模拟里，幂等键防重复执行，检查点省去重头再来，补偿机制则在无法完成时把半途现场打扫干净。'), {
        'st1': {'stroke': TEAL}, 'st2': {'stroke': BLUE},
        'rl-D': {'fill': TEAL}, 'rv-D': {'fill': TEAL},
    })

    return sc


dims['booking-recovery-layers'] = scene_booking_recovery_layers().write(OUT, 'booking-recovery-layers')
print(json.dumps(dims))
