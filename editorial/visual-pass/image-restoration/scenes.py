import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('image-restoration')
res = ns['demo']()

psnr_obs = res['blurred_noisy']['psnr_from_global_mse']
psnr_quad = res['quadratic_prior']['psnr_from_global_mse']
psnr_plug = res['learned_plugin']['psnr_from_global_mse']
res_first, res_last = res['plugin_data_residual_first_last']

OUT = R / 'public' / 'anim' / 'image-restoration'
dims = {}


def scene_splitting_deblur():
    sc = Scene(bi('Alternating a blur step and a learned denoiser',
                  '交替执行数据步与学习去噪器的复原效果'), h=308)

    # Top: two-step splitting loop
    sc.rect('b-data', 36, 30, 134, 46, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
    sc.text('t-data', 103, 58, bi('Data step (H)', '数据步（逆模糊）'), size=13, color=BLUE, weight=700, o=0)

    sc.rect('b-den', 230, 30, 134, 46, fill='#172136', stroke=PURPLE, sw=1.6, rx=7, o=0)
    sc.text('t-den', 297, 58, bi('CNN denoiser', 'CNN 去噪器'), size=13, color=PURPLE, weight=700, o=0)

    sc.arrow('a-top', 172, 44, 226, 44, color=YELLOW, sw=2, o=0)
    sc.arrow('a-bot', 228, 62, 174, 62, color=YELLOW, sw=2, o=0)

    # Middle: PSNR comparison bars (scale 28 to 33 dB)
    bx, bw = 134, 186
    def bar_w(db):
        return max(6, (db - 28.0) / 5.0 * bw)

    rows = [
        ('obs', 108, bi('Blurred input', '模糊含噪输入'), BLUE, psnr_obs),
        ('quad', 148, bi('Smooth prior', '二次平滑先验'), RED, psnr_quad),
        ('plug', 188, bi('Learned plug-in', '学习去噪插件'), TEAL, psnr_plug),
    ]
    for k, y, lbl, col, val in rows:
        sc.text(f'{k}-l', 20, y + 14, lbl, size=13, color=WHITE, anchor='start', o=0)
        sc.rect(f'{k}-bg', bx, y, bw, 18, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
        sc.rect(f'{k}-b', bx, y, 4, 18, fill=col, rx=4, o=0)
        sc.text(f'{k}-v', bx + bw + 8, y + 14, f'{val:.2f} dB', size=13, color=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 238, 364, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bt', 200, 238 + 21 + 5,
            bi('Separate data fidelity from the prior; check both metrics',
               '把数据保真与图像先验分开，并分别核查两项误差'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Blurred noisy observation baseline (30.55 dB)
    sc.change(bi(f'In this 8-image synthetic deblurring test, the raw blurred and noisy input starts at {psnr_obs:.2f} dB PSNR.',
                 f'在这个 8 图合成去模糊测试里，原始模糊含噪输入的 PSNR 为 {psnr_obs:.2f} dB。'), {
        'obs-l': {'o': 1}, 'obs-bg': {'o': 1},
        'obs-b': {'o': 1, 'width': bar_w(psnr_obs), 'fill': YELLOW},
        'obs-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Fixed quadratic smoothness prior drops to 30.07 dB (worse!)
    sc.change(bi(f'A fixed quadratic smoothness prior solves its own objective but worsens clean-image error here, dropping PSNR to {psnr_quad:.2f} dB.',
                 f'固定二次平滑先验只求解自己的目标，在这里反而加大了与干净图像的误差，PSNR 降到 {psnr_quad:.2f} dB。'), {
        'obs-b': {'fill': BLUE}, 'obs-v': {'fill': BLUE},
        'quad-l': {'o': 1}, 'quad-bg': {'o': 1},
        'quad-b': {'o': 1, 'width': bar_w(psnr_quad), 'fill': YELLOW},
        'quad-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Splitting loop: exact FFT data step + learned residual CNN denoiser
    sc.change(bi('Splitting separates the blur inversion from the prior, alternating an exact data step with a trained CNN denoiser.',
                 '半二次分裂把逆模糊与先验拆开，交替执行精确数据步与训练好的 CNN 去噪器。'), {
        'quad-b': {'fill': RED}, 'quad-v': {'fill': RED},
        'b-data': {'o': 1, 'stroke': YELLOW}, 't-data': {'o': 1, 'fill': YELLOW},
        'b-den': {'o': 1, 'stroke': YELLOW}, 't-den': {'o': 1, 'fill': YELLOW},
        'a-top': {'o': 1}, 'a-bot': {'o': 1},
    })

    # Step 4: Learned plug-in reaches 32.11 dB after 12 iterations
    sc.change(bi(f'After 12 plug-in iterations, clean-image PSNR rises to {psnr_plug:.2f} dB, though the data residual ends slightly higher.',
                 f'经过 12 次插件迭代，干净图像 PSNR 升到 {psnr_plug:.2f} dB，但数据残差最后反而略高。'), {
        'b-data': {'stroke': BLUE}, 't-data': {'fill': BLUE},
        'b-den': {'stroke': PURPLE}, 't-den': {'fill': PURPLE},
        'a-top': {'stroke': GREY}, 'a-bot': {'stroke': GREY},
        'plug-l': {'o': 1}, 'plug-bg': {'o': 1},
        'plug-b': {'o': 1, 'width': bar_w(psnr_plug), 'fill': YELLOW},
        'plug-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small test, splitting lets a denoiser aid deblurring, yet image quality and measurement residual remain distinct checks.',
                 '在这个小测试里，分裂法让去噪器帮助去模糊，但图像质量与测量残差仍是两项不同指标。'), {
        'plug-b': {'fill': TEAL}, 'plug-v': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


name = 'splitting-deblur-comparison'
dims[name] = scene_splitting_deblur().write(OUT, name)
print(json.dumps(dims))
