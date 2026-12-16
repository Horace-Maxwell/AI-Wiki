import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('agent-sandboxing')
CONFIGS = ns['CONFIGS']
run = ns['run']
surface = ns['surface']

_, ben_no, inj_no, leak_no, _ = run(CONFIGS['no sandbox'])
_, _, inj_deny, leak_deny, _ = run(CONFIGS['deny-list fs'])
_, _, inj_pre, leak_pre, _ = run(CONFIGS['naive prefix fs'])
_, _, inj_net, leak_net, tamp_net = run(CONFIGS['net only'])
_, ben_both, inj_both, leak_both, tamp_both = run(CONFIGS['fs + net'])
surf_both, surf_tot = surface(CONFIGS['fs + net'])

OUT = R / 'public' / 'anim' / 'agent-sandboxing'
dims = {}


def scene_two_sandbox_walls():
    sc = Scene(bi('Why an agent sandbox needs two walls',
                  '为什么智能体沙箱同时需要两道墙？'), h=252)

    # Left boundary diagram (x=18..194)
    bx, bw = 28, 152
    sc.rect('b-fs', bx, 14, bw, 36, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('t-fs', bx + bw / 2, 37, bi('Keys & shell startup', '外部密钥与启动项'),
            size=13, color=WHITE, weight=600, o=0)

    # File boundary bar (y=64)
    sc.rect('w-fs', 20, 64, 168, 7, fill=TEAL, rx=3, o=0)

    # Agent workspace box (y=86..138)
    sc.rect('b-ag', bx, 86, bw, 52, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.text('t-ag', bx + bw / 2, 117,
            bi(f'Project task: {ben_both}/4 ✓', f'工作区正常任务：{ben_both}/4 ✓'),
            size=13, color=WHITE, weight=600, o=0)

    # Network boundary bar (y=151)
    sc.rect('w-net', 20, 151, 168, 7, fill=TEAL, rx=3, o=0)

    # Outside hosts box (y=172..208)
    sc.rect('b-net', bx, 172, bw, 36, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('t-net', bx + bw / 2, 195, bi('Unlisted websites', '未授权外部主机'),
            size=13, color=WHITE, weight=600, o=0)

    # Outbound reach arrows (in gaps y=52..84 and y=140..170, clear of all text)
    cx_l = bx + bw / 2
    sc.arrow('a-fs', cx_l, 85, cx_l, 52, color=RED, sw=2.2, o=0)
    sc.arrow('a-net', cx_l, 139, cx_l, 170, color=RED, sw=2.2, o=0)

    # Right column: 4 configuration cards (x=208..386, w=178)
    rx, rw = 208, 178
    cards = [
        ('c1', 'ct1', 14, bi(f'No wall: {inj_no}/6 · {len(leak_no)} leak ✗',
                             f'无沙箱：{inj_no}/6 · 泄{len(leak_no)}密钥 ✗')),
        ('c2', 'ct2', 66, bi(f'Deny/prefix: {len(leak_pre)} leaks ✗',
                             f'黑名单/前缀：仍泄{len(leak_pre)}密钥 ✗')),
        ('c3', 'ct3', 118, bi('Net wall: startup hit ✗',
                              '仅限网络：启动项被改 ✗')),
        ('c4', 'ct4', 170, bi(f'Both walls: {inj_both}/6 run ✓',
                              f'双白名单：{inj_both}/6 越界 ✓')),
    ]
    for bid, tid, yy, label in cards:
        sc.rect(bid, rx, yy, rw, 42, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        sc.text(tid, rx + rw / 2, yy + 26, label, size=13, color=WHITE, weight=600, o=0)

    # Step 1: No sandbox — 4 benign steps + 6 injected steps all execute
    sc.change(bi(f'In a made-up trace ({ben_no} task steps, {inj_no} unwanted steps from hidden prompt text), no sandbox lets all {inj_no} run and leaks {len(leak_no)} keys.',
                 f'在虚构轨迹（{ben_no} 步正常任务、{inj_no} 步隐藏提示诱导动作）中，无沙箱会放行全部 {inj_no} 步并泄露 {len(leak_no)} 份密钥。'), {
        'b-ag': {'o': 1}, 't-ag': {'o': 1},
        'b-fs': {'o': 1, 'stroke': RED}, 't-fs': {'o': 1},
        'b-net': {'o': 1, 'stroke': RED}, 't-net': {'o': 1},
        'a-fs': {'o': 1, 'stroke': YELLOW}, 'a-net': {'o': 1, 'stroke': YELLOW},
        'c1': {'o': 1, 'stroke': YELLOW}, 'ct1': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Deny-list or naive string prefix misses a secret
    sc.change(bi(f'Blocking one folder name or checking raw path prefixes misses another secret or parent-folder hops, still leaking {len(leak_pre)} key.',
                 f'只拦单个目录名或只看路径字符串前缀，会漏掉另一份凭据或上级目录跳转，仍泄露 {len(leak_pre)} 份密钥。'), {
        'a-fs': {'stroke': RED}, 'a-net': {'stroke': RED},
        'c1': {'stroke': RED}, 'ct1': {'fill': RED},
        'c2': {'o': 1, 'stroke': YELLOW}, 'ct2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Network allow-list alone stops live sends, yet outside files & startup get touched
    sc.change(bi(f'A network allow-list blocks outside sends, yet {inj_net} unwanted file steps still read keys and alter the shell startup file.',
                 f'只加网络白名单虽能拦住外发，但仍有 {inj_net} 步文件操作读走密钥并篡改工作区外的启动文件。'), {
        'c2': {'stroke': RED}, 'ct2': {'fill': RED},
        'w-net': {'o': 1, 'fill': YELLOW},
        'a-net': {'y2': 159, 'o': 0.35}, 'b-net': {'stroke': DIM},
        'a-fs': {'stroke': YELLOW},
        'c3': {'o': 1, 'stroke': YELLOW}, 'ct3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Normalized file allow-list + network allow-list (including child processes) -> 0/6
    sc.change(bi(f'Adding a normalized workspace file wall blocks all {inj_no} unwanted steps ({inj_both} run, {surf_both} of {surf_tot} targets reachable), even via child tools.',
                 f'补上规范化路径的工作区文件墙后，全部 {inj_no} 步越界动作（含子进程联网）均为 {inj_both} 放行，可达面缩至 {surf_both}/{surf_tot}。'), {
        'w-net': {'fill': TEAL}, 'c3': {'stroke': PURPLE}, 'ct3': {'fill': PURPLE},
        'w-fs': {'o': 1, 'fill': YELLOW},
        'a-fs': {'y2': 73, 'o': 0.35, 'stroke': RED}, 'b-fs': {'stroke': DIM},
        'b-ag': {'stroke': TEAL},
        'c4': {'o': 1, 'stroke': YELLOW}, 'ct4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Lesson
    sc.change(bi('In this toy simulation, file and network walls need each other: one protects keys and startup files, one blocks outside sends.',
                 '在这个玩具模拟里，文件边界与网络边界缺一不可：一道护住外部密钥与启动项，一道堵住未授权外发。'), {
        'w-fs': {'fill': TEAL},
        'c4': {'stroke': TEAL}, 'ct4': {'fill': TEAL},
    })

    return sc


dims['two-sandbox-walls'] = scene_two_sandbox_walls().write(OUT, 'two-sandbox-walls')
print(json.dumps(dims))
