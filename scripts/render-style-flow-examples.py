"""Compute 012c teaching figures from actual paired MDX; no prototype fallback."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, re, types
import numpy as np

R = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('shared', R/'scripts/render-codecs-metrics-examples.py')
shared = importlib.util.module_from_spec(spec); spec.loader.exec_module(shared)
audio = shared.audio
BLUE, TEAL, ORANGE = shared.BLUE, shared.TEAL, shared.ORANGE
bi, plot, series, bars = shared.bi, shared.plot, shared.series, shared.bars
TOPICS = ('normalizing-flows', 'realnvp', 'stylegan')


def compute(topic, production=False):
    if topic not in TOPICS: raise ValueError('Unknown topic')
    def path(lang):
        return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-012/drafts-012c/{topic}/{lang}.mdx')
    blocks = [re.findall(r'```python\n(.*?)\n```', path(l).read_text(), re.S) for l in ('en', 'zh')]
    if len(blocks[0]) != 1 or blocks[0] != blocks[1]: raise ValueError('One identical complete bilingual program required')
    code = blocks[0][0]+'\n'; m = types.ModuleType(topic)
    exec(compile(code, str(path('en')), 'exec'), m.__dict__)
    d = dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(), result=m.demo(), numbers={}, plots={}, bars={}, grids={},
             scope='Original synthetic computations from the actual article program; not image benchmarks.')
    result, n, p, b = d['result'], d['numbers'], d['plots'], d['bars']
    if topic == 'normalizing-flows':
        x = np.linspace(-4, 4, 81)
        theta = [.45, -.2]
        p['density'] = plot(x, [series('base', np.exp(-.5*x*x)/np.sqrt(2*np.pi), 'Standard Gaussian', '标准高斯', TEAL),
                                series('flow', np.exp(m.log_density(x, theta)), 'Sinh flow', 'Sinh流')],
                            [-4, 4, 0, .55], bi('Coordinate x / same measurement units', '坐标x / 相同测量单位'), bi('Density / probability per unit x', '密度 / 每单位x的概率'))
        z = np.linspace(-2, 2, 41)
        p['stretch'] = plot(z, [series('jacobian', np.exp(theta[1])*np.cosh(np.exp(theta[1])*z+theta[0]), 'Generating derivative', '生成导数')],
                            [-2, 2, 0, 3.5], bi('Latent z / generating direction', '潜变量z / 生成方向'), bi('dx/dz / positive volume multiplier', 'dx/dz / 正的体积倍率'))
        one = float(m.square_density([1])[0])
        b['branches'] = bars([bi('Positive preimage only', '仅正原像'), bi('Both preimages', '两个原像')], [one/2, one], [0, .3],
                             bi('Density at x=1 for X=Z squared', 'X=Z平方在x=1处的密度'), [ORANGE, BLUE])
        n.update(mu=result['fit'][0], rho=result['fit'][1], nll_initial=result['initial_nll'], nll_final=result['final_nll'])
    elif topic == 'realnvp':
        v = np.linspace(-2, 2, 41)
        curves = []
        for u, color in [(-1, TEAL), (0, BLUE), (1, ORANGE)]:
            params = np.zeros((4, 5)); params[0] = m.TEACHER[0]
            values = m.transform(np.column_stack([np.full(v.shape, u), v]), params)[0][:, 1]
            curves.append(series('u'+str(u), values, f'Copied u={u}', f'复制u={u}', color))
        p['coupling'] = plot(v, curves, [-2, 2, -2.3, 3.0], bi('Input v / u stays unchanged', '输入v / u保持不变'), bi('Output v prime / first teacher layer', '输出v′ / teacher第一层'))
        p['training'] = plot(np.arange(0, 601, 100), [series('nll', result['training_nll'], 'Training NLL', '训练NLL')],
                             [0, 600, 2.7, 3.3], bi('Adam update / learning rate 0.015', 'Adam更新 / 学习率0.015'), bi('Mean NLL / nats per 2D observation', '平均NLL / 每二维观测的nat'))
        b['generalization'] = bars([bi('Training: initial', '训练：初始'), bi('Training: final', '训练：最终'), bi('Held out: initial', '留出：初始'), bi('Held out: final', '留出：最终')],
                                   [result['training_nll'][0], result['training_nll'][-1], result['heldout_nll_initial'], result['heldout_nll_final']], [0, 3.5],
                                   bi('Mean NLL / lower is better', '平均NLL / 越低越好'), [BLUE, TEAL, BLUE, ORANGE])
        n.update(roundtrip=result['roundtrip_error'], cancellation=result['logdet_cancel_error'], heldout_delta=result['heldout_nll_final']-result['heldout_nll_initial'])
    else:
        rng = np.random.default_rng(1205)
        za, zb = rng.normal(size=(8, 2)), rng.normal(size=(8, 2))
        fixed = m.noise(10, 8); params = m.initial()
        base, a = m.forward(params, za, za, fixed)
        mixed, c = m.forward(params, za, zb, fixed)
        zero = m.forward(params, za, za, fixed, psi=0, anchor=[.1, -.2])[0]
        changed = m.forward(params, za, za, m.noise(11, 8), psi=0, anchor=[.1, -.2])[0]
        def signals(key, values, labels):
            lo = float(min(v.min() for v in values)); hi = float(max(v.max() for v in values)); pad = .15*(hi-lo)+.01
            p[key] = plot(range(8), [series(str(i), values[i][0], *labels[i], [BLUE, ORANGE][i]) for i in range(2)],
                           [0, 7, lo-pad, hi+pad], bi('Position / first of eight synthetic signals', '位置 / 八个合成信号中的第一个'), bi('Output amplitude / initial parameters', '输出幅度 / 初始参数'))
        difference = mixed[0]-base[0]
        bound = float(np.max(np.abs(difference)))*1.2
        p['mix'] = plot(range(8), [series('zero', np.zeros(8), 'No change', '没有变化', TEAL), series('difference', difference, 'A then B minus A then A', '先A后B减去两层均A', ORANGE)],
                        [0, 7, -bound, bound], bi('Position / first synthetic signal', '位置 / 第一个合成信号'), bi('Output difference / initial parameters', '输出差值 / 初始参数'))
        signals('noise', [zero, changed], [('Fixed noise', '固定噪声'), ('Resampled noise', '重新采样噪声')])
        w = m.demodulated_weights(np.ones((2, 2, 3)), [1, 1])
        b['variance'] = bars([bi('Independent inputs', '独立输入'), bi('Perfectly correlated', '完全相关')],
                            [float(np.sum(w[0]**2)), float(np.sum(w[0])**2)], [0, 6.5],
                            bi('Output variance / each input variance=1', '输出方差 / 各输入方差为1'), [TEAL, ORANGE])
        n.update(first_stage_error=float(np.max(np.abs(a['first']-c['first']))), mse_initial=result['supervised_mse_half'][0], mse_final=result['supervised_mse_half'][-1])
    return audio.drawing.drawing.clean(d)


def render(topic, d, zh, mobile):
    titles = {'normalizing-flows': ('Stretch, preserve mass', '拉伸样本，保住质量'), 'realnvp': ('Invertible is not well fitted', '可逆不等于拟合良好'), 'stylegan': ('Separate style and noise', '分清风格与噪声')}
    c = audio.AudioFigure(360 if mobile else 640, titles[topic][zh], zh)
    c.parts[1] = c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。', '正文程序的原创生成模型教学计算，不是图像基准。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.', 'Original generative-model teaching calculations from the article program; not image benchmarks.')
    def para(en, cn): c.para(c.choose(en, cn))
    def chart(k): c.chart(k, d['plots'][k])
    def bar(k): shared.draw_bars(c, k, d['bars'][k])
    def number(k, en, cn): c.number(d, k, en, cn)
    if topic == 'normalizing-flows':
        para('X=sinh(exp(rho) Z+mu), Z standard normal. The density plot uses mu=0.45, rho=-0.2.', 'X=sinh(exp(rho)Z+mu)，Z为标准正态。密度图使用mu=0.45、rho=-0.2。')
        c.heading('Density pays for stretching', '拉伸需要修正密度'); chart('density'); chart('stretch')
        para('The generating derivative divides density. Each density curve has total mass one on the whole real line, not only in this visible window.', '生成方向导数用于除密度。每条密度曲线在整条实数轴上的总质量为一，不是只在可见窗口内为一。')
        c.heading('A square folds two branches', '平方折叠了两个分支'); bar('branches')
        para('This is a separate noninvertible map X=Z squared. Ignoring negative Z loses half the mass.', '这是另一个不可逆映射X=Z平方。忽略负Z会漏掉一半质量。')
        c.heading('Check a finite-sample fit', '核对有限样本拟合')
        number('mu', 'Fitted mu / 128 samples', '拟合mu / 128个样本'); number('rho', 'Fitted rho', '拟合rho')
        number('nll_initial', 'Initial mean NLL', '初始平均NLL'); number('nll_final', 'Final mean NLL', '最终平均NLL')
        para('The fitted parameters match the analytic sample MLE, not necessarily the generating parameters.', '拟合参数与样本的解析MLE一致，不必等于生成参数。')
    elif topic == 'realnvp':
        para('Four alternating 2D coupling layers, twenty parameters. f encodes data into Gaussian noise.', '四个交替二维耦合层，二十个参数。f把数据编码为高斯噪声。')
        c.heading('Copy u, then scale and shift v', '复制u，再缩放和平移v'); chart('coupling')
        para('For any fixed u, each line has positive slope. Recompute s(u), t(u), then undo the shift and scale to recover v.', '固定u时，每条线的斜率为正。重新计算s(u)、t(u)，撤销平移和缩放即可恢复v。')
        c.heading('Training improves; held out worsens', '训练改善，留出变差'); chart('training'); bar('generalization')
        number('heldout_delta', 'Held-out NLL increase', '留出NLL增加量')
        para('Seed 1204: 128 training and 512 held-out points. No seed or early-stopping selection from held-out scores.', 'Seed1204：128训练点、512留出点。未按留出评分挑选种子或提前停止。')
        c.heading('Numerical inversion still works', '数值求逆仍然有效')
        number('roundtrip', 'Maximum round-trip error', '最大往返误差'); number('cancellation', 'Maximum logdet cancellation error', '最大logdet相消误差')
        para('These small errors verify tested calculations; they do not establish generalization.', '这些小误差核对被测计算，不能证明泛化。')
    else:
        para('Original 61-parameter 1D generator, not an image GAN. Curves use the same untrained parameters; no claim of learned semantic attributes.', '原创61参数一维生成器，不是图像GAN。曲线使用相同未训练参数，不据此宣称学到了语义属性。')
        c.heading('Replace only the later style', '只换后层风格'); chart('mix'); para('A difference plot reveals small changes; zero is the unchanged-output baseline.', '差值图展示微小变化；零线表示输出没有改变。'); number('first_stage_error', 'First-stage feature difference', '第一层特征差')
        c.heading('Zero truncation leaves noise', '零截断仍留下噪声'); chart('noise')
        para('Both runs have psi=0 and anchor=(0.1,-0.2). Styles are fixed; spatial noise changes.', '两次均为psi=0、anchor=(0.1,-0.2)。风格固定，空间噪声改变。')
        c.heading('Demodulation has an assumption', '解调带有假设'); bar('variance')
        para('Separate StyleGAN2 calculation: six all-one weights, unit input variances. Correlated inputs need not give unit output variance.', '独立的StyleGAN2算例：六个全一权重、各输入单位方差。相关输入未必得到单位输出方差。')
        c.heading('A separate supervised fit', '另一个监督拟合')
        number('mse_initial', 'Initial half MSE', '初始半MSE'); number('mse_final', 'Final half MSE', '最终半MSE')
        para('Eight teacher signals, 120 updates at rate 0.04. No discriminator or adversarial objective; not the parameters used in the curves above.', '八个teacher信号、120次更新、学习率0.04。无判别器或对抗目标；不是上方曲线使用的参数。')
    para('All values computed from the complete article program. See the text for assumptions and exercises.', '全部数值来自完整正文程序；假设与习题见正文。')
    return c.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--production', action='store_true'); args = parser.parse_args()
    for topic in TOPICS:
        d = compute(topic, args.production)
        folder = R/'public/examples/generative'/topic; folder.mkdir(parents=True, exist_ok=True)
        path = folder/'data.json'
        if path.exists():
            old = json.loads(path.read_text())
            if not audio.drawing.drawing.equivalent(d, old): raise ValueError('Archive prior numeric data before replacement')
            d = old
        else:
            with path.open('x') as out: json.dump(d, out, ensure_ascii=False, indent=2, allow_nan=False); out.write('\n')
        for lang in ('en', 'zh'):
            for mobile in (False, True):
                path = folder/(lang+('-mobile' if mobile else '')+'.svg'); svg = render(topic, d, lang=='zh', mobile)
                if path.exists():
                    if path.read_text() != svg: raise ValueError('Archive prior SVG before replacement')
                else:
                    with path.open('x') as out: out.write(svg)
        print(topic+': four computed SVG variants')


if __name__ == '__main__': main()
