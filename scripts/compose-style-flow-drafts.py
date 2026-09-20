"""One-shot assembly of original 012c drafts; refuse overwrites."""
from pathlib import Path
import json

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-012'
D = P/'drafts-012c'


def bi(en, zh):
    return dict(en=en, zh=zh)


def source(id, title, authors, url, year, en, zh, kind='paper'):
    return dict(id=id, title=title, authors=authors, url=url, year=year, kind=kind,
                accessed='2026-09-20', note=bi(en, zh))


FLOW = source('styleflow-rezende-2015-finite', 'Variational Inference with Normalizing Flows',
              'Danilo Jimenez Rezende; Shakir Mohamed', 'https://proceedings.mlr.press/v37/rezende15.html', 2015,
              'Read Section3 and3.1, Equations5–8; inspected PDF pages3–4. ICML2015, PMLR37:1530–1538. Finite bijective flows and variational use; no continuous-flow or benchmark replication.',
              '核第3节和3.1节式5—8，实看PDF第3—4页。ICML2015，PMLR37:1530—1538；有限双射流与变分用途，未复现连续流或基准。')
REAL = source('styleflow-realnvp-v3-coupling', 'Density estimation using Real NVP (v3)',
              'Laurent Dinh; Jascha Sohl-Dickstein; Samy Bengio', 'https://arxiv.org/abs/1605.08803v3', 2017,
              'Read selected Sections3.1–3.5: encoding direction, coupling, inverse, alternating masks and composition; inspected PDF page4. First2016-05-27; v3 dated2017-02-27, ICLR2017. No image preprocessing or benchmark review.',
              '核3.1—3.5节选段：编码方向、耦合、逆变换、交替掩码和复合；实看PDF第4页。首投2016-05-27，v3为2017-02-27，ICLR2017；未核图像预处理或基准。')
ONE = source('styleflow-stylegan-v3-architecture', 'A Style-Based Generator Architecture for Generative Adversarial Networks (v3)',
             'Tero Karras; Samuli Laine; Timo Aila', 'https://arxiv.org/abs/1812.04948v3', 2019,
             'Read Section2, selected3.1 and partial3.2, AppendixB; inspected PDF pages2 and8. First2018-12-12; v3 dated2019-03-29. Architecture, mixing, noise and truncation only; no full benchmark review.',
             '核第2节、3.1选段、3.2部分和附录B，实看PDF第2、8页。首投2018-12-12，v3为2019-03-29；架构、混合、噪声与截断，未核全基准。')
TWO = source('styleflow-stylegan2-v2-demodulation', 'Analyzing and Improving the Image Quality of StyleGAN (v2)',
             'Tero Karras; Samuli Laine; Miika Aittala; Janne Hellsten; Jaakko Lehtinen; Timo Aila', 'https://arxiv.org/abs/1912.04958v2', 2020,
             'Read and visually inspected PDF page3, Figure2 and Equations1–3; iid unit-variance assumption and weight demodulation. First2019-12-03; v2 dated2020-03-23. No full training-recipe or benchmark review.',
             '实读实看PDF第3页图2、式1—3，核iid单位方差假设与权重解调。首投2019-12-03，v2为2020-03-23；未核完整训练配方或基准。')
THREE = source('styleflow-stylegan3-v4-abstract', 'Alias-Free Generative Adversarial Networks (v4 abstract)',
               'Tero Karras; Miika Aittala; Samuli Laine; Erik Härkönen; Janne Hellsten; Jaakko Lehtinen; Timo Aila', 'https://arxiv.org/abs/2106.12423v4', 2021,
               'Abstract only: author account of aliasing, detail tied to pixel coordinates and equivariance. First2021-06-23; v4 dated2021-10-18. PDF not downloaded; no full architecture or proof claim.',
               '仅读摘要：作者关于混叠、细节依附像素坐标及等变性的说明。首投2021-06-23，v4为2021-10-18；未下载PDF，不声称核完整架构或证明。')
