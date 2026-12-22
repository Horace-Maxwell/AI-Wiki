import json, math, sys

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *


def finite_game(p, q):
    d = [pi / (pi + qi) if (pi + qi) > 0 else 0.5 for pi, qi in zip(p, q)]
    val = 0.0
    js = 0.0
    for pi, qi, di in zip(p, q, d):
        m = 0.5 * (pi + qi)
        if pi > 0:
            val += pi * math.log(di)
            js += 0.5 * pi * math.log(pi / m)
        if qi > 0:
            val += qi * math.log(qi / (pi + qi))
            js += 0.5 * qi * math.log(qi / m)
    return d, val + 0.0, js + 0.0


d_dis, v_dis, js_dis = finite_game([1.0, 0.0], [0.0, 1.0])
d_mis, v_mis, js_mis = finite_game([0.5, 0.5], [1.0, 0.0])
d_mat, v_mat, js_mat = finite_game([0.5, 0.5], [0.5, 0.5])

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'gans'
dims = {}


def scene_optimal_discriminator_js():
    sc = Scene(bi('How the best judge scores better fakes',
                  '假数据越像真的，最好的裁判怎么打分'), h=290)

    # Top banner
    sc.rect('hdr', 18, 10, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 29, bi('real p = (1, 0),  fake q = (0, 1)',
                                '真实 p = (1, 0)，生成 q = (0, 1)'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Left: two vertical bars for D*(1) and D*(2)
    base_y = 194.0
    max_h = 114.0
    bw = 52.0
    x0, x1 = 56.0, 144.0

    sc.line('base', 34, base_y, 220, base_y, stroke=GREY, width=1.4, o=0)
    sc.line('half', 34, base_y - 0.5 * max_h, 220, base_y - 0.5 * max_h,
            stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.text('hlbl', 36, base_y - 0.5 * max_h - 4, '0.5', size=13, fill=GREY, anchor='start', o=0)

    h0, h1 = max(3.0, d_dis[0] * max_h), max(3.0, d_dis[1] * max_h)
    sc.rect('b-0', x0, base_y - h0, bw, h0, fill=RED, rx=4, o=0)
    sc.text('v-0', x0 + bw / 2, base_y - h0 - 8, f'{d_dis[0]:.2f}', size=14, fill=RED, weight=700, o=0)
    sc.text('l-0', x0 + bw / 2, base_y + 18, bi('left', '左边'), size=13, fill=WHITE, weight=700, o=0)

    sc.rect('b-1', x1, base_y - h1, bw, h1, fill=BLUE, rx=4, o=0)
    sc.text('v-1', x1 + bw / 2, base_y - h1 - 8, f'{d_dis[1]:.2f}', size=14, fill=BLUE, weight=700, o=0)
    sc.text('l-1', x1 + bw / 2, base_y + 18, bi('right', '右边'), size=13, fill=WHITE, weight=700, o=0)

    # Right readout card (x=236..384)
    sc.rect('card', 236, 56, 148, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c-case', 310, 84, bi('no overlap', '毫无重叠'), size=14, fill=YELLOW, weight=700, o=0)
    sc.text('c-js', 310, 120, bi(f'JS = {js_dis:.2f}', f'JS = {js_dis:.2f}'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('c-val', 310, 156, bi(f'V* = {v_dis:.2f}', f'V* = {v_dis:.2f}'), size=13, fill=RED, weight=700, o=0)
    sc.text('c-note', 310, 190, bi('perfect split', '完全可分'), size=13, fill=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 242, 364, 32, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 263, bi('game score V* = −log 4 + 2 × JS',
                                 '博弈得分 V* = −log 4 + 2 × JS'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Disjoint support -> D* = (1.00, 0.00), JS = 0.69, V = 0.00
    s1 = {'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1},
          'base': {'o': 1}, 'half': {'o': 1}, 'hlbl': {'o': 1},
          'b-0': {'o': 1, 'fill': YELLOW}, 'v-0': {'o': 1, 'fill': YELLOW}, 'l-0': {'o': 1},
          'b-1': {'o': 1, 'fill': YELLOW}, 'v-1': {'o': 1, 'fill': YELLOW}, 'l-1': {'o': 1},
          'card': {'o': 1, 'stroke': YELLOW},
          'c-case': {'o': 1}, 'c-js': {'o': 1, 'fill': YELLOW},
          'c-val': {'o': 1, 'fill': YELLOW}, 'c-note': {'o': 1}}
    sc.change(bi('Real samples always fall left, fakes always right. The best judge (discriminator) rates “real” 1.00 on the left and 0.00 on the right.',
                 '真样本总落在左边，假样本总在右边。最好的裁判（判别器）给左边的“真实”分是 1.00，右边是 0.00。'), s1)

    # Step 2: Missing mode -> p=(0.5,0.5), q=(1,0) -> D*=(0.33, 1.00), JS=0.22, V=-0.95
    h0_m, h1_m = d_mis[0] * max_h, d_mis[1] * max_h
    sc.change(bi(f'New case: real splits half and half, every fake is left. The left rating is {d_mis[0]:.2f}; the difference score JS is {js_mis:.2f}.',
                 f'换一种情况：真样本左右各半，假样本全在左边。左边评分 {d_mis[0]:.2f}，两者差异分 JS 为 {js_mis:.2f}。'), {
        'htxt': {'text': bi('real p = (0.5, 0.5),  fake q = (1, 0)', '真实 p = (0.5, 0.5)，生成 q = (1, 0)'), 'fill': YELLOW},
        'b-0': {'y': base_y - h0_m, 'height': h0_m, 'fill': YELLOW},
        'v-0': {'y': base_y - h0_m - 8, 'text': f'{d_mis[0]:.2f}', 'fill': YELLOW},
        'b-1': {'y': base_y - h1_m, 'height': h1_m, 'fill': YELLOW},
        'v-1': {'y': base_y - h1_m - 8, 'text': f'{d_mis[1]:.2f}', 'fill': YELLOW},
        'c-case': {'text': bi('one side missed', '缺了一边'), 'fill': YELLOW},
        'c-js': {'text': bi(f'JS = {js_mis:.2f}', f'JS = {js_mis:.2f}'), 'fill': YELLOW},
        'c-val': {'text': bi(f'V* = {v_mis:.2f}', f'V* = {v_mis:.2f}'), 'fill': YELLOW},
        'c-note': {'text': bi('partial overlap', '部分重叠'), 'fill': GREY},
    })

    # Step 3: Matched -> p=q=(0.5,0.5) -> D*=(0.50, 0.50), JS=0.00, V=-1.39
    h0_t, h1_t = d_mat[0] * max_h, d_mat[1] * max_h
    sc.change(bi(f'Now fakes split half and half too. The judge can only say {d_mat[0]:.2f} on both sides, JS is zero and the game score V* is {v_mat:.2f}.',
                 f'现在假样本也左右各半。裁判两边都只能打 {d_mat[0]:.2f}，JS 为零，博弈得分 V* 为 {v_mat:.2f}。'), {
        'htxt': {'text': bi('matched: p = q = (0.5, 0.5)', '分布一致：p = q = (0.5, 0.5)'), 'fill': YELLOW},
        'b-0': {'y': base_y - h0_t, 'height': h0_t, 'fill': YELLOW},
        'v-0': {'y': base_y - h0_t - 8, 'text': f'{d_mat[0]:.2f}', 'fill': YELLOW},
        'b-1': {'y': base_y - h1_t, 'height': h1_t, 'fill': YELLOW},
        'v-1': {'y': base_y - h1_t - 8, 'text': f'{d_mat[1]:.2f}', 'fill': YELLOW},
        'card': {'stroke': TEAL},
        'c-case': {'text': bi('matched ✓', '分布一致 ✓'), 'fill': YELLOW},
        'c-js': {'text': bi(f'JS = {js_mat:.2f}', f'JS = {js_mat:.2f}'), 'fill': YELLOW},
        'c-val': {'text': bi(f'V* = {v_mat:.2f}', f'V* = {v_mat:.2f}'), 'fill': YELLOW},
        'c-note': {'text': bi('equals −log 4', '等于 −log 4'), 'fill': TEAL},
    })

    # Step 4: Takeaway
    sc.change(bi('So for a judge that can learn any rule and has learned the best one, the GAN game score measures how far fake data is from real (JS).',
                 '所以，当裁判不受限制并学到最优时，GAN 的博弈得分衡量的就是假数据和真数据差多远（JS）。'), {
        'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE},
        'b-0': {'fill': TEAL}, 'v-0': {'fill': TEAL},
        'b-1': {'fill': TEAL}, 'v-1': {'fill': TEAL},
        'c-case': {'fill': TEAL}, 'c-js': {'fill': TEAL}, 'c-val': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['optimal-discriminator-js'] = scene_optimal_discriminator_js().write(OUT, 'optimal-discriminator-js')
print(json.dumps(dims))
