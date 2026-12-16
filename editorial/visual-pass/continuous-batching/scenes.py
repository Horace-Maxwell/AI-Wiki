import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('continuous-batching')
out = [int(v) for v in ns['out'][:8]]  # [132, 96, 206, 67, 157, 129, 27, 113]
first4 = out[:4]
n_seats = len(first4)
G = max(first4)                        # 206
wasted = sum(G - v for v in first4)    # 323
idle_pct = int(round(100.0 * wasted / (n_seats * G)))  # 39

l_short = first4[3]                    # 67
l_mid1 = first4[1]                     # 96
l_mid2 = first4[0]                     # 132

OUT = R / 'public' / 'anim' / 'continuous-batching'
dims = {}


def scene_step_level_refill():
    sc = Scene(bi('Letting finished answers leave after any step',
                  '每走一步都允许完成的请求离开'), h=236)

    x0, w_tot = 24, 352
    scale = w_tot / G
    lh, gap = 13, 4

    # Top group: wait for whole batch
    sc.text('top-lbl', x0, 24,
            bi('Wait for whole batch', '等整批全部写完'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)
    sc.text('top-res', x0 + w_tot, 24,
            bi(f'✗ {idle_pct}% wasted', f'✗ {idle_pct}% 空转'),
            size=13, color=RED, anchor='end', weight=700, o=0)

    y_top = 34
    for i, ln in enumerate(first4):
        yi = y_top + i * (lh + gap)
        w_run = ln * scale
        sc.rect(f'st-run-{i}', x0, yi, w_run, lh, fill=BLUE, rx=2.5, o=0)
        if ln < G:
            sc.rect(f'st-idl-{i}', x0 + w_run + 1.5, yi, (G - ln) * scale - 1.5, lh,
                    fill=RED, fill_opacity=0.55, rx=2.5, o=0)
    sc.line('st-end', x0 + w_tot, y_top - 3, x0 + w_tot, y_top + 4 * lh + 3 * gap + 3,
            color=GREY, sw=1.5, dash='3 3', o=0)

    # Bottom group: continuous (step-by-step) batching
    sc.text('bot-lbl', x0, 128,
            bi('Continuous (step by step)', '连续批处理（每步进出）'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)
    sc.text('bot-res', x0 + w_tot, 128,
            bi('✓ seats refilled', '✓ 空位即刻补满'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    y_bot = 138
    for i, ln in enumerate(first4):
        yi = y_bot + i * (lh + gap)
        sc.rect(f'cb-run-{i}', x0, yi, ln * scale, lh, fill=BLUE, rx=2.5, o=0)

    # Refill blocks from out[4..7] entering freed seats at steps 67, 96, 132
    # Seat 3 frees at 67 -> out[4] (157) fills 67..206
    y_s3 = y_bot + 3 * (lh + gap)
    sc.rect('cb-new-s3', x0 + l_short * scale + 1.5, y_s3, 0, lh, fill=TEAL, rx=2.5, o=0)
    # Seat 1 frees at 96 -> out[5] (129) fills 96..206
    y_s1 = y_bot + 1 * (lh + gap)
    sc.rect('cb-new-s1', x0 + l_mid1 * scale + 1.5, y_s1, 0, lh, fill=TEAL, rx=2.5, o=0)
    # Seat 0 frees at 132 -> out[6] (27) fills 132..159, then out[7] (113) fills 159..206
    y_s0 = y_bot + 0 * (lh + gap)
    end_q6 = l_mid2 + out[6]
    sc.rect('cb-new-s0a', x0 + l_mid2 * scale + 1.5, y_s0, 0, lh, fill=TEAL, rx=2.5, o=0)
    sc.rect('cb-new-s0b', x0 + end_q6 * scale + 1.5, y_s0, 0, lh, fill=TEAL, rx=2.5, o=0)

    sc.line('cb-end', x0 + w_tot, y_bot - 3, x0 + w_tot, y_bot + 4 * lh + 3 * gap + 3,
            color=GREY, sw=1.5, dash='3 3', o=0)

    # Step axis labels at bottom
    sc.text('t-start', x0, 222, bi('step 0', '第 0 步'), size=13, color=GREY, anchor='start', o=0)
    sc.text('t-short', x0 + l_short * scale, 222, f'{l_short}', size=13, color=GREY, anchor='middle', o=0)
    sc.text('t-end', x0 + w_tot, 222, bi(f'step {G}', f'第 {G} 步'), size=13, color=GREY, anchor='end', o=0)

    # Step 1: Four answers of different lengths start on four GPU seats
    s1 = {'top-lbl': {'o': 1}, 'st-end': {'o': 1}, 't-start': {'o': 1}, 't-end': {'o': 1}}
    for i in range(n_seats):
        s1[f'st-run-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Four GPU seats write four answers from the simulation: {first4[0]}, {first4[1]}, {first4[2]}, and {first4[3]} tokens long, one token per step.',
                 f'四个 GPU 座位同时生成模拟中的四条回答，长度分别为 {first4[0]}、{first4[1]}、{first4[2]} 和 {first4[3]} 个词元。'), s1)

    # Step 2: Whole-batch scheduling traps shorter seats until step 206 (39% wasted)
    s2 = {'top-res': {'o': 1, 'fill': YELLOW}}
    for i in range(n_seats):
        s2[f'st-run-{i}'] = {'fill': BLUE}
        if first4[i] < G:
            s2[f'st-idl-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Waiting for the whole batch traps finished answers until step {G}, wasting {idle_pct}% of seat time.',
                 f'若等整批全部写完再返回，先写完的回答也要干等到第 {G} 步，浪费了 {idle_pct}% 的座位时间。'), s2)

    # Step 3: Continuous batching frees the 67-step seat immediately and refills it
    s3 = {'top-res': {'fill': RED}, 'bot-lbl': {'o': 1}, 'cb-end': {'o': 1},
          't-short': {'o': 1, 'fill': YELLOW},
          'cb-new-s3': {'o': 1, 'width': min(out[4], G - l_short) * scale - 1.5, 'fill': YELLOW}}
    for i in range(n_seats):
        if first4[i] < G:
            s3[f'st-idl-{i}'] = {'fill': RED}
        s3[f'cb-run-{i}'] = {'o': 1, 'fill': BLUE}
    sc.change(bi(f'With continuous batching, the {l_short}-step answer leaves right away, and a waiting request takes its seat at step {l_short}.',
                 f'改用连续批处理后，{l_short} 步的短回答一写完就离开，新请求在第 {l_short} 步立刻补进空位。'), s3)

    # Step 4: Seats freeing at steps 96 and 132 refill immediately too
    sc.change(bi(f'Seats freeing at steps {l_mid1} and {l_mid2} refill the same way, so waiting requests join right after each step.',
                 f'第 {l_mid1} 步和第 {l_mid2} 步腾出的座位也即刻补上新请求，不必等到整批结束。'), {
        't-short': {'fill': GREY},
        'cb-new-s3': {'fill': TEAL},
        'cb-new-s1': {'o': 1, 'width': min(out[5], G - l_mid1) * scale - 1.5, 'fill': YELLOW},
        'cb-new-s0a': {'o': 1, 'width': out[6] * scale - 1.5, 'fill': YELLOW},
        'cb-new-s0b': {'o': 1, 'width': min(out[7], G - end_q6) * scale - 1.5, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Re-forming the batch after every step lets short answers return early and keeps GPU seats busy whenever memory allows.',
                 '每走一步重新组批，既让短回答及时返回，也在显存允许时让 GPU 座位一直有活干。'), {
        'cb-new-s1': {'fill': TEAL},
        'cb-new-s0a': {'fill': TEAL},
        'cb-new-s0b': {'fill': TEAL},
        'bot-res': {'o': 1, 'fill': TEAL},
    })

    return sc


dims['step-level-refill'] = scene_step_level_refill().write(OUT, 'step-level-refill')
print(json.dumps(dims))
