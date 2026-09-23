"""Create five 014i editorial contracts from scoped source readings."""
from pathlib import Path
import json,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
def bi(en,zh):return dict(en=en,zh=zh)
def main():
 target=P/'settings-014i.json';assert not target.exists()
 existing=json.loads(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(JSON.stringify(sources))"],cwd=R,text=True))
 book=next(s for s in existing if s['id']=='rl-draft-2015');sources={book['id']:book}
 specs=[
 ('auer-ucb-2002-scoped','Finite-time Analysis of the Multiarmed Bandit Problem','Peter Auer, Nicolò Cesa-Bianchi, Paul Fischer','https://homes.di.unimi.it/cesa-bianchi/Pubblicazioni/ml-02.pdf','paper',2002,
 'Read physical PDF1–3 and the Fact1/Theorem1 proof on8–9; directly viewed3. Fixed independent arm reward streams in[0,1], expected regret, initialization and completed-pull clock, inverse-gap bound and union over possible sample counts. No full UCB2/epsilon proof or original benchmark replication.',
 '读物理PDF1—3、8—9的Fact1与Theorem1证明，实看3。固定独立臂奖励流、[0,1]支持、期望遗憾、初始化与已完成拉取时钟、gap倒数界及可能样本次数的并集；未核完整UCB2/epsilon证明或复现原基准。'),
 ('russo-thompson-2020-v3-scoped','A Tutorial on Thompson Sampling — arXiv v3','Daniel J. Russo, Benjamin Van Roy, Abbas Kazerouni, Ian Osband, Zheng Wen','https://arxiv.org/pdf/1707.02038v3','paper',2020,
 'Read PDF1 and13–16 of explicit2020-07-14 arXivv3; metadata separately records first preprint2017 and journal2018. Beta-Bernoulli updating, parameter rather than outcome samples, probability matching and reported simulation conditions. Figure3.1 was not visually inspected; neither the10000-run experiments nor later theory chapters were replicated/audited.',
 '读明确2020-07-14的arXivv3物理PDF1、13—16；元数据另记2017初稿、2018期刊。核Beta-Bernoulli更新、参数而非结果采样、概率匹配及作者实验条件；未实看图3.1，未复现10000次实验或核后文理论。'),
 ('silver-exploration-2015-scoped','Lecture 9: Exploration and Exploitation','David Silver','https://davidstarsilver.wordpress.com/wp-content/uploads/2025/04/lecture-9-exploration-and-exploitation.pdf','course',2015,
 'Author teaching page dates the course2015, not its2025 upload. Read PDF1,3–20,22,24–25,28,30,33; directly viewed20. Its bottom regret formula uses gaps instead of inverse gaps; use Auer Theorem1, not this slide, for the bound. Constant exploration, probability matching and contextual feedback only; no universal TS optimality claim. Alpha/beta success conventions follow Russo, not the reversed slide28/30 labels. Link-only, no slide reuse.',
 '年份据作者2015教学页而非2025上传路径。读PDF1、3—20、22、24—25、28、30、33，实看20；底部遗憾式误用gap而非倒数，界采用Auer定理1。核固定探索、概率匹配和上下文反馈，不宣称TS普遍最优；alpha/beta成功约定采用Russo，与28/30反向标签分开。只链接，不复制讲义。'),
 ('li-contextual-2010-scoped','A Contextual-Bandit Approach to Personalized News Article Recommendation','Lihong Li, Wei Chu, John Langford, Robert E. Schapire','https://www.schapire.net/papers/www10.pdf','paper',2010,
 'Read PDF1 metadata/abstract,2§2.1,3§3.1 and5§4 including Algorithm3/Theorem1 proof; directly viewed4 Algorithm1 and§4 opening. Disjoint LinUCB and fixed accepted-count replay with i.i.d. events and uniform logging. Hybrid model and later experimental tables not audited; abstract12.5% is not a verified reproduction. Teaching alpha is a tuning parameter, not an unrestricted confidence guarantee.',
 '读PDF1元数据/摘要、2的2.1节、3的3.1节、5的第4节含算法3/定理1证明；实看4的算法1与第4节开头。核disjoint LinUCB、独立同分布事件/均匀日志/固定接受数replay。混合模型和后文实验表未核，摘要12.5%不当复现；教学alpha是调参，不作无条件置信保证。'),
 ]
 for sid,title,authors,url,kind,year,en,zh in specs:
  assert sid not in {x['id'] for x in existing};sources[sid]=dict(id=sid,title=title,authors=authors,url=url,kind=kind,year=year,accessed='2026-09-23',note=bi(en,zh))
 rows=[
 ('exploration-exploitation','exploration','Exploration',6,'beginner',
 bi('Exploration and exploitation: when is another try worth it?','探索与利用：多试一次，什么时候值得？'),
 bi('Separate greedy choices from informed choices; compare constant and decaying exploration with an explicit noise-lock example.','区分当前估计与真实收益，用噪声锁定例子比较固定探索和两种递减速度。'),
 ['reinforcement-learning','random-variables'],['multi-armed-bandits','ucb','thompson-sampling'],
 ['rl-draft-2015','silver-exploration-2015-scoped'],['exploration-exploitation','epsilon-greedy','探索利用权衡'],
 [bi('Compute epsilon-greedy action probabilities including ties and exploratory greedy picks.','计算含同分及探索时仍选最优估计动作的epsilon概率。'),bi('Distinguish constant exploration cost, insufficient exploration and finite-seed evidence.','区分固定探索成本、探索不足与有限种子实验证据。')],
 'PDF46–48 and50: greedy/epsilon feedback tradeoff and task-dependent examples;55 distinguishes directed uncertainty exploration. Read2026-09-23; same2014–2015 working-draft Source retained.',
 bi('Two actions have different estimates. With epsilon0.2, how often is the currently greedy action selected?','两个动作估计不同，epsilon为0.2；当前贪心动作被选的概率是多少？'),
 [bi('0.9: exploitation0.8 plus its share0.1 of exploration.','0.9：利用0.8，加探索分到的0.1。'),bi('0.8: exploration can never select it.','0.8：探索不能选择它。'),bi('1.0: estimates remove uncertainty.','1.0：有估计就没有不确定性。')],
 bi('Uniform exploration samples all actions, including the greedy action. It does not mean always choose a different action.','均匀探索从全部动作中采样，包括贪心动作；并非总选择另一个动作。')),
 ('multi-armed-bandits','bandits','Bandits',6,'beginner',
 bi('Multi-armed bandits: learn from the reward you get to see','多臂老虎机：从你实际看到的奖励学习'),
 bi('Define partial feedback, update arm means and separate pseudo-regret from a noisy observed reward shortfall.','定义部分反馈、更新各臂均值，区分伪遗憾和带噪声的观测收益差。'),
 ['random-variables','exploration-exploitation'],['ucb','thompson-sampling','contextual-bandits'],
 ['rl-draft-2015','auer-ucb-2002-scoped'],['multi-armed bandit','MAB','多臂赌博机'],
 [bi('Audit which rewards and counts a learner is allowed to use.','核对学习器可以使用哪些奖励与计数。'),bi('Derive the gap-count identity and explain why observed shortfall can be negative.','推导差距乘计数恒等式，解释观测收益差为何可能为负。')],
 'PDF45–48 feedback and sample averages;51–52 incremental mean and distinction from constant-step tracking. Read2026-09-23; no replication of the Gaussian ten-arm testbed.',
 bi('An optimal Bernoulli arm wins on every pull in a short run. Can realized reward exceed T times its mean?','一个最优Bernoulli臂在短期运行中次次获奖，实际总奖励能超过T乘该臂均值吗？'),
 [bi('Yes; reward noise can make observed shortfall negative, while pseudo-regret remains zero.','能；奖励噪声可让观测收益差为负，伪遗憾仍为零。'),bi('No; the mean is a hard upper bound on each run.','不能；均值是每次运行的硬上界。'),bi('Yes, so the arm is no longer optimal.','能，所以该臂不再最优。')],
 bi('An expectation is not a pathwise limit. Pseudo-regret sums mean gaps of the chosen arms rather than realized noise.','期望不是单路径上限；伪遗憾累加所选臂的均值差，而不是实际噪声。')),
 ('ucb','ucb','UCB',7,'intermediate',
 bi('Upper confidence bounds: why an uncertain arm gets another turn','置信上界：不确定的臂为什么还能再试一次'),
 bi('Build UCB1 from empirical means and uncertainty radii; track initialization, the global clock and the inverse-gap regret bound.','由经验均值与不确定半径构造UCB1，核清初始化、全局时钟及gap倒数遗憾界。'),
 ['multi-armed-bandits','concentration-inequalities'],['thompson-sampling','contextual-bandits'],
 ['auer-ucb-2002-scoped','rl-draft-2015','silver-exploration-2015-scoped'],['UCB1','upper confidence bound','置信上界'],
 [bi('Compute indices from completed pulls without dividing by zero or confusing local and global counts.','从已完成拉取计算指数，避免除零及混淆局部/全局计数。'),bi('State the stochastic bounded-reward assumptions and distinguish a theorem from an empirical curve.','说清随机有界奖励假设，区分定理与经验曲线。')],
 'PDF55–56 §2.6 UCB selection and limits; actual guarantee and clock convention follow Auer PDF3/8–9. Read2026-09-23; historical remarks are not current impossibility claims.',
 bi('A rarely sampled arm has a lower empirical mean but a higher UCB index. Which does UCB1 choose?','很少被采样的臂经验均值较低，但UCB指数更高；UCB1选哪个？'),
 [bi('The higher-index arm; the exploration radius is part of the decision.','选指数更高的臂，探索半径参与决策。'),bi('Always the larger empirical mean.','永远选经验均值更大的臂。'),bi('Always the smaller count, ignoring both indices.','永远选计数小的臂，无需计算指数。')],
 bi('The index combines mean and uncertainty. Neither the mean nor the visit count alone determines the action.','指数结合均值和不确定性，单看均值或访问次数都不够。')),
 ('thompson-sampling','thompson','Thompson',6,'intermediate',
 bi('Thompson sampling: draw a plausible model, then choose','汤普森采样：先抽一个可能的模型，再做选择'),
 bi('Update Beta-Bernoulli beliefs, sample success probabilities and test probability matching without confusing parameters with outcomes.','更新Beta-Bernoulli信念，采样成功概率，检验概率匹配并区分参数与结果。'),
 ['multi-armed-bandits','bayes-theorem'],['ucb','contextual-bandits'],
 ['russo-thompson-2020-v3-scoped','silver-exploration-2015-scoped'],['Thompson sampling','posterior sampling','后验采样'],
 [bi('Update only the selected arm and derive its Beta posterior moments.','只更新被选臂，推导其Beta后验矩。'),bi('Explain probability matching and why posterior-mean greedy selection differs.','解释概率匹配及其与后验均值贪心的区别。')],
 '',
 bi('In Beta-Bernoulli Thompson sampling, what is sampled before choosing an arm?','Beta-Bernoulli汤普森采样在选臂前抽取什么？'),
 [bi('A success-probability parameter from each posterior.','从每个后验抽成功概率参数。'),bi('A hypothetical binary reward, then update every arm.','抽虚拟二元奖励，再更新全部臂。'),bi('Only the posterior mean, with no randomness.','只取后验均值，不含随机性。')],
 bi('The draw represents a plausible model. Only the real observed reward updates the selected posterior.','样本表示一种可能模型，只有实际观测奖励才更新被选臂后验。')),
 ('contextual-bandits','contextual','Contextual',7,'intermediate',
 bi('Contextual bandits: the best action can depend on the situation','上下文老虎机：最好的动作取决于当前情境'),
 bi('Use disjoint LinUCB on two synthetic contexts and evaluate a frozen policy with correctly sampled replay data.','在两个合成情境上运行disjoint LinUCB，用正确采样的回放日志评估冻结策略。'),
 ['multi-armed-bandits','ridge-regression'],['ucb','thompson-sampling','off-policy-evaluation'],
 ['li-contextual-2010-scoped','rl-draft-2015','silver-exploration-2015-scoped'],['contextual bandit','LinUCB','上下文多臂老虎机'],
 [bi('Compute arm-specific ridge estimates and update only the chosen arm.','计算逐臂岭估计，只更新选中的臂。'),bi('Explain fixed-match replay under uniform logs and demonstrate nonuniform selection bias.','解释均匀日志下固定匹配数回放，展示非均匀筛选偏差。')],
 'PDF60–61 §2.8 contextual action mapping and immediate-reward distinction from a full MDP. Read2026-09-23; implementation/replay sourced to Li2010.',
 bi('A log chose actions nonuniformly. Is simply averaging matching rewards guaranteed unbiased for a target policy?','日志不均匀选择动作，直接平均与目标策略匹配的奖励，保证无偏吗？'),
 [bi('No; matching can alter the context distribution unless the evaluation is corrected.','不保证；若不校正，筛选会改变上下文分布。'),bi('Yes; dropping mismatches always removes bias.','保证，丢弃不匹配样本总能消除偏差。'),bi('Yes; enough data makes every selection mechanism equivalent.','保证，数据多就使所有选择机制等价。')],
 bi('The simple replay proof uses uniform action logging and i.i.d. events. More rows do not fix a systematically biased selection rule.','简单回放证明使用均匀动作日志和独立同分布事件；增加数据不能修复系统性筛选偏差。')),
 ]
 ids={x.split('|')[0] for x in (R/'src/data/catalogue.txt').read_text().splitlines() if '|' in x};settings={}
 for topic,module,cls,formulas,level,title,description,prereqs,related,refs,aliases,objectives,locator,question,options,explanation in rows:
  assert set([topic,*prereqs,*related])<=ids,(topic,set([topic,*prereqs,*related])-ids)
  assert len(set(a.lower() for a in aliases))==len(aliases)
  settings[topic]=dict(module=module,testClass=cls,kind='concept',formulas=formulas,level=level,title=title,description=description,prerequisites=prereqs,related=related,aliases=aliases,objectives=objectives,sources=[sources[s] for s in refs],sourceLocators={'rl-draft-2015':locator} if locator else {},quiz=dict(question=question,options=options,answer=0,explanation=explanation))
 with target.open('x') as f:json.dump(settings,f,ensure_ascii=False,indent=2);f.write('\n')
 for topic in settings:(P/'drafts-014i'/topic).mkdir(parents=True,exist_ok=True)
 print('Five contracts; four new sources, one exact reuse, 32 planned formula pairs. No manuscripts yet.')
if __name__=='__main__':main()
