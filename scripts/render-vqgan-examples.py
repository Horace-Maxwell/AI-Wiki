"""Compute original 012b SVGs from actual paired MDX; preserve prior outputs."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import re
import types
import numpy as np

R = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('shared', R/'scripts/render-codecs-metrics-examples.py')
shared = importlib.util.module_from_spec(spec); spec.loader.exec_module(shared)
audio = shared.audio
BLUE, TEAL, ORANGE = shared.BLUE, shared.TEAL, shared.ORANGE
bi, plot, series, bars = shared.bi, shared.plot, shared.series, shared.bars
TOPICS = ('vqvae', 'gans', 'gan-training', 'wgan')


def compute(topic, production=False):
    if topic not in TOPICS:
        raise ValueError('Unknown topic')
    def path(lang):
        return R/(f'src/content/articles/{lang}/{topic}.mdx' if production
                  else f'editorial/pending-012/drafts-012b/{topic}/{lang}.mdx')
    blocks = [re.findall(r'```python\n(.*?)\n```', path(l).read_text(), re.S) for l in ('en', 'zh')]
    if len(blocks[0]) != 1 or blocks[0] != blocks[1]:
        raise ValueError('One identical complete bilingual program required')
    code = blocks[0][0]+'\n'
    m = types.ModuleType(topic)
    exec(compile(code, str(path('en')), 'exec'), m.__dict__)
    d = dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(), result=m.demo(),
             numbers={}, plots={}, bars={}, grids={},
             scope='Original synthetic teaching calculations from actual MDX, not image benchmarks.')
    result, n, p, b = d['result'], d['numbers'], d['plots'], d['bars']
    if topic == 'vqvae':
        initial = m.forward(m.INITIAL)
        params, history = m.train()
        history = np.asarray(history)
        p['codes'] = plot(m.DATA, [series('encoder', initial['ze'], 'Encoder output', '编码器输出'),
                                   series('quantized', initial['quantized'], 'Selected code', '选中的码', ORANGE)],
                          [-1.4, 1.2, -1.2, 1.2], bi('Input x / six observations', '输入x / 六个观测'),
                          bi('Initial latent values / lines join observations', '初始潜变量 / 连线只连接观测点'))
        p['reconstruction'] = plot(history[::20, 0], [series('loss', history[::20, 2], 'Reconstruction', '重建误差')],
                                   [0, 400, 0, .02], bi('Full-batch step / every 20 steps', '全批更新步 / 每20步取点'),
                                   bi('Half mean squared error', '均方误差的一半'))
        delta = np.zeros(7); delta[0] = 1e-6
        hard = (m.forward(m.INITIAL+delta)['reconstruction']-m.forward(m.INITIAL-delta)['reconstruction'])/(2e-6)
        st = m.objective(m.INITIAL, beta=0)[1][0]
        b['gradient'] = bars([bi('Hard reconstruction / a', '硬重建 / 对a'), bi('ST reconstruction / a', '直通重建 / 对a')],
                             [hard, st], [-.1, .1], bi('Encoder slope derivative / beta=0', '编码器斜率导数 / beta=0'), [BLUE, ORANGE])
        b['prior'] = bars([bi('Empirical: code 0', '经验：码0'), bi('Empirical: code 1', '经验：码1'), bi('Empirical: code 2', '经验：码2'), bi('Uniform: each code', '均匀：每个码')],
                          [*result['prior'], 1/3], [0, .6], bi('Probability / same final codebook', '概率 / 同一最终码本'), [BLUE, ORANGE, BLUE, TEAL])
        n.update(perplexity=result['perplexity'], final_reconstruction=result['final_reconstruction'], st_slope=float(st))
    elif topic == 'gans':
        qs = np.linspace(.02, .98, 49)
        optimal = np.array([m.optimal_discriminator([.5, .5], [q, 1-q]) for q in qs])
        p['optimal-d'] = plot(qs, [series('first', optimal[:, 0], 'D at mode 0', '模式0处的D'), series('second', optimal[:, 1], 'D at mode 1', '模式1处的D', TEAL)],
                              [.02, .98, 0, 1], bi('Generated mass q0 / real p0=0.5', '生成质量q0 / 真实p0=0.5'), bi('Optimal real-class probability', '最优真实类别概率'))
        cases = result['finite_cases']
        b['js'] = bars([bi('Matched', '相同分布'), bi('One missing mode', '缺少一个模式'), bi('Disjoint', '支持不相交')],
                       [cases[k]['js'] for k in ['matched', 'missing_mode', 'disjoint']], [0, .75], bi('Jensen-Shannon divergence / nats', 'Jensen-Shannon散度 / nat'), [TEAL, BLUE, ORANGE])
        history = np.asarray(result['checkpoints'])
        for key, col, target, domain, en, zh in [('mean', 1, .5, [-.5, .8], 'Generated mean', '生成均值'), ('variance', 2, .48, [0, .7], 'Generated variance', '生成方差')]:
            p[key] = plot(history[:, 0], [series('model', history[:, col], en, zh), series('target', [target]*len(history), 'Target', '目标', ORANGE)],
                          [0, 2000, *domain], bi('GAN round / every 100 rounds', 'GAN轮次 / 每100轮取点'), bi(en, zh))
        n.update(final_mean=result['final_mean'], final_variance=result['final_variance'])
    elif topic == 'gan-training':
        trajectories = {k: m.trajectory(k) for k in ['simultaneous', 'alternating', 'damped']}
        labels = [('simultaneous', 'Simultaneous', '同时', ORANGE), ('alternating', 'Alternating', '交替', BLUE), ('damped', 'Damped', '阻尼', TEAL)]
        p['radius'] = plot(range(101), [series(k, np.linalg.norm(trajectories[k], axis=1), en, zh, color) for k, en, zh, color in labels],
                           [0, 100, 0, 1.7], bi('Update / eta=0.1, gamma=1', '更新步 / eta=0.1、gamma=1'), bi('Distance from equilibrium (0,0)', '到均衡(0,0)的距离'))
        state = trajectories['alternating']
        p['phase'] = plot(state[:, 0], [series('alternating', state[:, 1], 'Alternating path', '交替轨迹')],
                          [-1.1, 1.1, -1.1, 1.1], bi('Minimizer theta / points in time order', '最小化方theta / 按时间连线'), bi('Maximizer psi', '最大化方psi'))
        logits = np.linspace(-12, 12, 49)
        losses = m.logit_losses(logits)
        p['gradient'] = plot(logits, [series('minimax', abs(losses[2]), 'Minimax magnitude', 'Minimax幅度', ORANGE), series('ns', abs(losses[3]), 'Non-saturating magnitude', '非饱和幅度', TEAL)],
                             [-12, 12, 0, 1], bi('Fake sample logit / before chain factors', '假样本logit / 未乘链式因子'), bi('Absolute loss derivative', '损失导数绝对值'))
        modes = result['modes']
        b['coverage'] = bars([bi('Collapsed: valid mass', '坍塌：有效质量'), bi('Collapsed: coverage', '坍塌：总体覆盖'), bi('Rare: population coverage', '稀有：总体覆盖'), bi('Rare: expected, N=16', '稀有：N=16期望覆盖')],
                             [modes['collapsed']['valid_mass'], modes['collapsed']['population_coverage'], modes['rare_mode']['population_coverage'], modes['rare_mode']['expected_sample_coverage']],
                             [0, 1], bi('Fraction / two known real modes', '比例 / 两个已知真实模式'), [BLUE, ORANGE, BLUE, ORANGE])
        n.update(miss=modes['rare_mode']['miss_probability'][1], damped_radius=result['runs']['damped']['spectral_radius'])
    else:
        case = result['same_mean_example']
        p['certificate'] = plot(case['grid'], [series('potential', case['potential'], 'Optimal potential', '最优势函数')],
                                [-1, 1, -1.1, .1], bi('Location x / constant beyond endpoints', '位置x / 两端之外常值延拓'), bi('Critic score / slope magnitude at most 1', 'Critic评分 / 斜率绝对值不超过1'))
        d['grids']['coupling'] = dict(values=case['coupling'], rows=[-1, 1], columns=[0], flip=False, signed=False,
                                      xlabel=bi('Generated location', '生成位置'), ylabel=bi('Real location / transported mass', '真实位置 / 运输质量'))
        soft = result['soft_penalty']
        b['soft'] = bars([bi('True W1', '真实W1'), bi('Raw critic gap', '原始critic差值'), bi('Penalized maximum', '带罚最大化值')],
                         [soft['true_w1'], soft['gap'], soft['penalized']], [0, 2.4], bi('Theta=2, lambda=10 / linear soft penalty', 'Theta=2、lambda=10 / 线性软惩罚'), [TEAL, ORANGE, BLUE])
        history = np.asarray(m.train_linear())
        p['lag'] = plot(history[:, 0], [series('true', history[:, 4], 'Exact W1', '精确W1', TEAL), series('gap', history[:, 3], 'Current critic gap', '当前critic差值', ORANGE)],
                        [0, 100, -.3, 2.1], bi('Generator update / five critic steps', '生成器更新 / 每次五步critic'), bi('Distance versus current expectation gap', '距离与当前期望差'))
        n.update(w1=case['w1'], linear_gap=case['linear_gap'], slope=soft['weight'], negative_gap=result['minimum_lagging_gap'])
    return audio.drawing.drawing.clean(d)


def draw_phase(c, record):
    """Use equal pixel length per unit on both phase-space axes."""
    lang = 'zh' if c.zh else 'en'
    c.para(record['ylabel'][lang])
    width = min(c.w-90., 280.)
    x0, y0 = (c.w-width)/2, c.y
    xmin, xmax, ymin, ymax = record['domain']
    height = width*(ymax-ymin)/(xmax-xmin)
    def xy(x, y):
        return x0+(x-xmin)/(xmax-xmin)*width, y0+height-(y-ymin)/(ymax-ymin)*height
    c.line(x0, y0, x0, y0+height); c.line(x0, y0+height, x0+width, y0+height)
    c.line(x0, xy(xmin, 0)[1], x0+width, xy(xmin, 0)[1])
    c.line(xy(0, ymin)[0], y0, xy(0, ymin)[0], y0+height)
    for y in (ymin, ymax): c.text(x0-8, xy(xmin, y)[1]+4, f'{y:.2g}', 'small', 'end')
    for x, anchor in ((xmin, 'start'), (xmax, 'end')): c.text(xy(x, ymin)[0], y0+height+20, f'{x:g}', 'small', anchor)
    for line in record['series']:
        points = ' '.join(f'{a:.8f},{b:.8f}' for a,b in [xy(x,y) for x,y in zip(record['x'],line['values'])])
        c.parts.append(f'<polyline points="{points}" fill="none" stroke="{line["color"]}" stroke-width="2" data-plot="phase" data-series="{line["key"]}" data-x="{x0}" data-y="{y0}" data-width="{width}" data-height="{height}"/>')
    c.y += height+43
    c.para(record['xlabel'][lang])
    c.para(c.choose('Equal scale on both axes; start (1,0).', '两轴单位等长，起点(1,0)。'))
    for line in record['series']:
        c.parts.append(f'<rect x="20" y="{c.y-9}" width="12" height="6" fill="{line["color"]}"/>')
        c.text(40, c.y, line['label'][lang], 'small'); c.y += 20
    c.y += 8


def render(topic, d, zh, mobile):
    titles = {'vqvae': ('Choose a discrete code', '选一个离散码'), 'gans': ('Learn a distribution', '学会一个分布'),
              'gan-training': ('Rotation and missing modes', '绕圈与丢失的模式'), 'wgan': ('Distance or critic score?', '距离，还是critic评分？')}
    c = audio.AudioFigure(360 if mobile else 640, titles[topic][zh], zh)
    c.parts[1] = c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。', '正文程序的原创生成模型教学计算；不是图像基准。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.', 'Original generative-model teaching computations from the article program; not an image benchmark.')
    def para(en, cn): c.para(c.choose(en, cn))
    def chart(key): c.chart(key, d['plots'][key])
    def bar(key): shared.draw_bars(c, key, d['bars'][key])
    def number(key, en, cn): c.number(d, key, en, cn)
    if topic == 'vqvae':
        para('Six synthetic inputs, three scalar codes, seven parameters. Initial encoder a=0.8, b=0.1.', '六个合成输入、三个标量码、七参数。初始编码器a=0.8、b=0.1。')
        c.heading('Nearest code in the forward pass', '前向选择最近码'); chart('codes')
        para('Lines connect only the six observations; they do not interpolate the hard quantizer between inputs.', '连线仅连接六个观测，不表示输入之间的硬量化插值。')
        c.heading('Different backward meanings', '不同的反向含义'); bar('gradient'); number('st_slope', 'ST derivative / encoder a', 'ST导数 / 编码器a')
        para('At the initial parameters, perturb only a. Hard reconstruction is locally constant. ST specifies a surrogate; beta=0 removes commitment here.', '在初始参数处只扰动a。硬重建局部不变；ST指定替代梯度。此处beta=0以排除commitment。')
        c.heading('Train, then measure code usage', '训练后再测码使用'); chart('reconstruction'); number('final_reconstruction', 'Final half MSE', '最终半均方误差'); bar('prior')
        number('perplexity', 'Code perplexity / final', '最终码困惑度')
        para('The unused middle code is not a new data mode. A uniform prior and the fitted categorical prior generate different distributions.', '未使用的中间码不是新数据模式。均匀先验与拟合分类先验生成不同分布。')
    elif topic == 'gans':
        para('A finite two-mode calculation and a separate continuous five-parameter GAN. These are distinct experiments.', '有限双模式计算与另一个连续五参数GAN，是不同实验。')
        c.heading('The ideal discriminator responds', '理想判别器怎样响应'); chart('optimal-d'); bar('js')
        para('D=0.5 at matching masses. A constant untrained D can also output 0.5; only the optimized result has the density-ratio interpretation.', '质量匹配时D=0.5。未训练的常数D也可输出0.5；只有优化后结果才有密度比解释。')
        c.heading('Train the continuous generator', '训练连续生成器'); chart('mean'); chart('variance')
        number('final_mean', 'Final generated mean', '最终生成均值'); number('final_variance', 'Final generated variance', '最终生成方差')
        para('G(z)=az+b, z uniform on [-1,1]. Target a=1.2, b=0.5; 32-point approximate quadrature, five D steps per G step. No image-model convergence claim.', 'G(z)=az+b，z在[-1,1]均匀。目标a=1.2、b=0.5；32点近似求积，每步G前五步D。不据此宣称图像模型收敛。')
    elif topic == 'gan-training':
        para('Exact bilinear game: minimize theta*psi in theta, maximize it in psi. All runs begin at (1,0).', '精确双线性博弈：对theta最小化theta*psi，对psi最大化；均从(1,0)出发。')
        c.heading('Bounded is not converged', '有界不等于收敛'); chart('radius'); draw_phase(c, d['plots']['phase'])
        number('damped_radius', 'Damped spectral radius', '阻尼更新谱半径')
        para('The blue phase curve joins successive iterates, not a function psi(theta). Gamma=1 only for the damped run; a large step can still destabilize it.', '蓝色相图按迭代顺序连线，不是psi(theta)函数。只有阻尼运行取gamma=1；步长过大仍可能不稳定。')
        c.heading('Change the generator loss', '改变生成器损失'); chart('gradient')
        para('These are derivatives with respect to a fake logit. Network chain factors can still make the parameter gradient zero.', '这里对假样本logit求导。网络链式因子仍可能使参数梯度为零。')
        c.heading('Quality does not imply coverage', '质量不能证明覆盖'); bar('coverage'); number('miss', 'Rare mode missed / N=16', 'N=16漏掉稀有模式的概率')
        para('Collapsed q=(1,0); rare q=(0.99,0.01). Known finite modes, not a general image quality metric.', '坍塌q=(1,0)，稀有q=(0.99,0.01)。这是已知有限模式，不是通用图像质量指标。')
    else:
        para('Real mass: one half at -1 and one half at +1. Generated mass: one at zero. Both means are zero.', '真实质量：-1与+1各一半。生成质量：零点为1。两者均值都为零。')
        c.heading('Move the mass and certify cost', '搬运质量并证明成本'); c.grid('coupling', d['grids']['coupling']); chart('certificate')
        number('w1', 'Exact transport cost', '精确运输成本'); number('linear_gap', 'Every linear critic gap', '任意线性critic差值')
        c.heading('A soft penalty permits |slope| > 1', '软惩罚允许斜率绝对值超过1'); bar('soft'); number('slope', 'Optimal soft-penalty slope', '软惩罚最优斜率')
        para('Separate point-mass problem: real at 0, generated at 2. Penalized maximum is minus the minimized critic loss, not the transport distance.', '另一个点质量问题：真实在0，生成在2。带罚最大化值是最小化critic损失的负数，不是运输距离。')
        c.heading('The current critic can lag', '当前critic可能落后'); chart('lag'); number('negative_gap', 'Minimum current critic gap', '当前critic差值最小值')
        para('Projected linear critic, rate 0.05. A feasible function can give a negative gap; the supremum defining W1 is nonnegative.', '投影线性critic，步长0.05。可行函数的差值能为负；定义W1的上确界非负。')
    para('Computed from the complete article program; derivations and exercises are in the text.', '由完整正文程序计算；推导与习题见正文。')
    return c.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--production', action='store_true')
    args = parser.parse_args()
    for topic in TOPICS:
        d = compute(topic, args.production)
        folder = R/'public/examples/generative'/topic; folder.mkdir(parents=True, exist_ok=True)
        path = folder/'data.json'
        if path.exists():
            old = json.loads(path.read_text())
            if not audio.drawing.drawing.equivalent(d, old): raise ValueError('Preserve prior numeric snapshot')
            d = old
        else:
            with path.open('x') as out: json.dump(d, out, ensure_ascii=False, indent=2, allow_nan=False); out.write('\n')
        for lang in ['en', 'zh']:
            for mobile in [False, True]:
                path = folder/(lang+('-mobile' if mobile else '')+'.svg')
                svg = render(topic, d, lang=='zh', mobile)
                if path.exists():
                    if path.read_text() != svg: raise ValueError('Archive the old SVG before replacing it')
                else:
                    with path.open('x') as out: out.write(svg)
        print(topic+': four computed SVG variants')


if __name__ == '__main__':
    main()
