"""Create six fresh 014g contracts with three new scoped sources and one reuse."""
from pathlib import Path
import json
import subprocess

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'


def bi(en,zh):return dict(en=en,zh=zh)


def main():
    target=P/'settings-014g.json';assert not target.exists()
    old=json.loads(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(JSON.stringify(sources))"],cwd=R,text=True))
    book=next(s for s in old if s['id']=='rl-draft-2015')
    specs=[
        ('kaelbling-rl-survey-1996-scoped','Reinforcement Learning: A Survey','Leslie Pack Kaelbling; Michael L. Littman; Andrew W. Moore','https://publications.ri.cmu.edu/storage/publications/pub_files/pub1/kaelbling_l_p_1996_1/kaelbling_l_p_1996_1.pdf','paper',1996,
         bi('Read physical PDF1–2: identity, publication month, interaction framing, behavioral search versus value-based methods and delayed consequences. No full survey, original benchmark reproduction or source-figure reuse.', '读物理PDF1—2：身份、发表月、交互框架、行为搜索与价值方法及延迟后果；未通读综述、复现原基准或复用图。')),
        ('bertsekas-mit6231-discounted-2015','MIT 6.231 Fall 2015 — discounted dynamic programming, Lectures 15–16','Dimitri P. Bertsekas','https://ocw.mit.edu/courses/6-231-dynamic-programming-and-stochastic-control-fall-2015/dae6c8dca97f89b45bd0d7877a5433c9_MIT6_231F15_Notes.pdf','course',2015,
         bi('Read PDF167–168,173–175,179–180 and182–185; viewed175. Bounded discounted costs, policy/optimality operators, contraction, residual certificate and PI/VI. Diagrams181/184 were only partially legible as text. Tutorial switches cost minimization to reward maximization; affine reward-plus-transition maps are not called linear.', '读PDF167—168、173—175、179—180及182—185；实看175页。有限折扣有界代价、策略/最优算子、压缩性、残差证书和PI/VI。181/184图只有部分可读提取文本。教学改用奖励最大化，不把含常数奖励的仿射映射称作线性。')),
        ('ng-harada-russell-shaping-1999-scoped','Policy invariance under reward transformations: Theory and application to reward shaping','Andrew Y. Ng; Daishi Harada; Stuart Russell','https://ai.stanford.edu/~ang/papers/shaping-icml99.pdf','paper',1999,
         bi('Text extraction was unreadable; directly viewed PDF1,3,4. Identity, additive shaping, finite-state/proper-episode conditions and Theorem1 potential difference. No proof of necessity, benchmark, bicycle experiment or unrestricted reward-invariance claim audited. Tutorial separately derives the finite-trajectory boundary term.', '文本提取乱码，实际查看PDF1、3、4。身份、加性塑形、有限状态/适当终止条件及定理1势差；未审核必要性证明、基准、自行车实验或无限制的奖励不变性结论。教学另推有限轨迹边界项。')),
    ]
    sources={book['id']:book}
    for key,title,authors,url,kind,year,note in specs:
        assert not any(s['id']==key or s['url']==url for s in old),(key,url)
        sources[key]=dict(id=key,title=title,authors=authors,url=url,kind=kind,year=year,accessed='2026-09-23',note=note)
    rows=[
        ('reinforcement-learning','interaction','InteractionProblem',5,'beginner',bi('Reinforcement learning: learn from the consequences of acting','强化学习：从行动的后果中学习'),bi('Interact with a small environment, compare learned policy choices with model-derived values, and separate learning from planning.','在小环境中实际交互，对照学到的策略选择与模型值，区分学习和规划。'),['markov-decision-processes'],['rewards-returns','policies-values','q-learning'],['rl-draft-2015','kaelbling-rl-survey-1996-scoped'],['reinforcement learning','RL','强化学习问题框架'],
         [bi('Identify the agent, observations, actions, reward, episode boundary and learning feedback in a concrete loop.','在具体循环中识别智能体、观测、动作、奖励、回合边界和学习反馈。'),bi('Run finite candidate-policy search from sampled episodes and distinguish sample estimates from known-model references.','通过采样回合搜索有限候选策略，区分样本估计与已知模型参照。')],
         'PDF1 identity;15–16 interaction and supervised-learning contrast;73–75 episodic/discounted returns and zero-reward absorbing completion;84 policy/value definitions. Read2026-09-23; exact existing2014–2015 working-draft Source object retained.',
         bi('A planner receives the full transition and reward tables and computes an optimal policy. Has this alone shown learning from experience?','规划器拿到完整转移和奖励表，算出了最优策略。这本身证明了从经验学习吗？'),
         [bi('No; that is model-based planning unless an additional learning step is actually performed.','没有；若未实际增加学习步骤，这属于已知模型上的规划。'),bi('Yes; every Bellman backup is a new real-world observation.','是；每次贝尔曼备份都是新的真实观测。'),bi('Yes; any optimal policy proves an agent explored.','是；最优策略必然证明智能体探索过。')]),
        ('rewards-returns','returns','RewardsReturns',7,'intermediate',bi('Rewards and returns: when does changing the score change the task?','奖励与回报：改分数会不会改任务？'),bi('Compute discounted returns, inspect truncation and derive when reward shifts or potential shaping preserve preferences.','计算折扣回报，检查截断，推导奖励平移或势函数塑形何时保持偏好。'),['reinforcement-learning','expectation-variance'],['policies-values','bellman-equations'],['rl-draft-2015','ng-harada-russell-shaping-1999-scoped'],['rewards and returns','discounted return','奖励与回报'],
         [bi('Calculate return with the correct time index, terminal boundary and omitted-tail bound.','按正确时间下标、终止边界和遗漏尾项界计算回报。'),bi('Construct a variable-length episode counterexample to constant reward-shift invariance and derive the shaping boundary term.','构造变长回合的常数奖励平移反例，并推导塑形边界项。')],
         'PDF71 reward hypothesis framed as a hypothesis,73–75 return/discount/absorbing completion. Read2026-09-23, not the completed2018 edition.',
         bi('Does subtracting one from every reward before termination always preserve the best episodic policy?','在终止前每次奖励都减一，总会保持最优回合策略吗？'),
         [bi('No; policies with different episode lengths can incur different total shifts.','不会；不同回合长度可能累计不同的平移量。'),bi('Yes; an additive constant never matters in sequential decisions.','会；序列决策中的加性常数从不影响结果。'),bi('Only the name of the algorithm matters.','只取决于算法名称。')]),
        ('policies-values','values','PoliciesValues',7,'intermediate',bi('Policies and values: whose future does a value describe?','策略与价值：这个价值描述谁的未来？'),bi('Solve a stochastic policy, compute action values and discounted occupancy, and distinguish two kinds of policy mixtures.','求解随机策略的价值、动作值和折扣占据分布，分清两种策略混合。'),['rewards-returns','linear-systems'],['policy-evaluation','bellman-equations'],['rl-draft-2015','bertsekas-mit6231-discounted-2015'],['policies and values','state value','action value','策略与价值函数'],
         [bi('Relate a policy, its induced transition matrix, state values and one-action-then-policy values.','联系策略、诱导转移矩阵、状态值及先做一个动作再按策略行动的价值。'),bi('Derive normalized discounted occupancy and explain why per-state randomization differs from selecting a whole policy once.','推导归一化折扣占据分布，解释逐状态随机化与开局只选一次整套策略的区别。')],
         'PDF84 definitions3.10–3.11,104–105 fixed-policy expectation/backups; occupancy is an original finite-matrix derivation from those equations. Read2026-09-23.',
         bi('What does q_pi(s,a) mean?','q_pi(s,a)表示什么？'),
         [bi('Take a once in s, then follow pi for subsequent actions.','在s先执行一次a，之后按pi选择动作。'),bi('Repeat a forever regardless of the state.','无论状态如何都永远重复a。'),bi('Always follow the optimal policy after a, even if pi is suboptimal.','即使pi不最优，执行a后也总按最优策略行动。')]),
        ('policy-evaluation','evaluation','PolicyEvaluation',6,'intermediate',bi('Policy evaluation: solve the value of a fixed rule','策略评估：算清一条固定规则的价值'),bi('Compare linear-system evaluation with synchronous and in-place Bellman sweeps, and stop with an explicit error certificate.','对照线性方程解、同步与原地贝尔曼扫描，用明确误差证书停止。'),['policies-values','bellman-equations'],['policy-iteration','value-iteration'],['rl-draft-2015','bertsekas-mit6231-discounted-2015'],['policy evaluation','iterative policy evaluation','策略评估'],
         [bi('Derive and solve the fixed-policy Bellman linear system without changing the policy.','推导并求解固定策略的贝尔曼线性系统，不在评估中改策略。'),bi('Compare update orders and use the current Bellman residual to certify value error under discounting.','比较更新顺序，并在折扣条件下用当前贝尔曼残差给出价值误差证书。')],
         'PDF104–105 §4.1 policy evaluation, known dynamics, simultaneous equations and two-array versus in-place sweeps. Read2026-09-23.',
         bi('If a fixed-policy Bellman residual is delta and gamma is less than one, what value-error bound follows from contraction?','固定策略贝尔曼残差为delta、gamma小于一时，压缩性给出什么价值误差界？'),
         [bi('delta / (1 - gamma), under the stated finite discounted model.','在所述有限折扣模型下，为delta / (1 - gamma)。'),bi('Exactly zero whenever a policy stays unchanged.','只要策略不变，误差就恰好为零。'),bi('delta times the number of observed episodes, without other assumptions.','无需其他假设，等于delta乘观测回合数。')]),
        ('policy-iteration','policy_iteration','PolicyIteration',6,'intermediate',bi('Policy iteration: evaluate a rule, then improve it','策略迭代：先评估规则，再改进规则'),bi('Track two successive improvements, handle tied actions consistently, and distinguish exact guarantees from tolerance-based stopping.','追踪两次连续改进，一致处理同分动作，区分精确保证与容差停止。'),['policy-evaluation'],['value-iteration','q-learning'],['rl-draft-2015','bertsekas-mit6231-discounted-2015'],['policy iteration','Howard policy iteration','策略迭代'],
         [bi('Explain the policy-improvement inequality and reproduce the full evaluation/improvement sequence.','解释策略改进不等式，复算完整评估与改进序列。'),bi('Prevent tie cycling and report a residual-based bound when numerical tolerance permits a small remaining advantage.','防止同分策略循环，并在数值容差容许剩余小优势时报告残差误差界。')],
         'PDF108–111 §4.2–4.3 improvement, monotonic sequence and Fig4.3 explicit tie-cycling warning; viewed111. Read2026-09-23.',
         bi('Several actions have exactly equal best values. Why retain the current action if it is one of them?','多个动作具有完全相同的最佳价值；若当前动作就在其中，为什么保留它？'),
         [bi('It avoids meaningless policy changes and possible cycling among equally good rules.','可以避免无意义的策略变化以及同样好的规则之间循环。'),bi('It proves floating-point evaluation has no error.','能证明浮点评估完全没有误差。'),bi('It allows ignoring actions with strictly higher values.','因此可以忽略价值严格更高的动作。')]),
        ('value-iteration','value_iteration','ValueIteration',7,'intermediate',bi('Value iteration: stable actions do not mean converged values','价值迭代：动作不变，价值未必收敛'),bi('Apply optimality backups, extract a greedy policy and check both value error and policy-loss bounds.','执行最优性备份，提取贪心策略，检查价值误差与策略损失界。'),['policies-values','bellman-equations'],['policy-evaluation','policy-iteration'],['rl-draft-2015','bertsekas-mit6231-discounted-2015'],['value iteration','Bellman optimality backup','价值迭代'],
         [bi('Derive the maximum-over-actions backup and its contraction for finite discounted models.','推导对动作取最大值的备份及其在有限折扣模型中的压缩性。'),bi('Distinguish a stable extracted policy from converged values and calculate residual certificates with their discount dependence.','区分提取策略稳定与价值收敛，计算残差证书及其折扣依赖。')],
         'PDF114–115 §4.4/fig4.5 optimality backups, stopping and policy extraction. MIT175 supports contraction certificate; the greedy-policy bound is derived explicitly in the tutorial. Read2026-09-23.',
         bi('The greedy actions are unchanged across two value-iteration sweeps. Can you stop and claim the value estimates are accurate?','两次价值迭代扫描的贪心动作没有变化，可以停止并声称价值估计已准确吗？'),
         [bi('No; check the value residual or another justified error certificate.','不能；还要检查价值残差或其他有依据的误差证书。'),bi('Yes; policy stability forces all value errors to zero.','能；策略稳定会让所有价值误差归零。'),bi('Yes, provided the action IDs are sorted.','能，只要动作ID排好序。')]),
    ]
    ids={line.split('|')[0] for line in (R/'src/data/catalogue.txt').read_text().splitlines() if '|' in line};settings={}
    for topic,module,cls,formulas,level,title,description,prereqs,related,refs,aliases,objectives,locator,question,options in rows:
        assert set([topic,*prereqs,*related])<=ids,topic
        assert len({x.lower() for x in aliases})==len(aliases)
        assert len(objectives)>=2
        settings[topic]=dict(module=module,testClass=cls,kind='concept',formulas=formulas,level=level,title=title,description=description,prerequisites=prereqs,related=related,aliases=aliases,objectives=objectives,sources=[sources[x] for x in refs],sourceLocators={'rl-draft-2015':locator},quiz=dict(question=question,options=options,answer=0,explanation=options[0]))
    with target.open('x') as f:json.dump(settings,f,ensure_ascii=False,indent=2);f.write('\n')
    for topic in settings:(P/'drafts-014g'/topic).mkdir(parents=True,exist_ok=True)
    print('Six contracts; three new sources, one exact existing source reuse. No manuscripts published.')


if __name__=='__main__':main()
