"""Assemble eight original012d bilingual manuscripts once; never overwrite edits."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';D=P/'drafts-012d'
def bi(en,zh):return dict(en=en,zh=zh)
def source(id,title,authors,url,year,en,zh,kind='paper'):
    return dict(id=id,title=title,authors=authors,url=url,year=year,kind=kind,accessed='2026-09-20',note=bi(en,zh))

DDPM=source('diffusion-ddpm-v2-method','Denoising Diffusion Probabilistic Models (v2): chain, variance and loss','Jonathan Ho; Ajay Jain; Pieter Abbeel','https://arxiv.org/abs/2006.11239v2',2020,
    'Read selected Sections2/3, Equations5–14, Algorithms1–2, decoder and final noiseless display; visually inspected PDF pages3–4. First2020-06-19; v2 dated2020-12-16, NeurIPS2020. No image benchmark or complete appendix review.',
    '核第2/3节选段、式5—14、算法1—2、解码器与末步无噪声展示；实看PDF第3—4页。首投2020-06-19，v2为2020-12-16，NeurIPS2020；未核图像基准或完整附录。')
DDPM_CODE=source('diffusion-ddpm-1e0dce-posterior','DDPM posterior and sampler at1e0dceb','Jonathan Ho and diffusion contributors','https://github.com/hojonathanho/diffusion/blob/1e0dceb3b3495bbe19116a5e1b3596cd0706c543/diffusion_tf/diffusion_utils.py',2020,
    'Read lines77–91,121–140,153–194: posterior coefficients, variance-log floor, noise MSE, optional x0 clipping and zero-based final noise mask. Commit2020-06-22. Root license not identified; reference only, no copied code or upstream execution.',
    '读77—91、121—140、153—194行：后验系数、方差log下界、噪声MSE、可选x0裁切与零索引末步噪声掩码。提交2020-06-22；根许可未确认，仅参考，无复制或执行。','documentation')
DDIM=source('diffusion-ddim-v4-sampling','Denoising Diffusion Implicit Models (v4): generalized sampling','Jiaming Song; Chenlin Meng; Stefano Ermon','https://arxiv.org/abs/2010.02502v4',2022,
    'Read Section3 Theorem1 and unshared-time parameter qualification,4.1 Equation12 and4.2 subsequences; inspected PDF page5. First2020-10-06; v4 dated2022-10-05, ICLR2021 work. No full appendix, later ODE proof or image benchmark replication.',
    '核第3节定理1及逐时刻不共享参数限定、4.1式12、4.2子序列，实看PDF第5页。首投2020-10-06，v4为2022-10-05，对应ICLR2021工作；未核全附录、后续ODE证明或复现图像基准。')
DDIM_CODE=source('diffusion-ddim-e8df66-generalized','DDIM generalized_steps and ddpm_steps ate8df66c','Jiaming Song and DDIM contributors','https://github.com/ermongroup/ddim/blob/e8df66cf02e457719930748b5c26e37e3126dfdd/functions/denoising.py',2024,
    'Read lines1–64: cumulative alpha, -1 endpoint, eta-based generalized update versus clipped x0/beta variance in ddpm_steps. Commit2024-07-26; full root MIT read. Reference only, no copied code or execution.',
    '读1—64行：累计alpha、−1端点、η广义更新与ddpm_steps的x0裁切/β方差差异。提交2024-07-26，根MIT全文已读；只参考，无复制或执行。','documentation')
SM=source('diffusion-hyvarinen-2005-boundary','Estimation of Non-Normalized Statistical Models by Score Matching','Aapo Hyvärinen','https://www.jmlr.org/papers/volume6/hyvarinen05a/hyvarinen05a.pdf',2005,
    'Read physical page3/printed697 objective, Theorem1 and regularity footnote, AppendixA opening and selected integration-by-parts lines on physical12–13. Inspected page3. JMLR6:695–709, published2005-04. No full asymptotic-theory or experiment review.',
    '核物理3页/印刷697的目标、定理1和正则性脚注，附录A开头及物理12—13页部分分部积分；实看第3页。JMLR6:695—709，2005-04发表；未核完整渐近理论或实验。')
DSM=source('diffusion-vincent-2011-denoising','A Connection Between Score Matching and Denoising Autoencoders','Pascal Vincent','https://www.iro.umontreal.ca/~vincentp/Publications/DenoisingScoreMatching_NeuralComp2011.pdf',2011,
    'Author-hosted journal version, Neural Computation23(7):1661–1674, July2011. Read physical6 Section4.1 and7 Section4.2 Equations4.3–4.5; inspected page7. Not the2010 report; no complete appendix or energy-network implementation review.',
    '作者托管期刊版，Neural Computation23(7):1661—1674，2011-07。核物理6页4.1和7页4.2式4.3—4.5，实看第7页；非2010技术报告，未核完整附录或能量网络实现。')
SDE=source('diffusion-score-sde-v2-html','Score-Based Generative Modeling through Stochastic Differential Equations (v2 HTML)','Yang Song; Jascha Sohl-Dickstein; Diederik P. Kingma; Abhishek Kumar; Stefano Ermon; Ben Poole','https://arxiv.org/html/2011.13456v2',2021,
    'Read official HTML Sections3.1–3.3 Equations5–7,4.3 Equation13, partialD.1 andD.2 Equations38–39, including TeX math. First2020-11-26; v2 dated2021-02-10, ICLR2021. PDF failed bounded retrieval and OpenReview showed a verification page; no PDF inspection or full matrix-diffusion/benchmark review.',
    '读官方HTML3.1—3.3式5—7、4.3式13、部分D.1和D.2式38—39，含TeX数学。首投2020-11-26，v2为2021-02-10，ICLR2021；PDF未通过有界下载、OpenReview出现验证页，无PDF实看或完整矩阵扩散/基准审查。')
SDE_CODE=source('diffusion-score-sde-0acb9e-reverse','Score SDE reverse/ODE builder at0acb9e0','Yang Song and score_sde contributors','https://github.com/yang-song/score_sde/blob/0acb9e0ea3b8cccd935068cd9c657318fbc6ce4c/sde_lib.py',2021,
    'Read lines75–104: score multiplier1 versus0.5 and zero ODE diffusion. Commit2021-08-26, official JAX implementation. Apache2.0 opening definitions only; no full license audit, copied code or execution.',
    '读75—104行：score系数1与0.5、ODE扩散置零。提交2021-08-26，官方JAX实现；Apache2.0仅读开头定义，未全面许可审查，无复制或执行。','documentation')
SDE_LOSS=source('diffusion-score-sde-0acb9e-loss','Score SDE time-conditioned loss at0acb9e0','Yang Song and score_sde contributors','https://github.com/yang-song/score_sde/blob/0acb9e0ea3b8cccd935068cd9c657318fbc6ce4c/losses.py',2021,
    'Read lines86–124: random positive time, Gaussian corruption, std-scaled loss and diffusion-weighted alternative. Same2021-08-26 commit and scoped Apache2.0 reading. No upstream execution or copied code.',
    '读86—124行：随机正时间、高斯腐蚀、按std缩放损失及扩散加权形式。同一2021-08-26提交、Apache2.0限定读取，无上游执行或复制。','documentation')
SDE_SAMPLER=source('diffusion-score-sde-0acb9e-euler','Score SDE Euler–Maruyama predictor at0acb9e0','Yang Song and score_sde contributors','https://github.com/yang-song/score_sde/blob/0acb9e0ea3b8cccd935068cd9c657318fbc6ce4c/sampling.py',2021,
    'Read lines184–198: negative physical dt, drift update and sqrt(-dt) noise. Same fixed commit; no complete predictor-corrector or architecture review. Original teaching code uses an explicitly positive reverse clock.',
    '读184—198行：负物理dt、漂移更新及sqrt(−dt)噪声。同一固定提交，未核完整预测器—校正器或架构；原创教学代码显式采用正反向时钟。','documentation')

SETTINGS={
'ddpm':dict(module='ddpm',title=bi('DDPM: noise prediction, reverse variance and what is actually learned','DDPM：噪声预测、反向方差与真正学到的量'),description=bi('Train a Gaussian denoiser to its analytic optimum, then separate variance choices, prior mismatch and sampling error.','把高斯去噪器训练到解析最优，再区分方差选择、先验差异和采样误差。'),
    sources=[DDPM,DDPM_CODE],aliases=['DDPM','denoising diffusion probabilistic model','去噪扩散概率模型'],prerequisites=['diffusion-models','gaussian','elbo'],related=['ddim','score-matching','score-sde'],
    objectives=[bi('Derive noisy marginals and x0-conditioned posteriors.','推导带噪边缘与给定x0的后验。'),bi('Relate noise MSE to weighted variational terms.','联系噪声MSE与带权变分项。'),bi('Fit all48 coefficients and verify the optimum.','拟合48个系数并核对最优解。'),bi('Separate mean learning, variance and prior errors.','区分均值学习、方差和先验误差。')],
    quiz=dict(question=bi('Does an optimal noise predictor uniquely determine the correct reverse variance?','最优噪声预测器能单独确定正确反向方差吗？'),options=[bi('No; the conditional mean leaves variance to specify.','不能，条件均值之外还需指定方差。'),bi('Yes; every variance policy becomes exact.','能，所有方差策略都会精确。'),bi('Yes, if the last step adds no noise.','能，只要最后一步不加噪声。')],answer=0,explanation=bi('The Gaussian example reaches the optimal predictor but different variance policies give different output variances.','高斯例子达到了最优预测器，不同方差策略仍产生不同输出方差。'))),
'ddim':dict(module='ddim',title=bi('DDIM: shorter paths, deterministic maps and finite-step error','DDIM：更短的路径、确定性映射与有限步误差'),description=bi('Vary the sampling grid and eta with an exact denoiser; see why a single jump loses variance.','用精确去噪器改变采样网格与η，观察一次跳跃为何丢失方差。'),
    sources=[DDIM,DDIM_CODE,DDPM],aliases=['DDIM','denoising diffusion implicit model','去噪扩散隐式模型'],prerequisites=['ddpm','gaussian'],related=['score-sde','diffusion-models'],
    objectives=[bi('Distinguish cumulative noise from single-step noise.','区分累计噪声与单步噪声。'),bi('Calculate a skipped generalized update.','计算一次广义跳步更新。'),bi('Identify which randomness eta removes.','识别η去掉哪部分随机性。'),bi('Measure finite-step error with analytic moments.','用解析矩衡量有限步误差。')],
    quiz=dict(question=bi('With eta zero, do different initial latents necessarily give the same output?','η为零时，不同初始潜变量一定得到相同输出吗？'),options=[bi('No; the map remains a function of its initial latent.','不一定，输出仍是初始潜变量的函数。'),bi('Yes; deterministic means constant.','一定，确定性意味着常数。'),bi('Yes, if more than one step is used.','一定，只要不止一步。')],answer=0,explanation=bi('Eta zero removes fresh transition noise, not the initial input distribution.','η为零去掉新的过渡噪声，不去掉初始输入分布。'))),
'score-matching':dict(module='score_matching',title=bi('Score matching: learn density slopes without a normalizer','分数匹配：不算归一化常数，学习密度斜率'),description=bi('Derive the implicit and denoising objectives, fit a quartic energy and test a boundary failure.','推导隐式与去噪目标，拟合四次能量，并检验边界失效反例。'),
    sources=[SM,DSM],aliases=['score matching','denoising score matching','DSM','分数匹配','去噪分数匹配'],prerequisites=['partial-derivatives','expectation-variance','gaussian-mixtures'],related=['ddpm','score-sde','energy-based-networks'],
    objectives=[bi('Separate spatial scores from parameter gradients.','区分空间score与参数梯度。'),bi('Derive score matching with its boundary term.','带着边界项推导分数匹配。'),bi('Compare denoising and smoothed-density targets.','比较去噪与平滑密度目标。'),bi('Verify a three-parameter fit and its limits.','核对三参数拟合及其边界。')],
    quiz=dict(question=bi('Why can the spatial score avoid the partition function?','空间score为什么可以避开配分函数？'),options=[bi('The partition function is constant with respect to the input.','配分函数相对于输入是常数。'),bi('Its parameter derivative is always zero.','它对参数的导数总为零。'),bi('Every energy is already normalized.','每个能量都已经归一化。')],answer=0,explanation=bi('The derivative is with respect to x; the normalizer can still depend on theta.','这里对x求导，归一化常数仍可依赖θ。'))),
'score-sde':dict(module='score_sde',title=bi('Score SDEs: reverse time, probability flow and numerical error','分数SDE：反向时间、概率流与数值误差'),description=bi('Compare a reverse SDE with its probability-flow ODE using an independent Gaussian solution.','用独立高斯解比较反向SDE及其概率流ODE。'),
    sources=[SDE,SDE_CODE,SDE_LOSS,SDE_SAMPLER],aliases=['score SDE','score-based SDE','probability flow ODE','分数随机微分方程','概率流ODE'],prerequisites=['score-matching','ddpm','normalizing-flows'],related=['ddim','diffusion-models'],
    objectives=[bi('Translate decreasing time into a positive reverse clock.','把递减时间换成正向反向时钟。'),bi('Derive the probability-flow half factor.','推导概率流的二分之一系数。'),bi('Check density through divergence and a Jacobian.','通过散度与雅可比核对密度。'),bi('Separate exact marginals from numerical samplers.','区分精确边缘与数值采样器。')],
    quiz=dict(question=bi('Does deleting only the reverse SDE noise yield the probability-flow ODE?','只删除反向SDE的噪声就能得到概率流ODE吗？'),options=[bi('No; the score coefficient in the drift must also change.','不能，还要改变漂移中的score系数。'),bi('Yes; every deterministic path is a probability flow.','能，每条确定性路径都是概率流。'),bi('Yes, if the score is exact.','能，只要score精确。')],answer=0,explanation=bi('Probability flow uses one half of the score correction; deleting noise alone changes the marginal evolution.','概率流的score修正系数为一半，只删噪声会改变边缘演化。'))),
}

def main():
    for topic,data in SETTINGS.items():
        folder=D/topic
        for name in ['en.mdx','zh.mdx','metadata.json']:assert not (folder/name).exists(),'Never overwrite drafts or corrections.'
        metadata={k:data[k] for k in ['aliases','prerequisites','related','objectives','sources','quiz']}
        with (folder/'metadata.json').open('x') as out:json.dump({topic:metadata},out,ensure_ascii=False,indent=2);out.write('\n')
        for lang in ['en','zh']:
            body=(folder/(lang+'.body')).read_text();assert body.count('@@PROGRAM@@')==1
            program=(P/f'preflight-012d/{data["module"]}.py').read_text().rstrip()
            body=body.replace('@@PROGRAM@@','```python\n'+program+'\n```')
            front=dict(topic=topic,locale=lang,title=data['title'][lang],description=data['description'][lang],kind='concept',level='advanced',sources=[s['id'] for s in data['sources']],version=1,review='written')
            with (folder/(lang+'.mdx')).open('x') as out:out.write('---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n\n'+body)
    print('Eight bilingual drafts assembled; no publication.')
if __name__=='__main__':main()
