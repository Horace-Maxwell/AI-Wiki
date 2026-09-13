"""Assemble eight original bilingual manuscripts once; refuse to overwrite revisions."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]; P=R/'editorial/pending-012'; D=P/'drafts-012a'
def bi(en,zh): return dict(en=en,zh=zh)
def src(id,title,authors,url,year,note,kind='paper'):
    return dict(id=id,title=title,authors=authors,url=url,year=year,kind=kind,accessed='2026-09-13',note=note)
AEVB=src('variational-aevb-v11-method','Auto-Encoding Variational Bayes (v11): bound and reparameterization','Diederik P. Kingma; Max Welling','https://arxiv.org/pdf/1312.6114v11',2022,bi('Read Sections2.2–2.4 and3, Equations1–10/Algorithm1; inspected PDF pages3 and5. First submitted2013-12-20; v11 dated2022-12-10. No full appendices or benchmark replication.','核读2.2—2.4及3节、式1—10/算法1；实看PDF第3、5页。首投2013-12-20，v11为2022-12-10。未审全部附录或复现基准。'))
REZENDE=src('variational-rezende-v1-transform','Stochastic Back-propagation and Variational Inference in Deep Latent Gaussian Models (v1)','Danilo Jimenez Rezende; Shakir Mohamed; Daan Wierstra','https://arxiv.org/pdf/1401.4082v1',2014,bi('Read Section3 Gaussian derivatives/coordinate transforms and4.1 bound opening; inspected PDF page3. v1 dated2014-01-16, whose title differs from the final PMLR paper. No full appendix or experiment review.','核读第3节高斯导数/坐标变换及4.1下界开头，实看PDF第3页。v1为2014-01-16，题名与最终PMLR版不同；未核全部附录或实验。'))
PIXEL=src('pixelcnn-pixelrnn-2016-masks','Pixel Recurrent Neural Networks: masked convolutions and PixelCNN','Aäron van den Oord; Nal Kalchbrenner; Koray Kavukcuoglu','https://proceedings.mlr.press/v48/oord16.pdf',2016,bi('Read Sections3.4–3.5 and Table1 architecture vicinity; inspected PDF page4. Scope includes RGB mask distinctions and parallel evaluation/sequential generation; no image benchmark replication.','核读3.4—3.5节及Table1架构附近；实看PDF第4页。包括RGB掩码、并行计算/串行生成区别；未复现图像基准。'))
GATED=src('pixelcnn-conditional-v2-blindspot','Conditional Image Generation with PixelCNN Decoders (v2): gates and blind spot','Aäron van den Oord; Nal Kalchbrenner; Oriol Vinyals; Lasse Espeholt; Alex Graves; Koray Kavukcuoglu','https://arxiv.org/pdf/1606.05328v2',2016,bi('Read Section2 factorization and2.1–2.2 gates/dual stacks; inspected PDF page3. First2016-06-16, v2 dated2016-06-18. No full conditional experiments or model replication.','核读第2节分解及2.1—2.2门控/双栈；实看PDF第3页。首投2016-06-16，v2为2016-06-18；未审完整条件实验或复现模型。'))
TORCH=src('variational-pytorch-acc295-example','PyTorch examples: VAE implementation at acc295d','PyTorch examples contributors','https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/vae/main.py',2025,bi('Read lines35–89, VAE README and full root BSD3-Clause license. Commit2025-09-01. Checked ToTensor, logvar scaling and summed BCE/KL; no upstream execution, copied code or MNIST download.','读取35—89行、VAE README及根BSD三条款许可全文。提交2025-09-01；核对ToTensor、logvar尺度和BCE/KL求和；未执行上游、复制代码或下载MNIST。'),'documentation')
PLUS=src('pixelcnn-openai-bbc156-stacks','PixelCNN++ author implementation: shifted stacks at bbc1568','OpenAI and PixelCNN++ contributors','https://github.com/openai/pixel-cnn/blob/bbc15688dd37934a12c2759cf2b34975e15901d9/pixel_cnn_pp/model.py',2020,bi('Read model.py lines1–63, nn.py lines300–329 and README opening. Commit2020-01-28. LICENSE opening declares both MIT and Apache2.0; only its first27 lines reviewed. Comparison only, no copying or upstream execution.','读取model.py第1—63行、nn.py第300—329行及README开头。提交2020-01-28；LICENSE开头声明MIT与Apache2.0，只核读前27行。仅比较，无复制或上游执行。'),'documentation')
EQUATIONS={
'pixelcnn':[
r'p_\theta(x)=\prod_{i=1}^{D}p_\theta(x_i\mid x_{<i}),\qquad p_\theta(x_i=1\mid x_{<i})=\sigma(l_i).',
r'p(R_i,G_i,B_i\mid x_{<i})=p(R_i\mid x_{<i})p(G_i\mid x_{<i},R_i)p(B_i\mid x_{<i},R_i,G_i).',
r'M_A=\begin{pmatrix}1&1&1\\1&0&0\\0&0&0\end{pmatrix},\qquad M_B=\begin{pmatrix}1&1&1\\1&1&0\\0&0&0\end{pmatrix}.',
r'h^{(1)}=\tanh((2x-1)*(W_A\odot M_A)+b_A),\quad h^{(2)}=\tanh(h^{(1)}*(W_B\odot M_B)+b_B),\quad l=h^{(2)}w_o+b_o.',
r'J=\sum_n w_n\sum_{i=1}^{D}[\operatorname{softplus}(l_{ni})-x_{ni}l_{ni}],\qquad \frac{\partial J}{\partial l_{ni}}=w_n[\sigma(l_{ni})-x_{ni}].',
r'\frac{\partial J}{\partial W_{uvco}}=M_{uv}\sum_{n,r,s}X_{n,r+u,s+v,c}\,\Delta_{n,r,s,o},\qquad \frac{\partial\tanh t}{\partial t}=1-\tanh^2t.',
r'\operatorname{bpp}=\frac{\operatorname{NLL}_{\rm image}}{D\log2},\qquad D=6.',
r'y=\tanh(W_f*x)\odot\sigma(W_g*x).',
r'P_*(x)=\prod_{i=1}^{6}\sigma(l_i^*)^{x_i}[1-\sigma(l_i^*)]^{1-x_i},\quad l_i^*=2(2x_{\rm left}-1)+0.8(2x_{\rm above}-1).'
],
'elbo':[
r'p_\theta(x)=\int p_\theta(x,z)\,dz,\qquad p_\theta(z\mid x)=\frac{p_\theta(x,z)}{p_\theta(x)}.',
r'\mathcal L(q,\theta;x)=\mathbb E_q[\log p_\theta(x,z)-\log q(z\mid x)].',
r'\log p_\theta(x)-\mathcal L=\mathbb E_q\!\left[\log\frac{q(z\mid x)}{p_\theta(z\mid x)}\right]=D_{\rm KL}(q\Vert p_\theta(z\mid x))\ge0.',
r'\mathcal L=\mathbb E_q[\log p_\theta(x\mid z)]-D_{\rm KL}(q(z\mid x)\Vert p(z)).',
r'j=(0.1,0.4),\quad q=(0.5,0.5),\quad Z=0.5,\quad\mathcal L=\tfrac12\log0.2+\tfrac12\log0.8=\log0.4.',
r'\widehat{\mathcal L}_S=\frac1S\sum_{s=1}^{S}\log\frac{p_\theta(x,z_s)}{q(z_s\mid x)},\quad z_s\sim q,\quad\mathbb E[\widehat{\mathcal L}_S]=\mathcal L.',
r'\mathbb E_q\log p(x\mid z)=-\frac12\left[\log(2\pi\tau^2)+\frac{(x-m)^2+v}{\tau^2}\right],\quad D_{\rm KL}(q\Vert p(z))=\frac12(m^2+v-1-\log v).',
r'p(x)=\mathcal N(x;0,1+\tau^2),\qquad p(z\mid x)=\mathcal N\!\left(z;\frac{x}{1+\tau^2},\frac{\tau^2}{1+\tau^2}\right).',
r'D_{\rm KL}(\mathcal N(m,v)\Vert\mathcal N(m_*,v_*))=\frac12\left[\log\frac{v_*}{v}+\frac{v+(m-m_*)^2}{v_*}-1\right].',
r'\nabla_\theta\mathcal L=\mathbb E_q[\nabla_\theta\log p_\theta(x,z)]\quad\text{when }q\text{ is held fixed and differentiation is valid}.'
],
'reparameterization':[
r'z=g_\phi(\epsilon),\quad\epsilon\sim p(\epsilon),\qquad\nabla_\phi\mathbb E_{q_\phi}f(z)=\mathbb E_{p(\epsilon)}[\nabla_\phi f(g_\phi(\epsilon))].',
r'z=\mu+\sigma\epsilon,\quad\sigma=e^\rho,\quad\epsilon\sim\mathcal N(0,1),\quad\delta=\mu-a,\quad f(z)=(z-a)^2.',
r'\mathbb E f=\delta^2+\sigma^2,\qquad\nabla_{(\mu,\rho)}\mathbb E f=(2\delta,2\sigma^2).',
r'G_{\rm path}=\left(2(z-a),\;2(z-a)\sigma\epsilon\right).',
r'\nabla_\phi\mathbb E_qf=\mathbb E_q[f\nabla_\phi\log q],\qquad G_{\rm score}=\left(f\frac\epsilon\sigma,\;f(\epsilon^2-1)\right).',
r'\operatorname{Var}(G_{{\rm path},\mu})=4\sigma^2,\quad\operatorname{Var}(G_{{\rm score},\mu})=\frac{\delta^4}{\sigma^2}+14\delta^2+15\sigma^2.',
r'\operatorname{Var}(G_{{\rm path},\rho})=4\delta^2\sigma^2+8\sigma^4,\quad\operatorname{Var}(G_{{\rm score},\rho})=2\delta^4+60\delta^2\sigma^2+74\sigma^4.',
r'\mathbb E[(f-B)\nabla_\phi\log q]=\nabla_\phi\mathbb E f,\qquad\mathbb E\!\left[\frac1N\sum_i(f_i-\bar f)s_i\right]=\left(1-\frac1N\right)\mathbb E[f s].',
r'b=\mathbf1[u<p],\;u\sim U(0,1),\quad\frac{db}{dp}=0\;\text{a.e.},\qquad\frac{d\mathbb E[b]}{dp}=1.'
],
'variational-autoencoders':[
r'p_\theta(x,z)=p(z)p_\theta(x\mid z),\qquad\mathcal L=\mathbb E_{q_\phi(z\mid x)}\log p_\theta(x\mid z)-D_{\rm KL}(q_\phi(z\mid x)\Vert p(z)).',
r'q_\phi(z\mid x)=\mathcal N(z;\mu_\phi(x),\operatorname{diag}(e^{\ell_\phi(x)})),\qquad z=\mu_\phi(x)+e^{\ell_\phi(x)/2}\odot\epsilon,\quad\epsilon\sim\mathcal N(0,I).',
r'D_{\rm KL}(q_\phi\Vert\mathcal N(0,I))=\frac12\sum_j[\mu_j^2+e^{\ell_j}-1-\ell_j].',
r'\mu=wx+b,\quad\ell=r+sx,\quad p(z)=\mathcal N(0,1),\quad p_\theta(x\mid z)=\mathcal N(x;az+c,\tau^2),\quad\tau^2=0.25.',
r'J=\frac1N\sum_n\left\{\frac12\left[\log(2\pi\tau^2)+\frac{(a\mu_n+c-x_n)^2+a^2e^{\ell_n}}{\tau^2}\right]+\frac12[\mu_n^2+e^{\ell_n}-1-\ell_n]\right\}.',
r'd=\frac{az+c-x}{\tau^2},\quad\partial_a J_x=\mathbb E[d z],\quad\partial_cJ_x=\mathbb E[d],\quad\partial_\mu J_x=\mathbb E[a d]+\mu,\quad\partial_\ell J_x=\mathbb E[a d\,e^{\ell/2}\epsilon/2]+(e^\ell-1)/2.',
r'\partial_wJ_x=x\partial_\mu J_x,\quad\partial_bJ_x=\partial_\mu J_x,\quad\partial_rJ_x=\partial_\ell J_x,\quad\partial_sJ_x=x\partial_\ell J_x.',
r'p_\theta(x)=\mathcal N(x;c,a^2+\tau^2),\quad p_\theta(z\mid x)=\mathcal N\!\left(z;\frac{a(x-c)}{a^2+\tau^2},\frac{\tau^2}{a^2+\tau^2}\right).',
r'-\mathcal L(x)=-\log p_\theta(x)+D_{\rm KL}(q_\phi(z\mid x)\Vert p_\theta(z\mid x)).'
]}
SETTINGS={
'pixelcnn':dict(module='pixelcnn',title=bi('PixelCNN: which pixels may the model see?','PixelCNN：模型究竟可以看哪些像素'),description=bi('Build a masked image distribution, check every causal dependency and locate a blind spot.','构造掩码图像分布，逐位检查因果依赖，找出加深网络也补不上的盲区。'),sources=[PIXEL,GATED,PLUS],aliases=['PixelCNN','像素卷积网络','Gated PixelCNN'],prerequisites=['convolution','autoregressive-models','binary-cross-entropy'],related=['generative-models','variational-autoencoders','diffusion-models'],objectives=[bi('Explain spatial and RGB-channel masks.','解释空间掩码与RGB通道掩码。'),bi('Derive masked-convolution gradients and normalization.','推导掩码卷积梯度与归一化。'),bi('Measure exact likelihood and test answer leakage.','测量精确似然并检查答案泄漏。'),bi('Distinguish ordinary, gated and PixelCNN++ architectures.','区分普通、门控及PixelCNN++架构。')],quiz=dict(question=bi('Can a type-B hidden layer read its own spatial position safely?','B型隐藏层可以安全读取同一空间位置吗？'),options=[bi('Yes, if its input features already exclude the current target.','可以，前提是输入特征已排除当前目标。'),bi('No, all center weights must always be zero.','不可以，所有中心权重永远必须为零。'),bi('Yes, even if the first layer copies the target.','可以，即使首层直接复制了目标。')],answer=0,explanation=bi('A first-layer A mask removes the target. B may reuse a same-position hidden summary of earlier pixels.','首层A掩码排除了目标；B层可复用同位隐藏特征中较早像素的摘要。'))),
'elbo':dict(module='elbo',title=bi('The ELBO: a bound, its gap and a misleading sample','证据下界：下界、差距与一次误导人的采样'),description=bi('Derive the posterior-KL gap and calculate examples where a Monte Carlo estimate crosses the evidence.','推导后验KL差距，用手算与高斯例子解释采样估计为何可能越过证据。'),sources=[AEVB,REZENDE],aliases=['ELBO','evidence lower bound','证据下界','变分下界'],prerequisites=['conditional-probability','kl-divergence','gaussian'],related=['variational-inference','variational-autoencoders','reparameterization'],objectives=[bi('Derive the bound and identify its equality condition.','推导下界并判断等号条件。'),bi('Handle zeros and mismatched supports.','处理零概率与支持集不匹配。'),bi('Separate expectations from sampled estimates.','区分期望与采样估计。'),bi('Compute discrete and Gaussian posterior gaps.','计算离散与高斯后验差距。')],quiz=dict(question=bi('Must every sampled ELBO estimate stay below log evidence?','每一次采样的ELBO估计都必须低于对数证据吗？'),options=[bi('No. The lower-bound statement concerns its expectation.','不必，下界结论约束的是其期望。'),bi('Yes, if the samples are independent.','必须，只要样本独立。'),bi('Yes, if more than one sample is used.','必须，只要用了不止一个样本。')],answer=0,explanation=bi('For joint masses(.1,.4) and q=(.5,.5), one sampled value is log(.8), larger than log(.5).','联合质量(.1,.4)、q=(.5,.5)时，一种采样值为log(.8)，大于log(.5)。'))),
'reparameterization':dict(module='reparameterization',title=bi('Reparameterization: differentiate the sampling recipe','重参数化：对采样过程求导'),description=bi('Compare exact gradient moments, test a baseline bias and find why a discrete threshold breaks pathwise differentiation.','比较梯度估计的精确矩，检查基线偏差，解释离散阈值为何使路径求导失效。'),sources=[AEVB,REZENDE],aliases=['reparameterization trick','重参数化技巧','路径导数','pathwise gradient'],prerequisites=['gaussian','chain-rule','gradient-checking'],related=['variational-inference','variational-autoencoders','elbo'],objectives=[bi('Express a parameterized sample using fixed-distribution noise.','用固定分布噪声表达参数化样本。'),bi('Derive and compare pathwise and score gradients.','推导并比较路径与得分梯度。'),bi('Check gradients using common random numbers.','使用共同随机数核对梯度。'),bi('Diagnose biased baselines and discrete failures.','辨别有偏基线和离散情形失效。')],quiz=dict(question=bi('Why hold noise fixed during a finite-difference gradient check?','有限差分检查时为什么固定噪声？'),options=[bi('So both perturbations evaluate the same sampled objective.','让两次扰动计算同一个采样目标。'),bi('So all estimates equal the exact expectation.','让所有估计都等于精确期望。'),bi('So discrete thresholds become differentiable.','让离散阈值变得可微。')],answer=0,explanation=bi('Fresh noise adds sampling variation to the difference quotient; fixed noise isolates the parameter derivative.','新噪声会把采样波动混进差商；固定噪声才能单独检查参数导数。'))),
'variational-autoencoders':dict(module='vae',title=bi('Variational autoencoders: learning a decoder and its posterior','变分自编码器：一起学习解码器与后验'),description=bi('Train a six-parameter Gaussian VAE and compare reconstruction, marginal likelihood and posterior approximation.','训练六参数高斯VAE，逐项比较重建、边缘似然与后验近似。'),sources=[AEVB,REZENDE,TORCH],aliases=['VAE','variational autoencoder','变分自编码器'],prerequisites=['autoencoders','gaussian','maximum-likelihood','gradient-checking'],related=['elbo','reparameterization','generative-models'],objectives=[bi('Distinguish encoder, decoder and prior roles.','区分编码器、解码器与先验的角色。'),bi('Derive Gaussian KL and log-variance scaling.','推导高斯KL与对数方差尺度。'),bi('Train and gradient-check all six model parameters.','训练并检查全部六个参数的梯度。'),bi('Separate exact integration, sampled bounds and generative likelihood.','区分精确积分、采样界与生成似然。')],quiz=dict(question=bi('An encoder outputs log variance ℓ. What multiplies standard-normal noise?','编码器输出对数方差ℓ，标准正态噪声应乘什么？'),options=[bi('exp(ℓ/2), the standard deviation.','exp(ℓ/2)，即标准差。'),bi('exp(ℓ), the variance.','exp(ℓ)，即方差。'),bi('ℓ itself.','直接乘ℓ。')],answer=0,explanation=bi('Scaling unit-variance noise by exp(ℓ/2) produces variance exp(ℓ).','单位方差噪声乘exp(ℓ/2)，方差才是exp(ℓ)。')))}

def main():
    for topic,data in SETTINGS.items():
        folder=D/topic
        for name in ['en.mdx','zh.mdx','metadata.json']:
            assert not (folder/name).exists(), 'Never overwrite composed or revised drafts'
        meta={k:data[k] for k in ['aliases','prerequisites','related','objectives','sources','quiz']}
        with (folder/'metadata.json').open('x') as f: json.dump({topic:meta},f,ensure_ascii=False,indent=2);f.write('\n')
        for lang in ['en','zh']:
            body=(folder/(lang+'.body')).read_text(); assert body.count('@@PROGRAM@@')==1
            body=body.replace('@@PROGRAM@@','```python\n'+(P/f'preflight-012a/{data["module"]}.py').read_text().rstrip()+'\n```')
            for i,equation in enumerate(EQUATIONS[topic],1):
                marker=f'@@E{i}@@'; assert body.count(marker)==1
                body=body.replace(marker,'$$\n'+equation+'\n$$')
            assert '@@' not in body
            front=dict(topic=topic,locale=lang,title=data['title'][lang],description=data['description'][lang],kind='concept',level='advanced',sources=[s['id'] for s in data['sources']],version=1,review='written')
            with (folder/(lang+'.mdx')).open('x') as f:f.write('---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n\n'+body)
    print('Composed eight original bilingual manuscripts; no production registration.')

if __name__=='__main__':main()
