import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('stft')
d = ns['demo']()

x = np.array(d['samples'], dtype=float)
mag = np.array(d['magnitude'], dtype=float)   # shape (n_frames, 17)
starts = np.array(d['starts'], dtype=int)     # in padded coords; left = 16
# Frame indices in original signal: center = starts + 16 - 16 = starts
# Frame 3: start=24 -> covers samples 8..39 (pure 500 Hz)
# Frame 8: start=64 -> covers samples 48..79 (straddles boundary 64!)
# Frame 13: start=104 -> covers samples 88..119 (pure 2000 Hz)
f_early, f_mid, f_late = 3, 8, 13
m_early = mag[f_early]
m_mid = mag[f_mid]
m_late = mag[f_late]
m_start = mag[2]   # padded frame covering samples 0..31
assert starts[2] == 16
M_MAX = float(max(m_early.max(), m_mid.max(), m_late.max()))
unpadded_first = float(d['unpadded_first_input'])

OUT = R / 'public' / 'anim' / 'stft'


def scene_sliding_window_spectrum():
    sc = Scene(bi('Sliding a window shows when each tone plays',
                  '滑动分析窗：看清两个频率何时切换'), h=308)

    # Top panel: 128-sample signal (x=36..364, y=24..88)
    WX0, WW = 36, 328
    def sx(idx):
        return WX0 + (idx / 127.0) * WW

    sc.text('w-hdr', 18, 18, bi('Signal: 500 Hz (left) → 2000 Hz (right)', '信号：前半 500 Hz → 后半 2000 Hz'),
            size=13, fill=GREY, anchor='start', o=0)
    # Subsample 64 points for clean crisp polyline
    pts_w = [(sx(i), 56 - x[i] * 24) for i in range(0, 128, 2)]
    sc.polyline('sig', pts_w, stroke=BLUE, sw=1.6, o=0)
    sc.line('split', sx(64), 26, sx(64), 86, stroke=DIM, sw=1.2, dash='3 3', o=0)

    # Sliding 32-sample window highlight box (moves right in place!)
    win_w = (32 / 127.0) * WW
    sc.rect('win', sx(8), 26, win_w, 60, fill=YELLOW, fill_opacity=0.2, stroke=YELLOW, sw=1.8, rx=4, o=0)

    # Bottom panel: 17 frequency bins (0..4000 Hz, 250 Hz spacing) as live morphing bars!
    BASE_Y = 204
    MAX_H = 88.0
    sc.text('sp-hdr', 18, 108, bi('Pitches heard inside the window', '窗口里听到的各个频率'),
            size=13, fill=GREY, anchor='start', o=0)
    sc.line('sp-ax', 36, BASE_Y, 364, BASE_Y, stroke=GREY, sw=1.4, o=0)

    # 17 bars from x=42 to x=358
    BW = 14
    STEP = 19.0
    def bx(k):
        return 42 + k * STEP

    for k in range(17):
        h = MAX_H * (float(m_early[k]) / M_MAX)
        sc.rect(f'fb-{k}', bx(k), BASE_Y - h, BW, h, fill=TEAL if k in (2, 8) else BLUE, rx=2, o=0)

    # Frequency labels at 0, 500 Hz (k=2), 2000 Hz (k=8), 4000 Hz (k=16)
    sc.text('fl-2', bx(2) + BW / 2, BASE_Y + 17, '500 Hz', size=13, fill=TEAL, weight=700, o=0)
    sc.text('fl-8', bx(8) + BW / 2, BASE_Y + 17, '2000 Hz', size=13, fill=PURPLE, weight=700, o=0)
    sc.text('fl-16', bx(16) + BW / 2 - 12, BASE_Y + 17, '4000', size=13, fill=GREY, o=0)

    # Status readout
    sc.text('stat-t', 200, 241,
            bi('Window on first half → 500 Hz peak only',
               '窗口在前半段 → 只有 500 Hz 峰'),
            size=13, fill=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 252, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 275,
            bi('Here: windows show when; padding saves the ends',
               '本例：窗口指出何时变调，补零保住两端'),
            size=13, fill=YELLOW, weight=700, o=0)

    def spec_set(m_arr, hi_bins):
        u = {}
        for k in range(17):
            h = max(2.0, MAX_H * (float(m_arr[k]) / M_MAX))
            col = YELLOW if k in hi_bins else (TEAL if k == 2 else PURPLE if k == 8 else BLUE)
            u[f'fb-{k}'] = {'o': 1, 'y': BASE_Y - h, 'height': h, 'fill': col}
        return u

    # Step 1: Window in first half -> 500 Hz peak
    s1 = {
        'w-hdr': {'o': 1}, 'sig': {'o': 1}, 'split': {'o': 1}, 'win': {'o': 1, 'x': sx(8)},
        'sp-hdr': {'o': 1}, 'sp-ax': {'o': 1}, 'fl-2': {'o': 1}, 'fl-8': {'o': 1}, 'fl-16': {'o': 1},
        'stat-t': {'o': 1, 'fill': YELLOW},
    }
    s1.update(spec_set(m_early, {2}))
    sc.change(
        bi("Made-up sound: a low tone, then a high one. A short window looks at one slice, and its bars peak at 500 Hz.",
           "虚构声音：先低音、后高音。一个短窗口只看其中一段，频率柱的高峰在 500 Hz。"),
        s1,
    )

    # Step 2: Slide window onto boundary (samples 48..79) -> both peaks appear!
    s2 = {'win': {'x': sx(48)}, 'stat-t': {'text': bi('Window covers the change → both tones',
                                                      '窗口跨过切换点 → 两个音都有'), 'fill': YELLOW}}
    s2.update(spec_set(m_mid, {2, 8}))
    sc.change(
        bi("Slide the window over the change: it hears both tones, so there are peaks at both 500 Hz and 2000 Hz.",
           "把窗口滑到换音处：两个音都听到了，500 Hz 和 2000 Hz 各有一个峰。"),
        s2,
    )

    # Step 3: Slide window into second half (samples 88..119) -> 500 Hz drops, 2000 Hz spikes!
    s3 = {'win': {'x': sx(88)}, 'stat-t': {'text': bi('Window on second half → 2000 Hz peak only',
                                                      '窗口在后半段 → 只剩 2000 Hz 峰'), 'fill': YELLOW}}
    s3.update(spec_set(m_late, {8}))
    sc.change(
        bi("Slide on into the second half: the 500 Hz bar drops away and the 2000 Hz peak takes over.",
           "继续滑到后半段：500 Hz 柱落下去，只剩 2000 Hz 的峰。"),
        s3,
    )

    # Step 4: Reconstruction & padding check
    s4 = {
        'win': {'x': sx(0), 'stroke': RED, 'fill': RED},
        'stat-t': {'text': bi('With padding: rebuilt · Without: start lost',
                              '有补零：可还原 · 无补零：首点丢失'), 'fill': YELLOW},
    }
    s4.update(spec_set(m_start, set()))
    sc.change(
        bi("To rebuild the sound, the start must be covered too. Unless zeros are added before it, the very first value is lost.",
           "要还原声音，开头也得被覆盖到。如果不在开头前补零，第一个数值就会丢失。"),
        s4,
    )

    # Step 5: Takeaway
    sc.change(
        bi("In this example, sliding windows show when the tone changed. With padding and full spectra kept, the sound can be rebuilt.",
           "在这个例子里，滑动窗口能看出何时变调；补了零、保留完整频谱，声音就能还原。"),
        {
            'win': {'stroke': TEAL, 'fill': TEAL},
            'stat-t': {'fill': TEAL},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'sliding-window-spectrum': scene_sliding_window_spectrum().write(OUT, 'sliding-window-spectrum')}
print(json.dumps(dims))
