"""One-shot 015b topic contracts; refuses to replace an existing settings file."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'editorial/pending-015/settings-015b.json'


def bi(zh, en):
    return {'zh': zh, 'en': en}


def source(identifier, title, authors, url, year, zh, en, kind='paper'):
    return dict(id=identifier, title=title, authors=authors, url=url, kind=kind, year=year,
                accessed='2026-09-23', note=bi(zh, en))


s = {}
s['pg'] = source('sutton-policy-gradient-1999-scoped', 'Policy Gradient Methods for Reinforcement Learning with Function Approximation — scoped theorem reading',
    'Richard S. Sutton; David McAllester; Satinder Singh; Yishay Mansour',
    'https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation.pdf', 1999,
    'PDF1核身份，2—4全文；实看3/4。区分平均回报、起始折扣访问量及兼容逼近的正交和导数条件；未核后续完整证明或复现实验。',
    'Identity on PDF1; read2–4 and viewed3/4. Average reward, discounted occupancy and both compatible-approximation conditions. No later full proof audit or experiment replication.')
s['rf'] = source('williams-reinforce-1992-scoped', 'Simple Statistical Gradient-Following Algorithms for Connectionist Reinforcement Learning — scoped original-paper reading',
    'Ronald J. Williams', 'https://doi.org/10.1007/BF00992696', 1992,
    '出版社元数据：1992年5月、Machine Learning8:229—256。出版社PDF失败后读gwern原文镜像：PDF1身份、4—7全文，6实看。核条件独立基线与期望梯度；未核全部延迟奖励章节/附录。',
    'Publisher metadata: May1992, Machine Learning8:229–256. Publisher PDF failed; original-paper mirror at gwern read on PDF1 for identity and4–7 in full, viewed6. Conditional baseline independence and expected gradient only; later delayed-reward chapters and appendices unaudited.')
s['ac'] = source('konda-actor-critic-1999-scoped', 'Actor-Critic Algorithms — scoped assumptions and recursions',
    'Vijay R. Konda; John N. Tsitsiklis', 'https://papers.neurips.cc/paper_files/paper/1999/file/6449f44a102fde848669bdd9eb6b76fa-Paper.pdf', 1999,
    '读PDF1—5，实看5。有限链、平均成本、线性评论家特征与两时间尺度；未读6—7完整条件/证明。常步长有限回合玩具不继承原收敛结论。',
    'Read PDF1–5, viewed5. Finite chains, average cost, linear critic features and two timescales. Full conditions/proof on6–7 unread; a constant-step episodic toy does not inherit that convergence result.')
s['gae'] = source('schulman-gae-v6-scoped', 'High-Dimensional Continuous Control Using Generalized Advantage Estimation — arXiv v6',
    'John Schulman; Philipp Moritz; Sergey Levine; Michael I. Jordan; Pieter Abbeel', 'https://arxiv.org/pdf/1506.02438v6', 2018,
    '初稿2015-06-08，ICLR2016，所选v6为2018-10-20。读PDF1—5，实看5；核gamma-just、TD和GAE，不将其未折扣目标的代理与常规折扣梯度混同。未核后续成绩表/附录。',
    'First2015-06-08, ICLR2016, selected v6 dated2018-10-20. Read PDF1–5, viewed5; gamma-just, TD and GAE, keeping its undiscounted-objective surrogate distinct from the ordinary discounted gradient. Later result tables and appendices unread.')
s['trpo'] = source('schulman-trpo-2015-scoped', 'Trust Region Policy Optimization — scoped surrogate and practical update',
    'John Schulman; Sergey Levine; Philipp Moritz; Michael Jordan; Pieter Abbeel', 'https://proceedings.mlr.press/v37/schulman15.pdf', 2015,
    '出版社核32nd ICML2015、PMLR37:1889—1897，未照抄PDF31st误标。读PDF1—6，实看3/4。原成本最小化、old||new KL、最大状态界与平均约束分开；未核7—9成绩或另附证明。',
    'Publisher confirms32nd ICML2015, PMLR37:1889–1897; PDF footer mislabels31st. Read PDF1–6, viewed3/4. Cost-minimization sign, old||new KL and distinction between maximum-state bound and average constraint. No later table or separate proof audit.')
s['ppo'] = source('schulman-ppo-2017-v2-scoped', 'Proximal Policy Optimization Algorithms — arXiv v2 methods',
    'John Schulman; Filip Wolski; Prafulla Dhariwal; Alec Radford; Oleg Klimov', 'https://arxiv.org/pdf/1707.06347v2', 2017,
    '初稿2017-07-20，v2为2017-08-28。读PDF1—5，实看3/5；剪切是代理下界，非概率比硬约束。PDF5式10/11末项指数印错，教学以有限展开T-t-1核算；未复现结果表。',
    'First2017-07-20, v2 dated2017-08-28. Read PDF1–5, viewed3/5. Clipping bounds the surrogate, not ratios. Printed last-term exponents in PDF5 Eqs10/11 corrected to T-t-1 by finite expansion; no benchmark replication.')
commit = '038665d62d569055401d91856abb287263096178'
for key, path, title, zh, en in [
 ('intro', 'docs/spinningup/rl_intro3.rst', 'Spinning Up — scoped policy-gradient derivation',
  '固定提交。读rl_intro3行1—124、277—344、389—461；VPG文档1—100。有限回合推导、score零均值与基线。README/许可证全读；VPG源码仅缓存未核读，不执行或复制上游。',
  'Fixed commit. Read rl_intro3 lines1–124,277–344,389–461 and VPG docs1–100: finite-horizon derivation, zero-mean score and baselines. README/license fully read; VPG code cached but unread. No upstream execution or copying.'),
 ('spintrpo', 'docs/algorithms/trpo.rst', 'Spinning Up — scoped TRPO documentation and TF1 implementation',
  '读文档1—134、TF1 trpo.py行1—96及165—328、core.py全161行。PyTorch文件只是桩。文档/Gaussian用new||old、分类实现用old||new；教学明确方向。MIT参考，不执行或复制上游。',
  'Read docs1–134, TF1 trpo.py1–96,165–328 and all161 core.py lines. PyTorch file is a stub. Docs/Gaussian use new||old; categorical code uses old||new. MIT reference, no upstream execution or copying.'),
 ('spinppo', 'docs/algorithms/ppo.rst', 'Spinning Up — scoped PPO documentation and PyTorch buffer/update',
  '读文档1—139、PyTorch ppo.py行1—86、224—289、302—328。核GAE、冻结旧logp与早停；近似KL可为负，早停不回滚，原标准化无零方差保护。MIT参考，未执行或复制上游。',
  'Read docs1–139; PyTorch ppo.py1–86,224–289,302–328. GAE, fixed old logp and early stopping; sample KL may be negative, stopping does not roll back, normalization lacks a zero-variance guard. MIT reference, no upstream execution or copying.')]:
    s[key] = source('spinup-'+key+'-038665d-scoped', title, 'OpenAI; Joshua Achiam and contributors',
                    'https://github.com/openai/spinningup/blob/'+commit+'/'+path, 2020, zh, en, 'project')

specs = [
 ('policy-gradients','pg','PolicyGradientTests',6,'策略梯度：给动作概率求导','Policy gradients: differentiate action probabilities',
  '用四条轨迹核对梯度，解释时间折扣、访问分布和动作无关基线。','Check a gradient with four trajectories and separate time discounts, occupancy and action-independent baselines.',
  ['markov-decision-processes','expectation-variance','chain-rule'],['reinforce','actor-critic'],['policy gradient theorem','PG','策略梯度定理'],['pg','intro'],
  [('从轨迹概率推导score-function梯度，并写对外层折扣。','Derive the score-function gradient from trajectory probabilities with the correct outer discount.'),('用穷举和有限差分检验同一目标，说明基线不改变期望的条件。','Check one objective by enumeration and finite differences, stating when a baseline preserves the expectation.')],
  ('两步目标为E[r0+0.9r1]，第二步reward-to-go乘score后还需什么系数？','For E[r0+0.9r1], what factor multiplies the second-step reward-to-go score?', [('0.9，保留奖励在总目标中的时间权重。','0.9, retaining its time weight in the total objective.'),('1，reward-to-go已经含全部时间权重。','1, because reward-to-go already contains every time weight.'),('0，第一步已计算全部回报。','0, because the first step already accounts for all return.')], '第二步相对回报从当前时刻起折扣，还需gamma^t才能还原起始目标。','The relative return discounts from the current time; gamma^t restores the start-state objective.')),
 ('reinforce','rf','ReinforceTests',5,'REINFORCE：用完整回合调整动作概率','REINFORCE: adjust action probabilities from complete episodes',
  '运行两步环境中的真实采样训练，解释reward-to-go、基线和梯度方差。','Run sampled training in a two-step environment and inspect reward-to-go, baselines and gradient variance.',
  ['policy-gradients','monte-carlo-rl'],['actor-critic','advantage-estimation'],['Monte Carlo policy gradient','蒙特卡洛策略梯度'],['rf','pg','intro'],
  [('实现冻结策略和基线的整批回合更新，不让当前样本泄漏进基线。','Implement episodic batch updates with frozen policies and baselines, avoiding current-sample baseline leakage.'),('计算Bernoulli梯度方差，解释价值基线不是普遍最优。','Calculate Bernoulli gradient variance and explain why the value baseline is not universally optimal.')],
  ('p=0.8、奖励等于动作时，哪个标量基线使logit梯度方差为零？','With p=0.8 and reward equal to the action, which scalar baseline gives zero logit-gradient variance?', [('0.2，因为两个动作产生相同梯度0.16。','0.2, because both actions produce gradient0.16.'),('0.8，因为状态价值必定最优。','0.8, because state value is always optimal.'),('0，任何基线都会增大方差。','0, because every baseline increases variance.')], '最优标量基线按score平方加权；此例为1-p，而非期望奖励p。','The optimal scalar baseline weights by squared score; here it is1-p, not expected reward p.')),
 ('actor-critic','ac','ActorCriticTests',6,'Actor–Critic：策略学习和价值学习怎样配合','Actor–critic: coordinate policy and value learning',
  '手算TD误差，运行有限回合演员和评论家，区分自举偏差与状态基线。','Calculate TD errors and train an episodic actor and critic, separating bootstrap bias from state baselines.',
  ['policy-gradients','temporal-difference'],['reinforce','advantage-estimation'],['actor critic','演员评论家','策略价值双学习'],['ac','pg','gae'],
  [('解释TD误差何时在条件期望上给出优势，以及近似下一状态价值如何引入偏差。','Explain when TD error estimates advantage in conditional expectation and how approximate next-state values can bias it.'),('分别实现演员和半梯度评论家更新，正确处理终止与截断。','Implement actor and semi-gradient critic updates separately with correct termination and truncation handling.')],
  ('奖励2、V=0.4、下一值10、gamma=0.9，真终止时TD误差是多少？','With reward2, V=0.4, next value10 and gamma=0.9, what is terminal TD error?', [('1.6，终止切断自举。','1.6, because termination removes bootstrap.'),('10.6，必须保留下一值。','10.6, because next value must remain.'),('2，基线也应删除。','2, because the baseline must also disappear.')], 'delta=r-V；若只是外部时间截断且任务继续，则保留自举得到10.6。','delta=r-V; an external time limit on a continuing task instead keeps the bootstrap and gives10.6.')),
 ('advantage-estimation','ga','AdvantageTests',6,'优势估计：把一串TD误差加起来','Advantage estimation: accumulate a sequence of TD errors',
  '推导有限片段GAE，手算lambda边界，防止把新回合残差串进旧回合。','Derive finite-fragment GAE, check lambda limits and prevent traces crossing episode resets.',
  ['actor-critic','eligibility-traces'],['ppo','trpo'],['GAE','generalized advantage estimation','广义优势估计'],['gae','spinppo'],
  [('从多步自举推导TD残差加权和及逆向递推。','Derive weighted TD-residual sums and their reverse recurrence from multi-step bootstrap returns.'),('区分自举掩码和迹延续掩码，说明有限片段lambda=1仍依赖末值。','Distinguish bootstrap and trace-continuation masks, retaining the endpoint value at lambda=1 on a finite fragment.')],
  ('遇到外部时间截断，下一状态仍有价值，应怎样处理GAE？','At an external time limit with a valuable continuing next state, how should GAE handle the boundary?', [('保留末值自举，切断到重置后回合的残差链。','Keep endpoint bootstrap and stop the residual chain before the reset episode.'),('两者都切断，截断等于任务终止。','Remove both, treating truncation as task termination.'),('两者都保留，拼接的新回合也可递推。','Keep both and recurse into the reset episode.')], '自举估计未观测的继续回报；重置后的残差属于另一条轨迹。','Bootstrap estimates unobserved continuation; post-reset residuals belong to another trajectory.')),
 ('trpo','tr','TrustRegionTests',6,'TRPO：先找更新方向，再检查分布变化','TRPO: find an update direction, then check the distribution change',
  '计算Fisher方向并回溯，区分真实KL检查、局部二阶近似与逐状态理论界。','Compute a Fisher direction and backtrack, separating measured KL, local quadratic models and maximum-state theory.',
  ['policy-gradients','kl-divergence','positive-definite'],['ppo','advantage-estimation'],['trust region policy optimization','信任域策略优化','natural policy gradient'],['trpo','spintrpo'],
  [('推导KL约束的局部自然梯度步，并用矩阵向量积求解。','Derive a locally KL-constrained natural-gradient step and solve it with matrix-vector products.'),('用实际old||new KL和代理改善回溯，说明平均约束的局限。','Backtrack on measured old||new KL and surrogate improvement, stating the limit of average constraints.')],
  ('平均KL低于0.01，是否保证每个状态KL都低于0.01？','Does mean KL below0.01 guarantee every state KL is below0.01?', [('不能，稀有状态的大变化可被较小权重掩盖。','No; a rare state can have a large change with a small weight.'),('能，因为KL非负。','Yes, because KL is nonnegative.'),('能，只要用共轭梯度。','Yes, as long as conjugate gradient is used.')], '权重0.001的状态KL=1.614时，平均贡献仅0.001614。','A state with weight0.001 and KL1.614 contributes only0.001614 to the mean.')),
 ('ppo','pp','PPOTests',6,'PPO：剪切代理目标，不是把策略锁在区间内','PPO: clip a surrogate, not the policy itself',
  '逐段求导剪切目标，用真实采样和大步反例检查旧概率、优势及KL早停。','Differentiate clipping branches and inspect frozen old probabilities, advantages and KL stopping with sampled updates.',
  ['policy-gradients','advantage-estimation'],['trpo','actor-critic'],['PPO-Clip','proximal policy optimization','近端策略优化'],['ppo','spinppo'],
  [('按优势正负计算剪切代理及梯度，区分有益和有害方向。','Compute the clipped surrogate and gradient for either advantage sign, separating favorable and harmful directions.'),('冻结批次中的旧概率和优势，解释早停为何不能回滚先前超限。','Freeze old probabilities and advantages within a batch and explain why stopping does not undo an earlier overshoot.')],
  ('epsilon=0.2、优势=-2、ratio=1.3时，剪切代理贡献是多少？','With epsilon=0.2, advantage=-2 and ratio=1.3, what is the clipped contribution?', [('-2.6，min保留坏方向的惩罚。','-2.6, because min retains the harmful-direction penalty.'),('-2.4，所有ratio都替换为1.2。','-2.4, because every ratio becomes1.2.'),('0，超出区间梯度总为零。','0, because every out-of-range gradient is zero.')], 'min(-2.6,-2.4)=-2.6；只有有益方向超过阈值才出现平坦分支。','min(-2.6,-2.4)=-2.6; only exceeding the favorable-direction threshold creates a flat branch.')),
]
settings = {}
for (topic, module, klass, formulas, zh, en, dz, de, prerequisites, related, aliases, refs, objectives, quiz) in specs:
    qz, qe, options, ez, ee = quiz
    settings[topic] = dict(module=module, testClass=klass, kind='concept', formulas=formulas, level='advanced',
        title=bi(zh,en), description=bi(dz,de), prerequisites=prerequisites, related=related, aliases=aliases,
        objectives=[bi(*x) for x in objectives], sources=[s[k] for k in refs], sourceLocators={},
        quiz=dict(question=bi(qz,qe), options=[bi(*x) for x in options], answer=0, explanation=bi(ez,ee)))
if __name__ == '__main__':
    assert not OUT.exists(), 'Never overwrite an existing editorial contract'
    catalogue = {x.split('|')[0] for x in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in x}
    for topic, spec in settings.items():
        assert topic in catalogue
        assert set(spec['prerequisites']+spec['related']) <= catalogue, (topic, set(spec['prerequisites']+spec['related'])-catalogue)
    OUT.write_text(json.dumps(settings,ensure_ascii=False,indent=2)+'\n')
    print('Six topic contracts; nine scoped source candidates; publication unchanged.')
