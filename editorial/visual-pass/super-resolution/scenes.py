import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('super-resolution')
p, train_hr, history = ns['train']()
test = ns['dataset'](8, 29)
low = ns['downsample'](test)
up, _ = ns['resize'](low)
pred, _ = ns['forward'](up, p)
target = ns['center_crop'](test)
nearest = ns['center_crop'](ns['resize'](low, kind='nearest')[0])
linear = ns['center_crop'](ns['resize'](low, kind='linear')[0])
cubic = ns['center_crop'](up)

m_near = ns['metrics'](nearest, target)
m_lin = ns['metrics'](linear, target)
m_cub = ns['metrics'](cubic, target)
m_net = ns['metrics'](pred, target)

# Extract one 8-pixel horizontal slice from test image 0, row 4
xs = list(range(8))
s_tgt = target[0, 4, :, 0]
s_near = nearest[0, 4, :, 0]
s_lin = linear[0, 4, :, 0]
s_cub = cubic[0, 4, :, 0]
s_net = pred[0, 4, :, 0]

p_near = float(m_near['psnr_from_global_mse'])
p_lin = float(m_lin['psnr_from_global_mse'])
p_cub = float(m_cub['psnr_from_global_mse'])
p_net = float(m_net['psnr_from_global_mse'])

OUT = R / 'public' / 'anim' / 'super-resolution'


def scene_enlargement_vs_learned_cnn():
    sc = Scene(bi('Can a trained network enlarge images better?',
                  '训练出的网络，放大得更好吗？'), h=304)

    # Top: 8-pixel slice comparison against dashed ground truth
    ax = Axes(sc, 'ax', x=48, y=26, w=328, h=118,
              xlim=(0, 7), ylim=(0.1, 0.7),
              xticks=[0, 2, 4, 6], yticks=[0.2, 0.4, 0.6],
              xlabel=bi('pixel along one row', '一行中的像素位置'),
              ylabel=bi('brightness', '亮度'), shown=False)

    sc.polyline('tgt-c', ax.pts(xs, s_tgt), stroke=TEAL, sw=1.8, dash='4 3', o=0)
    sc.polyline('est-c', ax.pts(xs, s_near), stroke=BLUE, sw=2.5, o=0)

    # Live PSNR bar (25..45 dB)
    BX, BW = 114, 198
    def bw(db):
        return max(4.0, BW * ((db - 25.0) / 20.0))

    sc.text('m-lbl', 18, 206, bi('Copy pixel', '复制像素'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.rect('m-tr', BX, 190, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('m-bar', BX, 190, bw(p_near), 22, fill=BLUE, rx=4, o=0)
    sc.text('m-val', BX + BW + 10, 206, f'{p_near:.1f} dB', size=13, fill=BLUE, anchor='start', weight=700, o=0)

    sc.text('note-t', 200, 232,
            bi('Score (dB) on 8 unseen pictures: higher is closer',
               '8 张新图的分数（dB）：越高越接近原图'),
            size=13, fill=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 248, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 271,
            bi('Here plain cubic still beats this network',
               '本例中，三次插值仍略胜这个网络'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Nearest neighbor -> 31.3 dB
    s1 = ax.show(1)
    s1.update({
        'tgt-c': {'o': 1}, 'est-c': {'o': 1, 'stroke': YELLOW},
        'm-lbl': {'o': 1, 'fill': YELLOW}, 'm-tr': {'o': 1}, 'm-bar': {'o': 1, 'fill': YELLOW}, 'm-val': {'o': 1, 'fill': YELLOW},
        'note-t': {'o': 1},
    })
    sc.change(
        bi(f"Made-up test: shrink 8 small pictures, then enlarge them. Copying the nearest pixel makes steps and scores {p_near:.1f} dB.",
           f"虚构测试：8 张小图缩小后再放大。直接复制最近的像素会出现台阶，得分 {p_near:.1f} dB。"),
        s1,
    )

    # Step 2: Linear interpolation -> 35.5 dB
    sc.change(
        bi(f"Blend neighbouring pixels along straight lines (linear): the curve moves toward the dashed original; {p_lin:.1f} dB.",
           f"用直线过渡相邻像素（线性插值）：曲线靠近虚线原图，得分升到 {p_lin:.1f} dB。"),
        {
            'est-c': {'points': pts_str(ax.pts(xs, s_lin)), 'stroke': YELLOW},
            'm-lbl': {'text': bi('Linear', '线性插值'), 'fill': YELLOW},
            'm-bar': {'width': bw(p_lin), 'fill': YELLOW},
            'm-val': {'text': f'{p_lin:.1f} dB', 'fill': YELLOW},
        },
    )

    # Step 3: Cubic interpolation -> 41.3 dB
    sc.change(
        bi(f"Fit smoother curves through more neighbours (cubic): the line nearly covers the original, scoring {p_cub:.1f} dB.",
           f"用更多邻居拟合平滑曲线（三次插值）：几乎与原图重合，得分 {p_cub:.1f} dB。"),
        {
            'est-c': {'points': pts_str(ax.pts(xs, s_cub)), 'stroke': YELLOW},
            'm-lbl': {'text': bi('Cubic', '三次插值'), 'fill': YELLOW},
            'm-bar': {'width': bw(p_cub), 'fill': YELLOW},
            'm-val': {'text': f'{p_cub:.1f} dB', 'fill': YELLOW},
        },
    )

    # Step 4: Learned 157-parameter CNN -> 41.2 dB (slightly below cubic!)
    sc.change(
        bi(f"Now a small trained network: it scores {p_net:.1f} dB, very close, but a little below cubic's {p_cub:.1f} dB.",
           f"换成训练好的小型网络：得分 {p_net:.1f} dB，很接近，但略低于三次插值的 {p_cub:.1f} dB。"),
        {
            'est-c': {'points': pts_str(ax.pts(xs, s_net)), 'stroke': YELLOW},
            'm-lbl': {'text': bi('Network', '小型网络'), 'fill': YELLOW},
            'm-bar': {'width': bw(p_net), 'fill': YELLOW},
            'm-val': {'text': f'{p_net:.1f} dB', 'fill': YELLOW},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi("In this small test with smooth pictures, training did not beat plain cubic enlargement. Always compare with simple methods.",
           "在这组平滑小图的测试里，训练出的网络没胜过普通的三次插值。要和简单方法比一比。"),
        {
            'est-c': {'stroke': PURPLE},
            'm-lbl': {'fill': PURPLE}, 'm-bar': {'fill': PURPLE}, 'm-val': {'fill': PURPLE},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'enlargement-vs-learned-cnn': scene_enlargement_vs_learned_cnn().write(OUT, 'enlargement-vs-learned-cnn')}
print(json.dumps(dims))
