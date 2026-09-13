"""Assemble eight original 012b manuscripts once; never overwrite corrected drafts."""
from pathlib import Path
import json

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-012'
D = P/'drafts-012b'


def bi(en, zh):
    return dict(en=en, zh=zh)


def source(id, title, authors, url, year, en, zh, kind='paper'):
    return dict(id=id, title=title, authors=authors, url=url, year=year, kind=kind,
                accessed='2026-09-13', note=bi(en, zh))


VQ = source('vqgan-vqvae-v2-method', 'Neural Discrete Representation Learning (v2): discrete codes and training',
            'Aäron van den Oord; Oriol Vinyals; Koray Kavukcuoglu', 'https://arxiv.org/pdf/1711.00937v2', 2018,
            'Read selected Sections3.1–3.3; inspected PDF page4. First2017-11-02; v2 dated2018-05-30. Checked ST, codebook/commitment, uniform prior and separate learned prior. Equation3 sign convention clarified with positive reconstruction implementation. No full appendix or experiment replication.',
            '核读3.1—3.3节选段，实看PDF第4页。首投2017-11-02，v2为2018-05-30；核ST、码本/commitment、均匀先验与另训先验。式3符号通过正重建损失实现澄清；未核全部附录或复现实验。')
SONNET = source('vqgan-sonnet-4a3bae-quantizer', 'Sonnet VectorQuantizer at 4a3bae0', 'Google DeepMind and Sonnet contributors',
                'https://github.com/google-deepmind/sonnet/blob/4a3bae0fe2837f68ef74025952ded3074e20592a/sonnet/src/nets/vqvae.py', 2026,
                'Read lines95–130 and VQVAEModel in cell9 of examples/vqvae_example.ipynb at the same commit. Commit2026-07-07. Apache2.0 header identified, not a full license audit; reference only, no copied code or upstream execution.',
                '读取95—130行及同提交examples/vqvae_example.ipynb第9单元VQVAEModel。提交2026-07-07。识别Apache2.0许可头，未逐条许可审查；只参考，无代码复制或上游执行。', 'documentation')
GAN = source('vqgan-goodfellow-v1-game', 'Generative Adversarial Nets (v1): game, optimal discriminator and limits',
             'Ian J. Goodfellow; Jean Pouget-Abadie; Mehdi Mirza; Bing Xu; David Warde-Farley; Sherjil Ozair; Aaron Courville; Yoshua Bengio',
             'https://arxiv.org/pdf/1406.2661v1', 2014,
             'Read Section3 objective/non-saturating training,4.1 optimal D/JS,4.2 conditional convergence and Section6 opening on collapse; inspected PDF page5. Same cached v1 as011o, with expanded reading. No benchmark replication.',
             '核读第3节目标/非饱和训练、4.1最优D/JS、4.2有条件收敛及第6节开头坍塌说明；实看PDF第5页。同011o缓存v1，新增读取范围；未复现基准。')
CONVERGENCE = source('vqgan-mescheder-2018-stability', 'Which Training Methods for GANs do actually Converge?',
                     'Lars Mescheder; Andreas Geiger; Sebastian Nowozin',
                     'https://proceedings.mlr.press/v80/mescheder18a/mescheder18a.pdf', 2018,
                     'Read selected Section2.2 Dirac-GAN/rotation and Section3.3 zero-centered penalties; inspected PDF page6 Equations7–8 and small-step qualification. ICML2018, PMLR80:3481–3490. No supplement, full general proof or experiment replication.',
                     '核读2.2节Dirac-GAN/旋转选段及3.3零中心惩罚，实看PDF第6页式7—8和小步长条件。ICML2018，PMLR80:3481—3490；未读补充材料、完整一般证明或复现实验。')
WGAN = source('vqgan-wgan-v3-distance', 'Wasserstein GAN (v3): transport, dual critic and clipping',
              'Martin Arjovsky; Soumith Chintala; Léon Bottou', 'https://arxiv.org/pdf/1701.07875v3', 2017,
              'Read Section2 transport/parallel-line example and Section3 selected duality, K scaling, optimality assumptions, clipping/algorithm and fixed-D collapse discussion. Inspected PDF page7. First2017-01-26; v3 dated2017-12-06. No appendix proof or benchmark replication.',
              '核读第2节运输/平行线例及第3节对偶、K尺度、最优性条件、裁切/算法、固定D坍塌选段；实看PDF第7页。首投2017-01-26，v3为2017-12-06；未核附录证明或复现基准。')
