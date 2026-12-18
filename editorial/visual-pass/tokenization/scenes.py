import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('tokenization')
demo_out = ns['demo']()

lex = demo_out['dictionary']
c_02 = float(lex['研究'])
c_03 = float(lex['研究生'])
c_24 = float(lex['生命'])
c_34 = float(lex['命'])

c_greedy = float(demo_out['segmentations']['longest']['total_cost'])
c_opt = float(demo_out['segmentations']['optimal']['total_cost'])

OUT = R / 'public' / 'anim' / 'tokenization'
dims = {}


def scene_greedy_vs_optimal_segmentation():
    sc = Scene(bi('Why the longest first word can cost more',
                  '为什么贪心选最长首词反而总代价更高'), h=260)

    pxs = [60, 130, 200, 270, 340]
    chars = ['研', '究', '生', '命']

    for i, ch in enumerate(chars):
        sc.rect(f'ch{i}', pxs[i] + 9, 78, 52, 34, fill='#182338', stroke=BLUE, sw=1.5, rx=5, o=0)
        sc.text(f'ct{i}', pxs[i] + 35, 100, ch, size=15, color=WHITE, weight=700, o=0)

    # Sliding cut line (starts at boundary 3 = 270, moves to boundary 2 = 200)
    sc.line('cut', pxs[3], 66, pxs[3], 124, stroke=RED, width=2.8, dash='4 3', o=0)

    # Top arcs: greedy longest match (0->3: 0.5, 3->4: 4)
    sc.path('arc-03', f'M {pxs[0]} 74 Q 165 20 {pxs[3]} 74', stroke=RED, width=2.2, o=0)
    sc.text('lbl-03', 165, 38, fmt(c_03), size=13, color=RED, weight=700, o=0)

    sc.path('arc-34', f'M {pxs[3]} 74 Q 305 38 {pxs[4]} 74', stroke=RED, width=2.2, o=0)
    sc.text('lbl-34', 305, 46, f'+{fmt(c_34)}', size=13, color=RED, weight=700, o=0)

    # Bottom arcs: optimal DP path (0->2: 1, 2->4: 1)
    sc.path('arc-02', f'M {pxs[0]} 116 Q 130 154 {pxs[2]} 116', stroke=TEAL, width=2.4, o=0)
    sc.text('lbl-02', 130, 152, fmt(c_02), size=13, color=TEAL, weight=700, o=0)

    sc.path('arc-24', f'M {pxs[2]} 116 Q 270 154 {pxs[4]} 116', stroke=TEAL, width=2.4, o=0)
    sc.text('lbl-24', 270, 152, f'+{fmt(c_24)}', size=13, color=TEAL, weight=700, o=0)

    # Live total cost bar (0 to 5 scale)
    bx, max_w = 146, 210

    def W_c(val):
        return val / 5.0 * max_w

    sc.text('cost-lbl', 136, 191,
            bi(f'cost: {fmt(c_03)}', f'总代价：{fmt(c_03)}'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('cost-guide', bx, 175, max_w, 22, fill='none', stroke=DIM, sw=1.2, dash='3 3', rx=3, o=0)
    sc.rect('cost-bar', bx, 175, 0, 22, fill=RED, rx=3, o=0)
    sc.line('greedy-mark', bx + W_c(c_greedy), 170, bx + W_c(c_greedy), 202,
            stroke=RED, width=1.6, dash='3 3', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 216, 364, 34, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('bt', 200, 238,
            bi('Lowest total cost beats the longest first match',
               '全局总代价最小优于贪心抢占最长的首词'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: 4 characters with no spaces
    s1 = {}
    for i in range(4):
        s1[f'ch{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'ct{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In this supplied dictionary example, 4 Chinese characters have no spaces to mark where one word ends.',
                 '在这个给定词典例子里，连续 4 个汉字之间没有空格标出词的边界。'), s1)

    # Step 2: Greedy longest match takes 0->3 (研究生, cost 0.5)
    s2 = {
        'cut': {'o': 1, 'stroke': YELLOW},
        'arc-03': {'o': 1, 'stroke': YELLOW},
        'lbl-03': {'o': 1, 'fill': YELLOW},
        'cost-guide': {'o': 1},
        'cost-lbl': {'o': 1, 'fill': YELLOW},
        'cost-bar': {'o': 1, 'width': W_c(c_03), 'fill': YELLOW},
    }
    for i in range(4):
        s2[f'ch{i}'] = {'stroke': BLUE}
        s2[f'ct{i}'] = {'fill': WHITE}
    sc.change(bi(f'Longest matching grabs the first 3 characters right away because they form a dictionary word with low cost {fmt(c_03)}.',
                 f'最长匹配立刻抢走前 3 个字，因为它们在词典里组成一个代价仅 {fmt(c_03)} 的词。'), s2)

    # Step 3: Leftover 3->4 (命, cost 4) pushes greedy cost to 4.5
    sc.change(bi(f'That cut leaves the last character alone with cost {fmt(c_34)}, pushing the greedy path total up to {fmt(c_greedy)}.',
                 f'这一刀把最后一个字孤立出来（代价 {fmt(c_34)}），令贪心路径总代价飙到 {fmt(c_greedy)}。'), {
        'cut': {'stroke': RED},
        'arc-03': {'stroke': RED}, 'lbl-03': {'fill': RED},
        'arc-34': {'o': 1, 'stroke': YELLOW},
        'lbl-34': {'o': 1, 'fill': YELLOW},
        'cost-lbl': {'text': bi(f'greedy: {fmt(c_greedy)} ✗', f'贪心：{fmt(c_greedy)} ✗'), 'fill': YELLOW},
        'cost-bar': {'width': W_c(c_greedy), 'fill': YELLOW},
    })

    # Step 4: DP slides cut back to boundary 2 -> 研究 | 生命 (1 + 1 = 2)
    sc.change(bi(f'Checking every boundary slides the cut back to split into two halves: costs {fmt(c_02)} and {fmt(c_24)} shrink total cost to {fmt(c_opt)}.',
                 f'动态规划比较所有边界后把切分移到中间：两段代价 {fmt(c_02)} 加 {fmt(c_24)}，总代价缩至 {fmt(c_opt)}。'), {
        'arc-34': {'stroke': RED}, 'lbl-34': {'fill': RED},
        'greedy-mark': {'o': 1},
        'cut': {'x1': pxs[2], 'x2': pxs[2], 'stroke': YELLOW},
        'arc-02': {'o': 1, 'stroke': YELLOW}, 'lbl-02': {'o': 1, 'fill': YELLOW},
        'arc-24': {'o': 1, 'stroke': YELLOW}, 'lbl-24': {'o': 1, 'fill': YELLOW},
        'cost-lbl': {'text': bi(f'best: {fmt(c_opt)} ✓', f'最优：{fmt(c_opt)} ✓'), 'fill': YELLOW},
        'cost-bar': {'width': W_c(c_opt), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'In this small supplied dictionary, choosing the best whole path ({fmt(c_opt)}) beats a greedy first step ({fmt(c_greedy)}).',
                 f'在这个给定词典小例子里，按整条路径寻优（{fmt(c_opt)}）胜过只看第一步的贪心切分（{fmt(c_greedy)}）。'), {
        'cut': {'stroke': TEAL},
        'arc-02': {'stroke': TEAL}, 'lbl-02': {'fill': TEAL},
        'arc-24': {'stroke': TEAL}, 'lbl-24': {'fill': TEAL},
        'cost-lbl': {'fill': TEAL}, 'cost-bar': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('greedy-vs-optimal-segmentation', scene_greedy_vs_optimal_segmentation)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
