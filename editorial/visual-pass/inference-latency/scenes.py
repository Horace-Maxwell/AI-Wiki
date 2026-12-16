import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('inference-latency')
step_s = ns['step_s']
prompt_toks = 512
out_toks = 256
decode_steps = out_toks - 1  # 255
ctx_toks = 1024

first_s, _ = step_s(prompt_toks, 0)
first_ms = round(first_s * 1000.0, 1)  # 23.9

batches = (1, 32, 64)
b_over = 128
rows = []
for b in batches:
    s, _ = step_s(b, b * ctx_toks)
    step_ms = round(s * 1000.0, 2)
    tok_s = int(round(b / s))
    req_ms = int(round(1000.0 * (first_s + decode_steps * s)))
    rows.append((b, step_ms, tok_s, req_ms))

_, step1_ms, tok1, req1 = rows[0]     # 7.27, 138, 1877
_, step32_ms, tok32, req32 = rows[1]  # 15.6, 2052, 4001
_, step64_ms, tok64, req64 = rows[2]  # 24.2, 2645, 6194

OUT = R / 'public' / 'anim' / 'inference-latency'
dims = {}


def scene_wait_vs_server_output():
    sc = Scene(bi('Batching trades user wait for total output',
                  '增大批大小用单人等待换全服产出'), h=212)

    x_lbl = 76
    x_wait = 84
    w_wait_max = 104.0
    x_div = 242
    x_out = 252
    w_out_max = 88.0
    bh = 24
    ys = [50, 104, 158]

    sc.text('hdr-wait', x_wait, 26,
            bi('One user waits (ms)', '单人等待（毫秒）'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)
    sc.text('hdr-out', x_out, 26,
            bi('Server tokens/s', '每秒总词元数'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)
    sc.line('div', x_div, 16, x_div, 192, color=DIM, sw=1.3, o=0)

    w_pre = 3.5  # visible cap representing the 23.9 ms prefill at start of each answer
    for (b, _, tok_s, req_ms), y in zip(rows, ys):
        ym = y + bh / 2 + 5
        lbl = bi('1 user', '1 位用户') if b == 1 else bi(f'{b} users', f'{b} 人同批')
        sc.text(f'lbl-{b}', x_lbl, ym, lbl, size=13, color=WHITE, anchor='end', weight=600, o=0)

        w_tot_wait = w_wait_max * (req_ms / req64)
        w_dec = max(1.0, w_tot_wait - w_pre)
        sc.rect(f'pre-{b}', x_wait, y, w_pre, bh, fill=BLUE, rx=2, o=0)
        sc.rect(f'dec-{b}', x_wait + w_pre, y, 0, bh, fill=RED, rx=2, o=0)
        sc.text(f'val-w-{b}', x_wait + w_tot_wait + 6, ym, f'{req_ms:,}',
                size=13, color=RED, anchor='start', weight=700, o=0)

        w_tok = w_out_max * (tok_s / tok64)
        sc.rect(f'out-{b}', x_out, y, 0, bh, fill=TEAL, rx=2, o=0)
        sc.text(f'val-o-{b}', x_out + w_tok + 6, ym, f'{tok_s:,}',
                size=13, color=TEAL, anchor='start', weight=700, o=0)

    sc.text('pre-note', x_wait, 91,
            bi(f'first token: {first_ms} ms', f'首个词元：{first_ms} 毫秒'),
            size=13, color=YELLOW, anchor='start', weight=600, o=0)

    def w_dec_for(req_ms):
        return w_wait_max * (req_ms / req64) - w_pre

    # Step 1: First-token prefill for 1 user (23.9 ms)
    sc.change(bi(f'In this made-up model, reading a {prompt_toks}-token prompt to write the first token takes {first_ms} ms when no queue waits ahead.',
                 f'在这个虚构模型里，空队列下读完 {prompt_toks} 词元提示并写出首个词元需 {first_ms} 毫秒。'), {
        'hdr-wait': {'o': 1},
        'hdr-out': {'o': 1},
        'div': {'o': 1},
        'lbl-1': {'o': 1},
        'pre-1': {'o': 1, 'fill': YELLOW},
        'pre-note': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: 255 decode steps dominate 1 user's wait (1,877 ms, 138 tokens/s)
    sc.change(bi(f'Writing the next {decode_steps} tokens one by one at {step1_ms:.2f} ms each dominates: one user waits {req1:,} ms, and output is {tok1} tokens/s.',
                 f'后续 {decode_steps} 个词元按每步 {step1_ms:.2f} 毫秒逐个写出，占了大头：单人等 {req1:,} 毫秒，全服每秒产 {tok1} 词元。'), {
        'pre-1': {'fill': BLUE},
        'pre-note': {'fill': GREY},
        'dec-1': {'o': 1, 'width': w_dec_for(req1), 'fill': YELLOW},
        'val-w-1': {'o': 1, 'fill': YELLOW},
        'out-1': {'o': 1, 'width': w_out_max * (tok1 / tok64), 'fill': YELLOW},
        'val-o-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Batch of 32 users -> 4,001 ms wait, 2,052 tokens/s
    sc.change(bi(f'Sharing each step across 32 users slows steps to {step32_ms:.2f} ms: each user waits {req32:,} ms, while output jumps to {tok32:,} tokens/s.',
                 f'每步同批服务 32 人会让单步慢到 {step32_ms:.2f} 毫秒：每人等待增至 {req32:,} 毫秒，全服跃升至每秒 {tok32:,} 词元。'), {
        'pre-note': {'o': 0},
        'dec-1': {'fill': RED},
        'val-w-1': {'fill': RED},
        'out-1': {'fill': TEAL},
        'val-o-1': {'fill': TEAL},
        'lbl-32': {'o': 1},
        'pre-32': {'o': 1},
        'dec-32': {'o': 1, 'width': w_dec_for(req32), 'fill': YELLOW},
        'val-w-32': {'o': 1, 'fill': YELLOW},
        'out-32': {'o': 1, 'width': w_out_max * (tok32 / tok64), 'fill': YELLOW},
        'val-o-32': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Batch of 64 users -> 6,194 ms wait, 2,645 tokens/s (128 overflows memory)
    sc.change(bi(f'At 64 users per step, each user waits {req64:,} ms for {tok64:,} tokens/s total; {b_over} users would overflow device memory.',
                 f'每步 64 人时，每人等 {req64:,} 毫秒，全服达每秒 {tok64:,} 词元；再翻到 {b_over} 人就会超出显存上限。'), {
        'dec-32': {'fill': RED},
        'val-w-32': {'fill': RED},
        'out-32': {'fill': TEAL},
        'val-o-32': {'fill': TEAL},
        'lbl-64': {'o': 1},
        'pre-64': {'o': 1},
        'dec-64': {'o': 1, 'width': w_dec_for(req64), 'fill': YELLOW},
        'val-w-64': {'o': 1, 'fill': YELLOW},
        'out-64': {'o': 1, 'width': w_out_max, 'fill': YELLOW},
        'val-o-64': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Step-by-step decoding sets most of a long answer\'s wait, and larger batches trade each user\'s speed for total server output.',
                 '长回答的时间主要花在逐步生成词元上；增大批大小是用每个人的等待换取整台服务器的总产出。'), {
        'dec-64': {'fill': RED},
        'val-w-64': {'fill': RED},
        'out-64': {'fill': TEAL},
        'val-o-64': {'fill': TEAL},
    })

    return sc


dims['wait-vs-server-output'] = scene_wait_vs_server_output().write(OUT, 'wait-vs-server-output')
print(json.dumps(dims))