GP = source('vqgan-gp-v1-penalty', 'Improved Training of Wasserstein GANs (v1): sampled gradient penalty',
            'Ishaan Gulrajani; Faruk Ahmed; Martin Arjovsky; Vincent Dumoulin; Aaron Courville',
            'https://arxiv.org/pdf/1704.00028v1', 2017,
            'Read selected Section3 clipping failures, Algorithm1 and Section4 penalty/interpolates/default lambda/no critic batch normalization. Inspected PDF page5. Explicit v1 dated2017-03-31, not latest v3. No full experiments or appendix review.',
            '核读第3节裁切问题选段、算法1、第4节惩罚/插值/默认lambda/critic不用batch normalization；实看PDF第5页。明确为2017-03-31的v1，非最新v3；未核全实验或附录。')
ORIGINAL = source('vqgan-wgan-f7a01-training', 'WassersteinGAN author training code at f7a01e8',
                  'Martin Arjovsky; Soumith Chintala; Léon Bottou and contributors',
                  'https://github.com/martinarjovsky/WassersteinGAN/blob/f7a01e82007ea408647c451b9e1c8f1932a3db67/main.py', 2018,
                  'Read lines150–225, RMSProp/Adam choice, dynamic critic counts and clipping placement. Commit2018-12-26; full root BSD3-Clause license read. Reference only; no upstream execution or copied code.',
                  '读取150—225行，RMSProp/Adam、动态critic次数与裁切位置。提交2018-12-26；根BSD3条款全文已读。只参考，无上游执行或代码复制。', 'documentation')
TOY = source('vqgan-gp-fa66-toy', 'Improved WGAN toy implementation at fa66c57', 'Ishaan Gulrajani and contributors',
             'https://github.com/igul222/improved_wgan_training/blob/fa66c574a54c4916d27c55441d33753dcc78f6bc/gan_toy.py', 2017,
             'Read lines20–90, lambda=.1 in toy code versus10 in paper, losses/interpolation/input-gradient penalty. Commit2017-06-22; full root MIT license read. No upstream execution or copied code.',
             '读取20—90行，toy代码lambda=.1而论文为10，含损失/插值/输入梯度惩罚。提交2017-06-22；根MIT全文已读。无上游执行或代码复制。', 'documentation')