CODEONE = source('styleflow-stylegan-1e0d5c-epilogue', 'StyleGAN network implementation at 1e0d5c7', 'NVIDIA and StyleGAN contributors',
                 'https://github.com/NVlabs/stylegan/blob/1e0d5c781384ef12b50ef20a62fee5d78b38e88f/training/networks_stylegan.py', 2021,
                 'Read lines247–282 and490–505; commit2021-10-28. Instance normalization, styles, shared noise and epilogue. CC BY-NC4.0 identified from license opening; not full legal audit. Reference only, no code copied or run.',
                 '读247—282和490—505行，提交2021-10-28；实例归一化、风格、共享噪声及层末顺序。许可前段识别CC BY-NC4.0，未全面法律审查；仅参考，无复制或执行。', 'documentation')
CODETWO = source('styleflow-stylegan2-bf0fe0-modconv', 'StyleGAN2 modulated convolution at bf0fe0b', 'NVIDIA and StyleGAN2 contributors',
                 'https://github.com/NVlabs/stylegan2/blob/bf0fe0baba9fc7039eae0cac575c1778be1ce3e3/training/networks_stylegan2.py', 2021,
                 'Read lines89–126; commit2021-10-28. Input modulation/output demodulation. NVIDIA Source Code License-NC opening through3.3 read; noncommercial restriction, no full legal audit. No code copied or run.',
                 '读89—126行，提交2021-10-28；输入调制/输出解调。NVIDIA Source Code License-NC前段至3.3已读，含非商业限制，未全面法律审查；无复制或执行。', 'documentation')
LIB = source('styleflow-nflows-5d2234-realnvp', 'nflows SimpleRealNVP at 5d22344', 'Conor Durkan; Artur Bekasov; Iain Murray; George Papamakarios and nflows contributors',
             'https://github.com/bayesiains/nflows/blob/5d22344436a4a5f4c3b93a3b99322a6bfe374c08/nflows/flows/realnvp.py', 2024,
             'Read complete small file, README first45lines and full root MIT license; commit2024-12-27. Alternating feature masks without multiscale. Later-maintained library, not original-author code. Reference only.',
             '小文件全文、README前45行与根MIT全文已读，提交2024-12-27。交替特征掩码、无多尺度；后续维护者库，非原作者代码，仅参考。', 'documentation')
COUPLING = source('styleflow-nflows-5d2234-scale', 'nflows affine coupling scale at 5d22344', 'nflows contributors',
                  'https://github.com/bayesiains/nflows/blob/5d22344436a4a5f4c3b93a3b99322a6bfe374c08/nflows/transforms/coupling.py', 2024,
                  'Read lines210–250, default sigmoid(raw+2)+.001 scale and forward/inverse arithmetic; same2024-12-27 commit and root MIT license. No upstream execution or copying.',
                  '读210—250行，默认sigmoid(raw+2)+.001尺度及正反变换；同一2024-12-27提交、根MIT许可，无上游执行或复制。', 'documentation')

