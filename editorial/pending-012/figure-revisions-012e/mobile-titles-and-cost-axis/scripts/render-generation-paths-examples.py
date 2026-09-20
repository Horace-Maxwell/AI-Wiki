"""012e teaching figures from the identical bilingual MDX programs; no fallback."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, re, types
import numpy as np
R = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('shared', R/'scripts/render-codecs-metrics-examples.py')
shared = importlib.util.module_from_spec(spec); spec.loader.exec_module(shared)
audio = shared.audio
BLUE, TEAL, ORANGE = shared.BLUE, shared.TEAL, shared.ORANGE
bi, plot, series, bars = shared.bi, shared.plot, shared.series, shared.bars
TOPICS = ('classifier-free-guidance', 'latent-diffusion', 'diffusion-transformers', 'flow-matching', 'rectified-flow', 'consistency-models')

def compute(topic, production=False):
    if topic not in TOPICS: raise ValueError('Unknown topic')
    def path(lang): return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-012/drafts-012e/{topic}/{lang}.mdx')
    blocks = [re.findall(r'```python\n(.*?)\n```', path(l).read_text(), re.S) for l in ('en', 'zh')]
    if len(blocks[0]) != 1 or blocks[0] != blocks[1]: raise ValueError('One identical paired program required')
    code = blocks[0][0]+'\n'; m = types.ModuleType(topic); exec(compile(code, str(path('en')), 'exec'), m.__dict__)
    d = dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(), result=m.demo(), numbers={}, plots={}, bars={}, grids={}, scope='Original controlled computations from actual MDX; not image-generation benchmarks or full neural model reproductions.')
    r, p, b, n = d['result'], d['plots'], d['bars'], d['numbers']
    if topic == 'classifier-free-guidance':
        x = np.linspace(-3, 4, 113)
        p['density'] = plot(x, [series(str(s), np.exp(m.potential(x, s)-r[str(s)]['log_normalizer']), f's={s}', f's={s}', color) for s, color in [(0, BLUE), (1, TEAL), (7, ORANGE)]], [-3, 4, 0, .8], bi('Position x / fixed noise level', '位置x / 固定噪声级'), bi('Normalized density / inverse units', '归一化密度 / 单位的倒数'))
        b['variance'] = bars([bi(f's={s}', f's={s}') for s in (0, 1, 3, 7)], [r[str(s)]['variance'] for s in (0, 1, 3, 7)], [0, 1.2], bi('Fixed-time variance / squared units', '固定时间方差 / 平方单位'), [BLUE, TEAL, ORANGE, ORANGE])
        n.update(mean_s7=r['7']['mean'])
    elif topic == 'latent-diffusion':
        b['reconstruction'] = bars([bi(f'Rank {k}', f'秩{k}') for k in range(1, 5)], [r['reconstruction_squared_error_by_rank'][str(k)] for k in range(1, 5)], [0, 1.2], bi('Expected squared reconstruction error', '重建误差平方的期望'))
        b['scaling'] = bars([bi('Coordinate 1', '坐标1'), bi('Coordinate 2', '坐标2')], r['scaled_latent_variances'], [0, 2], bi('Scaled latent variance / average 1', '缩放后潜方差 / 平均为1'), [BLUE, TEAL])
        n.update(scale=r['scale'], wrong_covariance=r['wrong_scale_covariance_multiplier'], covariance_error=r['sample_covariance_error'])
    elif topic == 'diffusion-transformers':
        p['training'] = plot(range(0, 601, 100), [series('loss', r['readout_half_mse'], 'Noise readout', '噪声读出')], [0, 600, 0, .6], bi('Gradient update / step size 0.3', '梯度更新 / 步长0.3'), bi('Half mean squared error', '均方误差的一半'))
        p['cost'] = plot([1, 2, 3], [series('pairs', [np.log2(r['patch_cost'][str(k)]['attention_pairs']) for k in (8, 4, 2)], 'Attention pairs', '注意力配对', ORANGE)], [1, 3, 8, 16], bi('log2(32 / patch side) / 1,2,3', 'log2(32 / patch边长) / 1、2、3'), bi('log2(token pairs) / 8,12,16', 'log2(token配对数) / 8、12、16'))
        n.update(identity_error=r['identity_gate_error'], conditioning_effect=r['conditioning_effect'])
    elif topic == 'flow-matching':
        p['oracle'] = plot([2, 4, 6], [series('error', np.log10([r['oracle_errors'][str(k)] for k in (4, 16, 64)]), 'Analytic velocity', '解析速度')], [2, 6, -10, -4], bi('log2(RK4 steps) / 2,4,6', 'log2(RK4步数) / 2、4、6'), bi('log10(max position error)', 'log10(最大位置误差)'))
        p['fitted'] = plot([4, 6, 8], [series('error', [1000*r['fitted_errors'][str(k)] for k in (16, 64, 256)], 'Interpolated velocity', '插值速度', ORANGE)], [4, 8, 2.4, 2.5], bi('log2(RK4 steps) / 4,6,8', 'log2(RK4步数) / 4、6、8'), bi('1000 x max position error', '1000乘最大位置误差'))
        n.update(coefficient_error=r['coefficient_error'], irreducible_gap=r['cfm_minus_fm'][1], terminal_variance=r['terminal_variance'])
    elif topic == 'rectified-flow':
        p['errors'] = plot([0, 2, 4, 6], [series('original', [r['errors'][str(k)]['original'] for k in (1, 4, 16, 64)], 'Original field', '原始速度场'), series('reflow', [r['errors'][str(k)]['reflow'] for k in (1, 4, 16, 64)], 'Reflow field', 'reflow速度场', TEAL)], [0, 6, 0, 1.3], bi('log2(Euler steps) / 0,2,4,6', 'log2(Euler步数) / 0、2、4、6'), bi('Max position error / three probes', '最大位置误差 / 三个探针'))
        b['variance'] = bars([bi('Target', '目标'), bi('Original: one step', '原始场：一步'), bi('Reflow: one step', 'reflow：一步')], [r['endpoint_variance'], r['one_step_original_variance'], r['one_step_reflow_variance']], [0, .4], bi('Output variance / squared units', '输出方差 / 平方单位'), [TEAL, ORANGE, BLUE])
        n.update(original_cost=r['original_coupling_squared_cost'], rectified_cost=r['rectified_coupling_squared_cost'])
    else:
        b['variance'] = bars([bi('Clean data', '干净数据'), bi('Epsilon target', 'epsilon目标'), bi('Exact-teacher student', '精确教师的学生'), bi('Euler-teacher student', 'Euler教师的学生')], [r['data_variance'], r['epsilon_target_variance'], r['exact_teacher_moments'][1], r['euler_teacher_moments'][1]], [0, .4], bi('Variance / true terminal start', '方差 / 真实终端起点'), [BLUE, TEAL, TEAL, ORANGE])
        b['prior'] = bars([bi('True terminal: mean', '真实终端：均值'), bi('Standard prior: mean', '标准先验：均值')], [r['exact_teacher_moments'][0], r['standard_prior_moments'][0]], [0, .8], bi('Output mean / exact-teacher student', '输出均值 / 精确教师的学生'), [TEAL, ORANGE])
        n.update(exact_loss=r['exact_teacher_loss'][-1], euler_loss=r['euler_teacher_loss'][-1], wrong_noise_variance=r['wrong_noise_variance'])
    return audio.drawing.drawing.clean(d)

# Every panel states the calculation and its scope in both languages.
PANELS = {
'classifier-free-guidance': (
 ('Guidance changes the distribution', '引导改变分布'),
 ('Two Gaussian classes, equal prior; A=0.5, clean variance 0.25. Normalize each fixed-time density tilt by quadrature.', '两个高斯类别，先验相等；A=0.5，干净方差0.25。用数值积分归一化固定时间的密度倾斜。'),
 [('plot', 'density', 'A stronger tilt shifts the mass', '更强的倾斜移动概率质量'), ('bar', 'variance', 'The same example loses spread', '这个例子的分布随之收窄')],
 [('mean_s7', 'Mean at s=7', 's=7时的均值')],
 ('This is a fixed-time calculation, not a reverse sampler. It does not prove that all guided time marginals fit one diffusion process.', '这是固定时间的计算，没有运行反向采样器。它不证明所有引导后的时间边缘都能对应同一个扩散过程。')),
'latent-diffusion': (
 ('Compression leaves a floor', '压缩留下误差下限'),
 ('A four-dimensional Gaussian has covariance eigenvalues 4, 1, 0.09, 0.01. Keep the largest principal components.', '四维高斯的协方差特征值为4、1、0.09、0.01。保留最大的主成分。'),
 [('bar', 'reconstruction', 'Discarded variance cannot return', '丢弃的方差不会凭空回来'), ('bar', 'scaling', 'One scale is not whitening', '统一缩放不等于白化')],
 [('scale', 'Rank-2 scalar scale', '秩2的统一缩放系数'), ('wrong_covariance', 'Missing inverse scale: covariance factor', '漏掉逆缩放：协方差倍数'), ('covariance_error', '16384 draws: max covariance error', '16384次抽样：最大协方差误差')],
 ('Population PCA and an exact Gaussian latent chain isolate the codec limit. No perceptual autoencoder or image denoiser is trained.', '总体PCA和精确高斯潜链用于观察编解码器的限制。没有训练感知自编码器或图像去噪器。')),
'diffusion-transformers': (
 ('Smaller patches cost more', '更小的patch需要更多计算'),
 ('Train only 16 readout weights on 32 synthetic 4x4 images. The single-head transformer block stays fixed.', '在32张合成4×4图像上只训练16个读出权重。单头Transformer块保持固定。'),
 [('plot', 'training', 'The readout learns from fixed features', '读出层从固定特征中学习'), ('plot', 'cost', 'A separate 32x32 token calculation', '另算32×32输入的token成本')],
 [('identity_error', 'Zero gates: identity error', '门为零：恒等映射误差'), ('conditioning_effect', 'Changed label coordinate: max change', '改变标签坐标：最大变化')],
 ('Patch sides 8, 4, 2 give 16, 64, 256 tokens and 256, 4096, 65536 attention pairs. The second output channel is a zero control, not a learned variance.', 'patch边长8、4、2对应16、64、256个token，以及256、4096、65536次注意力配对。第二输出通道是零对照，不是学出的方差。')),
'flow-matching': (
 ('More steps cannot fix every error', '更多步数修不好所有误差'),
 ('Gaussian conditional paths; data mean 1.4, variance 0.49, residual noise 0.1. Fit 34 affine coefficients on 17 time nodes.', '高斯条件路径；数据均值1.4、方差0.49，残余噪声0.1。在17个时间节点拟合34个仿射系数。'),
 [('plot', 'oracle', 'Exact velocity: solver error shrinks', '精确速度：求解误差缩小'), ('plot', 'fitted', 'Time interpolation leaves an error', '时间插值留下误差')],
 [('coefficient_error', 'Max coefficient error at fitted nodes', '拟合节点的最大系数误差'), ('irreducible_gap', 'CFM minus marginal FM objective', 'CFM减边缘FM目标'), ('terminal_variance', 'Endpoint variance / data variance 0.49', '终点方差 / 数据方差0.49')],
 ('The two charts use different vertical scales. The fitted error stays near 0.00246 even with 256 steps; positive regression loss includes conditional uncertainty.', '两图纵轴尺度不同。256步时拟合场的误差仍约0.00246；正的回归损失包含条件不确定性。')),
'rectified-flow': (
 ('Straight pairs, curved flow', '配对直线不等于流轨迹直线'),
 ('Independent N(0,1) and N(2,0.36) endpoints define the first regression. Exact teacher pairs define reflow.', '独立的N(0,1)与N(2,0.36)端点定义首次回归。精确教师产生的配对再定义reflow。'),
 [('plot', 'errors', 'Compare the two velocity fields', '比较两个速度场'), ('bar', 'variance', 'One step may collapse the spread', '一步可能压掉全部方差')],
 [('original_cost', 'Independent coupling: squared cost', '独立耦合：平方成本'), ('rectified_cost', 'Rectified coupling: squared cost', '整流后耦合：平方成本')],
 ('One-step reflow is exact for this analytic one-dimensional Gaussian construction. The near-zero line is floating-point residue, not a universal one-step guarantee.', '一步reflow精确成立于这个一维高斯解析构造。近零曲线是浮点残差，不是一般模型的一步保证。')),
'consistency-models': (
 ('Small loss can hide teacher bias', '小损失可能藏着教师偏差'),
 ('Fit 16 affine coefficients with a stopped EMA target. Nine time levels span epsilon=0.1 to T=2; the boundary map is fixed.', '固定边界映射，使用停止梯度的EMA目标拟合16个仿射系数。九个时间级从epsilon=0.1到T=2。'),
 [('bar', 'variance', 'Both fit, but their variances differ', '都能拟合，方差却不同'), ('bar', 'prior', 'Changing the starting prior matters', '替换起点先验也有影响')],
 [('exact_loss', 'Final exact-teacher loss', '精确教师的最终损失'), ('euler_loss', 'Final Euler-teacher loss', 'Euler教师的最终损失'), ('wrong_noise_variance', 'Wrong multistep noise: variance', '多步加错噪声：方差')],
 ('The endpoint retains epsilon noise: target variance 0.37, not clean variance 0.36. Near-zero pair loss does not remove Euler teacher error or prior mismatch.', '终点保留epsilon噪声：目标方差是0.37，不是干净方差0.36。近零配对损失不能消除Euler教师误差或先验不匹配。'))}

def render(topic, d, zh, mobile):
    title, intro, panels, numbers, ending = PANELS[topic]
    c = audio.AudioFigure(360 if mobile else 640, title[zh], zh)
    c.parts[1] = c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。', '正文程序的原创受控计算，不是图像生成基准。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.', 'Original controlled computations from the article program; not image-generation benchmarks.')
    c.para(intro[zh])
    for kind, key, en, cn in panels:
        c.heading(en, cn)
        if kind == 'plot': c.chart(key, d['plots'][key])
        else: shared.draw_bars(c, key, d['bars'][key])
    for key, en, cn in numbers: c.number(d, key, en, cn)
    c.para(ending[zh])
    return c.finish()

def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--production', action='store_true'); args = parser.parse_args()
    for topic in TOPICS:
        d = compute(topic, args.production); folder = R/'public/examples/generative'/topic; folder.mkdir(parents=True, exist_ok=True)
        outputs = {folder/'data.json': json.dumps(d, ensure_ascii=False, indent=2, allow_nan=False)+'\n'}
        for lang in ('en', 'zh'):
            for mobile in (False, True): outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')] = render(topic, d, lang=='zh', mobile)
        for path, value in outputs.items():
            if path.exists():
                if path.read_text() != value: raise ValueError(f'Preserve prior output before replacement: {path}')
            else:
                with path.open('x') as f: f.write(value)
        print(topic+': four calculated SVG variants')
if __name__ == '__main__': main()