SETTINGS = {
    'vqvae': dict(module='vqvae', title=bi('VQ-VAE: learning a vocabulary of latent codes', 'VQ-VAE：学习一套潜变量词表'),
                  description=bi('Quantize an encoder, trace three gradient routes and distinguish code usage from generation.', '量化编码器，追踪三条梯度路径，区分码本使用率与生成分布。'),
                  sources=[VQ, SONNET], aliases=['VQ-VAE', 'vector-quantized variational autoencoder', '向量量化自编码器'],
                  prerequisites=['variational-autoencoders', 'kmeans', 'gradient-checking'], related=['pixelcnn', 'reparameterization', 'gans'],
                  objectives=[bi('Explain nearest-code quantization.', '解释最近码量化。'), bi('Derive the specified gradient routes.', '推导指定的梯度路由。'), bi('Check a straight-through surrogate honestly.', '正确检查直通替代梯度。'), bi('Separate codebook learning and prior learning.', '区分码本训练与先验训练。')],
                  quiz=dict(question=bi('Does the straight-through gradient equal the true hard-quantizer derivative?', '直通梯度等于硬量化的真实导数吗？'), options=[bi('No; it is a specified surrogate.', '不等于，它是指定的替代梯度。'), bi('Yes, wherever the nearest code is unique.', '等于，只要最近码唯一。'), bi('Only when the codebook has three entries.', '仅在码本有三个条目时相等。')], answer=0, explanation=bi('Hard assignments are locally constant away from boundaries; ST copies a useful decoder gradient instead.', '硬分配在边界之外局部不变；ST采用复制解码器梯度的规则。'))),
    'gans': dict(module='gan', title=bi('GANs: learning from a changing discriminator', '生成对抗网络：向不断变化的判别器学习'),
                 description=bi('Derive the optimal discriminator, train a five-parameter GAN and test what a score of one half means.', '推导最优判别器，训练五参数GAN，检验二分之一分数究竟说明什么。'),
                 sources=[GAN, CONVERGENCE], aliases=['GAN', 'GANs', 'generative adversarial network', '生成对抗网络'],
                 prerequisites=['generative-models', 'binary-cross-entropy', 'gradient-descent'], related=['gan-training', 'wgan', 'variational-autoencoders'],
                 objectives=[bi('Define the two-player objective.', '定义双玩家目标。'), bi('Derive optimal D and the JS relation.', '推导最优D与JS关系。'), bi('Differentiate through a continuous generator.', '通过连续生成器求导。'), bi('Separate ideal theory from finite training.', '区分理想理论与有限训练。')],
                 quiz=dict(question=bi('An untrained D outputs .5 everywhere. Has G learned the data distribution?', '未训练的D处处输出.5，能说明G学会了数据分布吗？'), options=[bi('No; the discriminator may be uninformative.', '不能，判别器可能没有提供信息。'), bi('Yes; .5 always proves equality.', '能，.5总能证明分布相同。'), bi('Yes if generated images look sharp.', '只要生成图像清晰就能。')], answer=0, explanation=bi('The distribution-equality conclusion needs an optimal, sufficiently expressive discriminator.', '分布相同的结论需要最优且有足够表达能力的判别器。'))),
    'gan-training': dict(module='gan_training', title=bi('GAN training: rotation, saturation and missing modes', 'GAN训练：绕圈、饱和与丢失的模式'),
                         description=bi('Separate optimization instability from mode coverage using exact games and finite-mode diagnostics.', '通过精确博弈与有限模式诊断，区分优化不稳定和模式覆盖不足。'),
                         sources=[GAN, CONVERGENCE], aliases=['mode collapse', '模式坍塌', 'GAN training', 'GAN训练'],
                         prerequisites=['gans', 'gradient-descent', 'eigenvalues'], related=['wgan', 'generative-models', 'model-evaluation'],
                         objectives=[bi('Compare simultaneous and alternating updates.', '比较同时与交替更新。'), bi('Predict damping and step-size effects.', '预测阻尼与步长的影响。'), bi('Derive saturating and non-saturating gradients.', '推导饱和与非饱和梯度。'), bi('Measure coverage separately from sample validity.', '把覆盖率与样本有效性分开衡量。')],
                         quiz=dict(question=bi('Every generated sample is valid, but only one of two real modes appears. What is wrong?', '生成样本都合理，却只出现两个真实模式中的一个，问题是什么？'), options=[bi('Coverage is incomplete despite valid samples.', '样本有效，但覆盖不全。'), bi('Nothing: validity proves a correct distribution.', '没有问题，有效性证明分布正确。'), bi('The discriminator must be optimal.', '判别器必定最优。')], answer=0, explanation=bi('Quality of individual samples does not establish diversity or correct mode frequencies.', '单个样本质量不能证明多样性或模式频率正确。'))),
    'wgan': dict(module='wgan', title=bi('Wasserstein GAN: distance, critics and constraints', 'Wasserstein GAN：距离、评价函数与约束'),
                 description=bi('Compute transport and a dual certificate, then expose the limits of linear critics and soft penalties.', '计算运输与对偶证书，再检验线性评价函数和软惩罚的边界。'),
                 sources=[WGAN, GP, ORIGINAL, TOY], aliases=['WGAN', 'WGAN-GP', 'Wasserstein GAN', 'Wasserstein距离'],
                 prerequisites=['gans', 'expectation-variance', 'gradient-descent'], related=['gan-training', 'kl-divergence', 'generative-models'],
                 objectives=[bi('Compute a finite one-dimensional transport plan.', '计算有限一维运输方案。'), bi('Construct a Lipschitz dual certificate.', '构造Lipschitz对偶证书。'), bi('Separate critic estimates from exact distance.', '区分critic估计与精确距离。'), bi('Explain clipping and sampled gradient penalties.', '解释裁切与采样梯度惩罚。')],
                 quiz=dict(question=bi('Does a finite WGAN-GP penalty guarantee a globally 1-Lipschitz critic?', '有限的WGAN-GP惩罚保证critic全局1-Lipschitz吗？'), options=[bi('No; it is a soft penalty at sampled inputs.', '不保证，它作用于采样输入且是软惩罚。'), bi('Yes, for every positive penalty weight.', '保证，只要惩罚权重为正。'), bi('Yes, whenever the critic loss is positive.', '保证，只要critic损失为正。')], answer=0, explanation=bi('A linear counterexample can optimize the penalty with slope magnitude greater than one.', '线性反例的带罚最优斜率绝对值仍可大于1。'))),
}


def main():
    for topic, data in SETTINGS.items():
        folder = D/topic
        for name in ['en.mdx', 'zh.mdx', 'metadata.json']:
            assert not (folder/name).exists(), 'Never overwrite drafts or corrections'
        meta = {k: data[k] for k in ['aliases', 'prerequisites', 'related', 'objectives', 'sources', 'quiz']}
        with (folder/'metadata.json').open('x') as out:
            json.dump({topic: meta}, out, indent=2, ensure_ascii=False); out.write('\n')
        for lang in ['en', 'zh']:
            body = (folder/(lang+'.body')).read_text()
            assert body.count('@@PROGRAM@@') == 1
            program = (P/f'preflight-012b/{data["module"]}.py').read_text().rstrip()
            body = body.replace('@@PROGRAM@@', '```python\n'+program+'\n```')
            assert '@@' not in body
            front = dict(topic=topic, locale=lang, title=data['title'][lang], description=data['description'][lang],
                         kind='concept', level='advanced', sources=[s['id'] for s in data['sources']], version=1, review='written')
            with (folder/(lang+'.mdx')).open('x') as out:
                out.write('---\n'+json.dumps(front, ensure_ascii=False)+'\n---\n\n'+body)
    print('Eight draft manuscripts assembled; no publication.')


if __name__ == '__main__':
    main()
