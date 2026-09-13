"""Compose four original 011o drafts once; never overwrite editorial revisions."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';D=P/'drafts-011o'
def bi(en,zh):return dict(en=en,zh=zh)
def source(id,title,authors,url,note,year=None,kind='documentation'):
 s=dict(id=id,title=title,authors=authors,url=url,kind=kind,accessed='2026-09-13',note=note)
 if year:s['year']=year
 return s
BOOK=source('generative-dlbook20-scoped','Deep Learning, Chapter 20: distribution representations and autoregressive networks','Ian Goodfellow; Yoshua Bengio; Aaron Courville','https://www.deeplearningbook.org/contents/generative_models.html',bi('Read chapter opening, Section20.10 introduction and20.10.7; current HTML is not a historical cutoff snapshot. Not the full chapter or its figures.','读取章开头、20.10导语及20.10.7；当前HTML不证明历史截点快照，未读全章或图。'),2016)
GEN=[BOOK,
source('generative-evaluation-theis-v3-scoped','A note on the evaluation of generative models (v3)','Lucas Theis; Aäron van den Oord; Matthias Bethge','https://arxiv.org/pdf/1511.01844v3',bi('Read abstract/introduction opening and Section3.2 mixture argument, Equations10–12; inspected PDF page5. v3 dated2016-04-24, first2015-11-05. No image experiment or full Parzen evaluation replicated.','读取摘要/引言开头与3.2混合论证式10—12，实看PDF第5页；v3为2016-04-24、首投2015-11-05。未复现图像或完整Parzen评测。'),2016,'paper'),
source('generative-gan-v1-mapping','Generative Adversarial Nets (v1): sampling construction','Ian J. Goodfellow; Jean Pouget-Abadie; Mehdi Mirza; Bing Xu; David Warde-Farley; Sherjil Ozair; Aaron Courville; Yoshua Bengio','https://arxiv.org/pdf/1406.2661v1',bi('Read selected Section2 categorization and Section3 generator mapping/objectives; inspected PDF page2. First version2014-06-10; no convergence proof or benchmark replication.','读取第2节部分分类和第3节生成映射/目标，实看PDF第2页；首版2014-06-10。未核收敛证明或复现基准。'),2014,'paper'),
source('generative-cs236-2023-coverage','CS236 Fall 2023: generative model syllabus','Stanford CS236 course staff','https://deepgenerativemodels.github.io/syllabus.html',bi('Read lecture topic rows as a coverage map only; no slides, videos or assignment solutions inspected.','只读课程主题行用于覆盖导航，未看幻灯片、视频或作业答案。'),2023),
source('generative-cs236-vae-bound','CS236 notes: latent variables and the variational bound','Aditya Grover and course contributors','https://deepgenerativemodels.github.io/notes/vae/',bi('Read Representation and Learning Directed Latent Variable Models through the ELBO/posterior-gap explanation (web lines26–107). No full gradient-estimation or implementation review; figures not reused.','读取表示与有向潜变量学习至ELBO/后验差距解释（网页26—107行）；未完整审梯度估计或实现，无图复用。')),
source('generative-cs236-flow-representation','CS236 notes: change of variables and normalizing flow representation','Aditya Grover and course contributors','https://deepgenerativemodels.github.io/notes/flow/',bi('Read change-of-variables definition and standard flow requirements (web lines11–56), not all later architectures or experimental claims.','读取变量替换定义和标准流条件（网页11—56行），未审全部后续架构或实验主张。')),
source('generative-song-score-2021-scoped','Generative Modeling by Estimating Gradients of the Data Distribution','Yang Song','https://yang-song.net/blog/2021/score/',bi('Read score matching/Langevin, low-density pitfalls and multiple-noise-scale introduction (web lines58–90). No later SDE/ODE likelihood derivation or image experiments reviewed.','读取score matching/Langevin、低密度困难和多噪声级开头（网页58—90行）；未审后续SDE/ODE似然推导或图像实验。'),2021)]
AR=[BOOK,
source('autoregressive-made-2015-scoped','MADE: Masked Autoencoder for Distribution Estimation','Mathieu Germain; Karol Gregor; Iain Murray; Hugo Larochelle','https://proceedings.mlr.press/v37/germain15.pdf',bi('Read Section3 factorization/loss, Section4 masks/direct connections/path proof, early4.1 and4.2 order distinctions; inspected PDF page3. No full architecture experiments or speed replication.','读取第3节分解/损失、第4节掩码/直接连接/路径证明及4.1开头和4.2顺序区别，实看PDF第3页；未审全部架构实验或复现速度。'),2015,'paper'),
source('autoregressive-nade-2011-scoped','The Neural Autoregressive Distribution Estimator','Hugo Larochelle; Iain Murray','https://proceedings.mlr.press/v15/larochelle11a/larochelle11a.pdf',bi('Read method Equations9–11, shared updates, complexity and separate output weights on PDF pages3–4; inspected page4/printed32. Algorithm1 zero initialization and additive Bernoulli terms conflict with the product definition; no author erratum claimed.','读取PDF3—4页方法式9—11、共享更新/复杂度和独立输出权重，实看第4页/印刷32页。算法1初始0和Bernoulli加号与乘积定义矛盾，不声称作者已发勘误。'),2011,'paper'),
source('autoregressive-made-514849-masks','MADE author implementation: degree offsets and masks at514849e','Mathieu Germain and contributors','https://github.com/mgermain/MADE/blob/514849eb9451311c02049f9e2d9a17fac589996a/MADE/mask_generator.py',bi('Read input/output degree initialization/reset and mask comparison, particularly lines19–32 and87–97. Commit2020-07-20; fixed tree lacks a license file. No source copying or upstream execution.','读取输入/输出度数初始化、reset和掩码比较，重点19—32及87—97行；提交2020-07-20，固定树无许可文件。没有源码复制或上游执行。'))]
EQUATIONS={
'generative-models':[
 r'p_\theta(x)\ge0,\quad\sum_{x\in\mathcal X}p_\theta(x)=1\quad\text{(discrete)},\qquad\int p_\theta(x)\,dx=1\quad\text{(continuous)}.',
 r'\mathcal L(P,Q)=-\sum_xP(x)\log Q(x)=H(P)+D_{\mathrm{KL}}(P\Vert Q).',
 r'Q_{\mathrm{ind}}(x)=\prod_{j=1}^{3}(1/2)^{x_j}(1/2)^{1-x_j}=1/8.',
 r'Q_{\pi,\theta}(x)=\sum_{z=1}^{K}\pi_z\prod_{j=1}^{D}\theta_{zj}^{x_j}(1-\theta_{zj})^{1-x_j}.',
 r'r_{xz}=\frac{\pi_z Q_z(x)}{\sum_{k=1}^K\pi_kQ_k(x)},\qquad c_z=\sum_xP(x)r_{xz}.',
 r'\pi_z^{\mathrm{new}}=c_z,\qquad\theta_{zj}^{\mathrm{new}}=\operatorname{clip}\!\left(\frac{\sum_xP(x)r_{xz}x_j}{c_z},\epsilon,1-\epsilon\right).',
 r'\operatorname{TV}(P,Q)=\frac12\sum_x|P(x)-Q(x)|,\qquad\operatorname{Valid}(Q;\mathcal V)=\sum_{x\in\mathcal V}Q(x).',
 r'R(x)\ge\alpha P(x)\quad\Longrightarrow\quad\log R(x)\ge\log P(x)+\log\alpha\quad\Longrightarrow\quad\mathcal L(P,R)-H(P)\le-\log\alpha.',
 r'R(0^D)=R(1^D)=\alpha/2+(1-\alpha)2^{-D},\qquad R(\{0^D,1^D\})=\alpha+(1-\alpha)2^{1-D}.'
],
'autoregressive-models':[
 r'p_\theta(x)=\prod_{j=1}^D p_\theta(x_j\mid x_{<j}).',
 r'\sum_{x_1}p(x_1)\sum_{x_2}p(x_2\mid x_1)\cdots\sum_{x_D}p(x_D\mid x_{<D})=1.',
 r'M^W_{ih}=\mathbf1[d_i\le m_h],\qquad M^V_{hj}=\mathbf1[m_h<d_j],\qquad M^A_{ij}=\mathbf1[d_i<d_j].',
 r'H_a=\tanh(X\bar W+b),\qquad Z=H_a\bar V+X\bar A+c.',
 r'J=\sum_{n=1}^Nw_n\sum_{j=1}^D[\operatorname{softplus}(Z_{nj})-X_{nj}Z_{nj}],\qquad\operatorname{softplus}(z)=\log(1+e^z).',
 r'\nabla_VJ=(H_a^\top E)\odot M^V,\qquad\nabla_AJ=(X^\top E)\odot M^A,\qquad\nabla_cJ=\sum_n E_{n,:}.',
 r'B=(E\bar V^\top)\odot(1-H_a^2),\qquad\nabla_WJ=(X^\top B)\odot M^W,\qquad\nabla_bJ=\sum_n B_{n,:}.',
 r'a_1=c_h,\qquad a_{j+1}=a_j+W_{:,j}x_j,\qquad h_j=\sigma(a_j).',
 r'P_*(x)=\frac12\prod_{j=2}^{4}0.9^{\mathbf1[x_j=x_{j-1}]}0.1^{\mathbf1[x_j\ne x_{j-1}]}.',
 r'\widetilde q(x)=\sigma(\kappa)^D,\qquad\sum_{x\in\{0,1\}^D}\widetilde q(x)=[2\sigma(\kappa)]^D.'
]}
SETTINGS={
'generative-models':dict(module='generative',level='intermediate',title=bi('Generative models: distributions, samples and the jobs between them','生成模型：分布、样本与中间的计算'),description=bi('Compare model families and use exact small distributions to separate likelihood, coverage and sample validity.','比较主要建模路线，用可枚举小分布区分似然、覆盖与样本有效性。'),sources=GEN,aliases=['generative models','生成模型','generative modeling','生成建模','生成模型的分类'],prerequisites=['probability-axioms','conditional-probability','maximum-likelihood'],related=['autoregressive-models','expectation-maximization','diffusion-models','energy-based-networks'],objectives=[bi('Distinguish probability evaluation, density, sampling and conditioning.','区分概率计算、密度、采样与条件生成。'),bi('Compare six model families by representation and computational tradeoffs.','按表示和计算取舍比较六类模型。'),bi('Derive and test a constrained Bernoulli-mixture update.','推导并验证约束Bernoulli混合更新。'),bi('Construct examples separating likelihood, coverage and validity.','构造似然、覆盖与有效性分离的例子。')],quiz=dict(question=bi('A model always generates a valid training pattern. Must its likelihood be good?','模型总能生成合法训练模式，似然一定好吗？'),options=[bi('No. It can omit another pattern that has positive true probability.','不一定。它可能漏掉真实概率为正的另一种模式。'),bi('Yes. Validity one forces zero KL divergence.','一定。有效率1必然使KL为0。'),bi('Yes, provided every bit marginal is one half.','一定，只要各比特边缘都是一半。')],answer=0,explanation=bi('The memorizer emits only000: every sample passes the rule, but probability zero on111 makes expected NLL infinite.','记忆器只生成000：每个样本都通过规则，但111概率为0使期望NLL无穷大。'))),
'autoregressive-models':dict(module='autoregressive',level='advanced',title=bi('Autoregressive models: build a joint distribution without leaking the answer','自回归模型：不偷看答案，怎样构造联合分布'),description=bi('Prove normalization, derive a masked network and test all gradients against a copying counterexample.','证明归一化，推导掩码网络全部梯度，用复制输入的反例检查概率是否合法。'),sources=AR,aliases=['autoregressive models','自回归生成模型','自回归模型','MADE','NADE','masked autoencoder for distribution estimation'],prerequisites=['conditional-probability','binary-cross-entropy','gradient-checking'],related=['generative-models','teacher-forcing','music-generation','attention'],objectives=[bi('Prove normalization by summing conditional factors in reverse order.','逆序对条件因子求和，证明联合归一化。'),bi('Map variable ordering to strict output masks and forbidden paths.','将变量顺序对应到严格输出掩码和禁止路径。'),bi('Derive masked-network gradients, including zero derivatives.','推导掩码网络梯度，包括被掩权重的零导数。'),bi('Compare parallel likelihood evaluation with sequential sampling and order changes.','比较并行似然计算、逐步采样和顺序变化。')],quiz=dict(question=bi('Can a copying network have low reconstruction loss but fail to define a joint probability?','复制网络能否重建损失很低，却不是联合概率模型？'),options=[bi('Yes. Seeing its own target can make the scores sum to more than one.','能。看见自身目标会让所有分数之和超过1。'),bi('No. Any sigmoid output guarantees a normalized joint.','不能。只要输出是sigmoid就保证联合归一化。'),bi('No. A low loss proves that no information leaked.','不能。低损失证明没有信息泄漏。')],answer=0,explanation=bi('Individual binary scores normalize only as valid prefix conditionals. The four-bit copying example sums to more than14.','各二元分数只有作为合法前缀条件才能组成归一化联合；四比特复制例子的总和超过14。')))}

def main():
 for topic,data in SETTINGS.items():
  folder=D/topic
  for name in ['en.mdx','zh.mdx','metadata.json']:assert not (folder/name).exists(),'Do not overwrite composed drafts'
  metadata={k:data[k] for k in ['aliases','prerequisites','related','objectives','sources','quiz']}
  with (folder/'metadata.json').open('x') as out:json.dump({topic:metadata},out,ensure_ascii=False,indent=2);out.write('\n')
  for lang in ['en','zh']:
   body=(folder/(lang+'.body')).read_text();assert body.count('@@PROGRAM@@')==1;body=body.replace('@@PROGRAM@@','```python\n'+(P/f'preflight-011o/{data["module"]}.py').read_text().rstrip()+'\n```')
   for i,equation in enumerate(EQUATIONS[topic],1):
    marker=f'@@E{i}@@';assert body.count(marker)==1;body=body.replace(marker,'$$\n'+equation+'\n$$')
   assert '@@' not in body
   front=dict(topic=topic,locale=lang,title=data['title'][lang],description=data['description'][lang],kind='concept',level=data['level'],sources=[s['id'] for s in data['sources']],version=1,review='written')
   with (folder/(lang+'.mdx')).open('x') as out:out.write('---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n\n'+body)
 print('Composed four complete bilingual generative drafts; no production registration.')
if __name__=='__main__':main()
