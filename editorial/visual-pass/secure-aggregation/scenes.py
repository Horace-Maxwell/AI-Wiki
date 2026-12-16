import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('secure-aggregation')
np_mod = ns['np']
N = ns['N']
T = ns['T']
x = ns['x']
u2 = ns['u2']
decode = ns['decode']
naive_vec = decode(ns['naive'])
fixed_vec = decode(ns['fixed'])
idx = int(np_mod.argmin(naive_vec))

sum8 = round(float(sum(v[idx] for v in x.values())), 3)
garb7 = round(float(naive_vec[idx]), 1)
sum7 = round(float(fixed_vec[idx]), 3)
dropped_id = 4
n_surv = len(u2)

OUT = R / 'public' / 'anim' / 'secure-aggregation'
dims = {}


def scene_mask_cancel_and_dropout_repair():
    sc = Scene(bi('Masks cancel in the sum; shares fix dropouts',
                  '成对掩码求和抵消，秘密份额修复掉线'), h=252)

    cxs = [36 + i * 47 for i in range(N)]
    cy = 72
    bs = 28

    sc.text('hdr', 200, 26,
            bi(f'{N} clients with paired +mask / -mask', f'{N} 个客户端配对加减随机掩码'),
            size=13, fill=GREY, weight=700, o=0)

    for i in range(0, N, 2):
        x1, x2 = cxs[i], cxs[i + 1]
        xm = (x1 + x2) / 2
        sc.path(f'arc-{i}', f'M {x1} {cy - 15} Q {xm} {cy - 35} {x2} {cy - 15}',
                stroke=PURPLE, width=1.8, o=0)

    for i, cx in enumerate(cxs):
        u = i + 1
        sc.line(f'up-{u}', cx, cy + 15, 200, 168, stroke=DIM, width=1.3, o=0)
        sc.rect(f'cl-{u}', cx - bs / 2, cy - bs / 2, bs, bs,
                fill='#172642', stroke=BLUE, sw=1.8, rx=14, o=0)
        sc.text(f'ct-{u}', cx, cy + 5, f'{u}', size=13, fill=WHITE, weight=700, o=0)

    sc.rect('srv', 24, 170, 352, 54, fill='#172136', stroke=TEAL, sw=1.6, rx=8, o=0)
    sc.text('srv-top', 200, 192,
            bi('Server sees only the total (never single inputs)', '服务器只看到总和（看不到单个输入）'),
            size=13, fill=GREY, o=0)
    sc.text('srv-val', 200, 214,
            bi(f'All {N} report → total {sum8:.3f} ✓', f'{N} 个客户端均在线 → 总和 {sum8:.3f} ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: 8 clients mask their private updates with paired + / - masks
    s1 = {'hdr': {'o': 1}}
    for i in range(0, N, 2):
        s1[f'arc-{i}'] = {'o': 1, 'stroke': YELLOW}
    for u in range(1, N + 1):
        s1[f'cl-{u}'] = {'o': 1, 'stroke': YELLOW if u in (1, 2) else BLUE}
        s1[f'ct-{u}'] = {'o': 1}
    sc.change(bi('In this toy example, 8 clients each hide their update behind random masks. The masks come in pairs, one adding and one subtracting.',
                 '在这个玩具例子里，8 个客户端各用随机掩码藏起自己的更新。掩码成对出现，一个加、一个减。'), s1)

    # Step 2: All 8 report -> masks cancel, server gets exact sum
    s2 = {
        'srv': {'o': 1, 'stroke': YELLOW},
        'srv-top': {'o': 1},
        'srv-val': {'o': 1, 'fill': YELLOW},
    }
    for i in range(0, N, 2):
        s2[f'arc-{i}'] = {'stroke': PURPLE}
    for u in range(1, N + 1):
        s2[f'cl-{u}'] = {'stroke': BLUE}
        s2[f'up-{u}'] = {'o': 1, 'stroke': BLUE}
    sc.change(bi(f'When all 8 updates arrive, the masks cancel. For one of the six numbers in each update, the server gets the true total: {sum8:.3f}.',
                 f'8 份更新全部到达时，掩码相互抵消。对每份更新里的六个数之一，服务器得到真实总和：{sum8:.3f}。'), s2)

    # Step 3: Client 4 drops out -> orphan mask corrupts naive sum into -12340.9
    sc.change(bi(f'Client {dropped_id} drops out before sending. Its masks are left uncancelled, so that same number turns into garbage: {garb7:.1f}.',
                 f'客户端 {dropped_id} 在发送前掉线。它的掩码没人抵消，同一个数就变成了乱码：{garb7:.1f}。'), {
        'cl-4': {'fill': '#2a1c28', 'stroke': YELLOW},
        'ct-4': {'text': '✗', 'fill': YELLOW},
        'up-4': {'o': 0},
        'arc-2': {'stroke': YELLOW},
        'srv': {'stroke': YELLOW},
        'srv-val': {
            'text': bi(f'Client {dropped_id} drops → garbage {garb7:.1f} ✗',
                       f'客户端 {dropped_id} 掉线 → 乱码 {garb7:.1f} ✗'),
            'fill': YELLOW,
        },
    })

    # Step 4: T = 5 survivors contribute key shares to strip client 4's masks -> exact 7-client sum
    donors = u2[:T]
    s4 = {
        'cl-4': {'stroke': RED},
        'ct-4': {'fill': RED},
        'arc-2': {'stroke': GREY, 'o': 0.35},
        'srv': {'stroke': YELLOW},
        'srv-val': {
            'text': bi(f'{T} shares fix it: total of {n_surv} is {sum7:.3f} ✓',
                       f'{T} 份密钥碎片修复：{n_surv} 人总和 {sum7:.3f} ✓'),
            'fill': YELLOW,
        },
    }
    for u in donors:
        s4[f'cl-{u}'] = {'stroke': YELLOW}
        s4[f'up-{u}'] = {'stroke': YELLOW}
    sc.change(bi(f"{T} of the others give pieces (shares) of client {dropped_id}'s secret key. The server rebuilds it, removes its masks and gets the 7-client total, {sum7:.3f}.",
                 f'其他客户端中有 {T} 个交出客户端 {dropped_id} 秘密密钥的碎片（份额）。服务器重建密钥、去掉它的掩码，得到 7 个客户端的总和 {sum7:.3f}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'srv': {'stroke': TEAL},
        'srv-val': {'fill': TEAL},
    }
    for u in donors:
        s5[f'cl-{u}'] = {'stroke': BLUE}
        s5[f'up-{u}'] = {'stroke': BLUE}
    sc.change(bi('In this toy example, paired masks hide each update, and shares of the secret key let the server repair the total when a client drops out.',
                 '在这个玩具例子里，成对掩码藏住每份更新，密钥份额则让服务器在客户端掉线后修复总和。'), s5)

    return sc


dims['mask-cancel-and-dropout-repair'] = scene_mask_cancel_and_dropout_repair().write(
    OUT, 'mask-cancel-and-dropout-repair')
print(json.dumps(dims))