SETTINGS = {
    'normalizing-flows': dict(module='normalizing_flows', title=bi('Normalizing flows: keeping probability while reshaping samples', '归一化流：改变样本形状，守住概率质量'),
        description=bi('Derive both Jacobian directions, fit a nonlinear density and expose a missing-preimage error.', '推导两个方向的雅可比，拟合非线性密度，找出遗漏原像的错误。'), sources=[FLOW, REAL],
        aliases=['normalizing flow', 'normalizing flows', '归一化流', '正规化流'], prerequisites=['random-variables', 'determinants', 'jacobian'], related=['realnvp', 'variational-autoencoders', 'maximum-likelihood'],
        objectives=[bi('Track density under an invertible map.', '追踪可逆映射下的密度。'), bi('Derive likelihood gradients and an analytic check.', '推导似然梯度与解析核对。'), bi('Handle negative determinants and multiple preimages.', '处理负行列式与多个原像。'), bi('Separate likelihood computation from model quality.', '区分似然计算与模型质量。')],
        quiz=dict(question=bi('For X=3Z, how does density at zero change?', 'X=3Z时，零点密度怎样改变？'), options=[bi('Divide by three.', '除以三。'), bi('Multiply by three.', '乘以三。'), bi('It is unchanged.', '保持不变。')], answer=0, explanation=bi('The interval expands threefold while its probability is preserved.', '区间宽度增加三倍，但概率质量保持不变。'))),
    'realnvp': dict(module='realnvp', title=bi('Real NVP: invertible coupling with a tractable density', 'Real NVP：可逆耦合与可计算密度'),
        description=bi('Train twenty parameters, verify the Jacobian and keep an honest held-out failure.', '训练二十个参数，核对雅可比，并保留真实的留出评测反例。'), sources=[REAL, FLOW, LIB, COUPLING],
        aliases=['Real NVP', 'RealNVP', 'affine coupling', '仿射耦合'], prerequisites=['normalizing-flows', 'gradient-checking'], related=['generative-models', 'maximum-likelihood', 'overfitting'],
        objectives=[bi('Derive coupling inversion without inverting its conditioner.', '无需逆条件函数即可推导耦合求逆。'), bi('Calculate a triangular log-determinant.', '计算三角结构的logdet。'), bi('Train all parameters with explicit gradients.', '用显式梯度训练全部参数。'), bi('Evaluate invertibility and generalization separately.', '分别评估可逆性与泛化。')],
        quiz=dict(question=bi('Must the scale and shift networks themselves be invertible?', '尺度与平移网络本身必须可逆吗？'), options=[bi('No; their unchanged input is available during inversion.', '不必，求逆时仍有未改变的条件输入。'), bi('Yes, every operation inside must be invertible.', '必须，内部每一步都要可逆。'), bi('Only the shift must be invertible.', '只有平移网络必须可逆。')], answer=0, explanation=bi('The copied coordinates let us recompute the conditioner, then undo scaling and shifting.', '复制坐标让我们重新计算条件函数，再撤销尺度和平移。'))),
    'stylegan': dict(module='stylegan', title=bi('StyleGAN: styles, noise and the limits of control', 'StyleGAN：风格、噪声与控制的边界'),
        description=bi('Trace a styled generator, differentiate all parameters and distinguish three architecture generations.', '追踪风格生成器，核对全部参数梯度，区分三代架构。'), sources=[ONE, TWO, THREE, CODEONE, CODETWO],
        aliases=['StyleGAN', 'StyleGAN2', 'StyleGAN3', 'style-based generator', '风格生成器'], prerequisites=['gans', 'convolution', 'backpropagation'], related=['gan-training', 'generative-models', 'layer-normalization'],
        objectives=[bi('Separate mapped styles, constants and spatial noise.', '区分映射风格、常量与空间噪声。'), bi('Derive AdaIN and its gradients.', '推导AdaIN及其梯度。'), bi('Test mixing and truncation interventions.', '检验混合与截断干预。'), bi('State demodulation assumptions and version limits.', '说明解调假设与版本边界。')],
        quiz=dict(question=bi('Does zero truncation remove all output randomness?', '截断系数为零会消除输出中的全部随机性吗？'), options=[bi('No; independently sampled noise can still change output.', '不会，独立采样的噪声仍可能改变输出。'), bi('Yes, regardless of other inputs.', '会，不受其他输入影响。'), bi('Only if the latent dimension is512.', '只有潜变量为512维时才会。')], answer=0, explanation=bi('Truncation fixes style vectors, not spatial noise samples.', '截断固定风格向量，不固定空间噪声样本。'))),
}


def main():
    for topic, data in SETTINGS.items():
        folder = D/topic
        for name in ['en.mdx', 'zh.mdx', 'metadata.json']:
            assert not (folder/name).exists(), 'Do not overwrite drafts or corrections.'
        meta = {k: data[k] for k in ['aliases', 'prerequisites', 'related', 'objectives', 'sources', 'quiz']}
        with (folder/'metadata.json').open('x') as out:
            json.dump({topic: meta}, out, indent=2, ensure_ascii=False); out.write('\n')
        for lang in ['en', 'zh']:
            body = (folder/(lang+'.body')).read_text()
            assert body.count('@@PROGRAM@@') == 1
            program = (P/f'preflight-012c/{data["module"]}.py').read_text().rstrip()
            body = body.replace('@@PROGRAM@@', '```python\n'+program+'\n```')
            front = dict(topic=topic, locale=lang, title=data['title'][lang], description=data['description'][lang], kind='concept', level='advanced', sources=[s['id'] for s in data['sources']], version=1, review='written')
            with (folder/(lang+'.mdx')).open('x') as out:
                out.write('---\n'+json.dumps(front, ensure_ascii=False)+'\n---\n\n'+body)
    print('Six bilingual manuscripts assembled; no publication.')


if __name__ == '__main__':
    main()
