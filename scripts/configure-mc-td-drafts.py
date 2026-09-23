"""Create six 014h topic contracts with scoped references; no article publication."""
from pathlib import Path
import json
import subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
def bi(en,zh):return dict(en=en,zh=zh)

def main():
    target=P/'settings-014h.json';assert not target.exists()
    existing=json.loads(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(JSON.stringify(sources))"],cwd=R,text=True))
    book=next(s for s in existing if s['id']=='rl-draft-2015');sources={book['id']:book}
    specs=[
      ('silver-prediction-2015-scoped','Lecture 4: Model-Free Prediction','David Silver','https://davidstarsilver.wordpress.com/wp-content/uploads/2025/04/lecture-4-model-free-prediction-.pdf','course',2015,
       'Author teaching page identifies the 2015 course; 2025 upload path is not the lecture year. Read PDF1,3–7,10–13,16–18,29,32,35,37,40–45. MC visit conventions, incremental means, TD targets, n-step returns, accumulating traces and explicitly offline equivalence. General bias/variance summaries are teaching heuristics, not unconditional variance or efficiency theorems. No slides/images copied.',
       '作者教学页标明2015课程，2025上传路径不是讲课年份。读PDF1、3—7、10—13、16—18、29、32、35、37、40—45。访问约定、增量均值、TD目标、多步回报、累积迹与明确离线等价。偏差/方差概括不能当作无条件方差或效率定理；不复制讲义/图片。'),
      ('silver-control-2015-scoped','Lecture 5: Model-Free Control','David Silver','https://davidstarsilver.wordpress.com/wp-content/uploads/2025/04/lecture-5-model-free-control-.pdf','course',2015,
       'Read PDF5,11,15,20,23 and visually inspected the image-only algorithm on PDF22. On/off-policy distinction, epsilon exploration, carried next action, GLIE and step-size conditions. Infinite state-action visitation is a separate assumption; a decaying epsilon schedule alone is not proved sufficient for arbitrary MDPs. Course year from author teaching page; no benchmark replication.',
       '读PDF5、11、15、20、23，实看只有算法图片的PDF22。同/异策略、epsilon探索、沿用下一动作、GLIE和步长条件。无限状态动作访问是独立假设，不能只用epsilon递减就保证任意MDP覆盖；年份据作者教学页，未复现基准。'),
      ('sutton-td-1988-scoped','Learning to Predict by the Methods of Temporal Differences','Richard S. Sutton','https://jmvidal.cse.sc.edu/library/sutton88a.pdf','paper',1988,
       'Read physical PDF1–2 only: journal identity, received1987/revised1988, successive-prediction idea, earlier systems and the author\'s claim of special-case formal results. Did not inspect the full convergence proofs or reproduce experiments; do not present broad abstract superiority claims as universal guarantees.',
       '仅读物理PDF1—2：期刊身份、1987收稿/1988修订、相邻预测差、早期系统以及作者对特定情形形式结果的主张。未核完整收敛证明或复现实验，不把摘要的广泛优越性主张写成普适保证。'),
      ('true-online-td-2014-scoped','True Online TD(lambda)','Harm van Seijen; Richard S. Sutton','https://proceedings.mlr.press/v32/seijen14.pdf','paper',2014,
       'Read PDF1–3, with PDF2–3 visually inspected, and PMLR publication metadata. Frozen-within-episode forward/backward equality, changed online estimates, conventional accumulating/replacing traces and alpha folded into the paper\'s trace. New online equivalence is an author claim from the introduction; algorithm/proof later in the paper and empirical comparisons were not audited or implemented here.',
       '读PDF1—3，PDF2—3实看，并核PMLR出版元数据。回合内冻结估计的前后向等价、在线估计改变、普通累积/替换迹，以及论文把alpha并入迹的约定。新在线等价只按引言作者主张介绍；后文新算法/证明及实验未审计或实现。'),
    ]
    for id,title,authors,url,kind,year,en,zh in specs:
        assert id not in {s['id'] for s in existing}
        sources[id]=dict(id=id,title=title,authors=authors,url=url,kind=kind,year=year,accessed='2026-09-23',note=bi(en,zh))
    rows=[
      ('monte-carlo-rl','monte_carlo','MonteCarlo',6,'intermediate',
       bi('Monte Carlo learning: count complete returns, not just visits','蒙特卡洛学习：统计完整回报，先说清怎么算访问'),
       bi('Compare first-visit and every-visit prediction, reject censored episodes and connect return estimates to policy improvement.','比较首次与每次访问预测，拒绝把截断当完整回合，并将回报估计连接到策略改进。'),
       ['rewards-returns','policies-values'],['temporal-difference','sarsa'],['rl-draft-2015','silver-prediction-2015-scoped'],['Monte Carlo RL','first-visit Monte Carlo','蒙特卡洛强化学习'],
       [bi('Calculate first-visit and every-visit estimates on an episode with a repeated state.','对含重复状态的回合计算首次/每次访问估计。'),bi('State the sampling assumptions and explain why control needs action coverage and policy improvement.','说明采样假设，解释控制为何还需要动作覆盖与策略改进。')],
       'PDF127–129 chapter5 opening/§5.1: complete episodic returns, first/every visits and iid versus dependent samples. Read2026-09-23.',
       bi('A state appears twice in one episode. Which return does first-visit MC use?','一个状态在同一回合出现两次，首次访问MC采用哪个回报？'),
       [bi('The return after its earliest occurrence in that episode.','该回合中最早出现位置之后的回报。'),bi('The return after its last occurrence because returns are computed backward.','最后一次出现之后的回报，因为回报从后往前算。'),bi('Both returns, with one visit added to the count.','两个回报都用，计数却只加一次。')],
       bi('Backward computation of returns does not change the chronological first-visit rule. Reset the seen-state set for each episode.','逆序计算回报不改变时间上的首次访问定义；每个新回合都要清空已访问集合。')),
      ('temporal-difference','td_prediction','TDPrediction',6,'intermediate',
       bi('Temporal-difference learning: update before the ending','时序差分：结局没到，也能更新估计'),
       bi('Derive TD(0), follow a reward across two episodes and separate terminal targets from artificial cutoffs.','推导TD(0)，追踪奖励跨两个回合传播，区分真正终止与人为截断的目标。'),
       ['policies-values','rewards-returns'],['monte-carlo-rl','n-step-returns'],['rl-draft-2015','silver-prediction-2015-scoped','sutton-td-1988-scoped'],['TD(0)','temporal-difference learning','时序差分'],
       [bi('Compute a TD error using the pre-update value table.','用更新前的价值表计算TD误差。'),bi('Explain bootstrapping bias and the separate assumptions required for tabular convergence.','解释自举偏差及表格收敛所需的独立条件。')],
       'PDF158–159 §6.1 sample backups, TD(0) and fixed-policy target; PDF167–168 cautions about batch versus online comparisons. Read2026-09-23.',
       bi('A time limit stops a continuing transition at a nonterminal state. Should its bootstrap value automatically be zero?','时间限制在非终止状态切断了一次持续转移，自举值应自动设零吗？'),
       [bi('No; retain the continuation estimate under the continuing-task interpretation.','不应；按持续任务解释保留后续价值估计。'),bi('Yes; every end of a data file is environmental termination.','应该；任何数据文件结束都等于环境终止。'),bi('Only if the reward is positive.','仅当奖励为正时设零。')],
       bi('An external collection cutoff does not remove future rewards from the task. True environmental termination does.','采集时间截断不从任务中删除未来奖励；真正环境终止才会。')),
      ('sarsa','sarsa','Sarsa',6,'intermediate',
       bi('SARSA: learn from the action you actually take next','SARSA：用真正要执行的下一动作学习'),
       bi('Carry a sampled next action into the next step and distinguish exploratory policy values from greedy targets.','将已采样的下一动作带到下一步，区分探索策略价值与贪心目标。'),
       ['temporal-difference','policies-values'],['q-learning','eligibility-traces'],['rl-draft-2015','silver-control-2015-scoped'],['SARSA','on-policy TD control','同策略时序差分控制'],
       [bi('Implement the five-element SARSA transition without resampling the carried action.','实现SARSA五元转移，沿用下一动作而不重新采样。'),bi('Distinguish a fixed exploration rate from GLIE and state the visitation and step-size conditions.','区分固定探索率与GLIE，说明访问和步长条件。')],
       'PDF168–169 §6.4/Fig6.9: state-action transitions, carried action, terminal row zero; old draft personal-communication convergence remark is not a new published proof. Read2026-09-23.',
       bi('The sampled next action has Q=1 while another action has Q=4. With reward0 and gamma0.9, what is the SARSA target?','采样的下一动作Q=1，另一个动作Q=4；奖励0、gamma0.9，SARSA目标是多少？'),
       [bi('0.9, using the sampled action.','0.9，采用已采样动作。'),bi('3.6, always taking the maximum.','3.6，始终取最大值。'),bi('2.25, the unweighted mean.','2.25，采用不加权平均。')],
       bi('The sampled next action is part of the target and the subsequent interaction; replacing it by max changes the algorithm.','采样动作同时进入目标与下一次交互；改成max就改变了算法。')),
      ('n-step-returns','n_step','NStep',6,'intermediate',
       bi('N-step returns: wait for rewards, then bootstrap','n步回报：先等几步奖励，再接上估计'),
       bi('Compute delayed targets, flush pending updates at the boundary and track which value table supplies the bootstrap.','计算延迟目标，在边界补完等待更新，并标明自举使用哪一版价值表。'),
       ['temporal-difference','rewards-returns'],['td-lambda','sarsa'],['rl-draft-2015','silver-prediction-2015-scoped'],['n-step returns','multi-step TD','多步回报'],
       [bi('Compute a target whose horizon ends before, at or beyond termination.','计算窗口在终止前、终止时及越过终止时的目标。'),bi('Schedule each update once, with no reward from beyond its availability time.','让每个位置只更新一次，且不偷用当时尚不可得的奖励。')],
       'PDF183–184 §7.1, viewed183. Eq7.1 visibly omits the reward after gamma²; use the correct indexed sum, cross-checked with Silver PDF32 and direct arithmetic. Read2026-09-23.',
       bi('An episode ends before n rewards arrive. What happens to updates still waiting?','回合在凑齐n个奖励之前结束，尚在等待的更新怎么办？'),
       [bi('Flush them using rewards through termination, with zero terminal continuation.','用截至终止的奖励补完更新，终止后续价值为零。'),bi('Discard them all.','全部丢弃。'),bi('Borrow rewards from the next reset episode.','借用重置后下一回合的奖励。')],
       bi('Each pending start still has a defined complete return. A collection cutoff instead requires a declared continuation estimate.','每个等待位置仍有定义好的完整回报；采集截断则需明确的后续估计。')),
      ('eligibility-traces','traces','EligibilityTraces',6,'intermediate',
       bi('Eligibility traces: which earlier visits still receive credit?','资格迹：哪些较早访问还会分到这次误差？'),
       bi('Compare accumulating and replacing traces on repeated visits, then propagate an actual TD error through both.','在重复访问中比较累积迹与替换迹，再将真实TD误差沿两者传播。'),
       ['temporal-difference'],['td-lambda','sarsa'],['rl-draft-2015','silver-prediction-2015-scoped','true-online-td-2014-scoped'],['eligibility traces','accumulating traces','资格迹'],
       [bi('Derive a tabular trace from visit history and distinguish accumulation from replacement.','从访问历史推导表格资格迹，区分累积与替换。'),bi('Apply trace-weighted TD updates in the correct order and reset traces at a new episode.','按正确顺序执行迹加权TD更新，在新回合重置资格迹。')],
       'PDF191–192 §7.3/Fig7.7 decay, accumulating traces, TD updates; PDF194–195 replacing traces and online/offline distinction. Read2026-09-23.',
       bi('A state is revisited while its decayed trace is0.5184. What does a replacing trace become?','再次访问某状态时，它衰减后的迹为0.5184；替换迹会变成多少？'),
       [bi('1; the previous trace is replaced.','1，替换先前的迹。'),bi('1.5184; every trace must accumulate.','1.5184，所有迹都必须累积。'),bi('0; revisits receive no credit.','0，再次访问不分配信用。')],
       bi('Accumulating would add1. Replacing sets the visited component to1 while other components continue to decay.','累积迹才加1；替换迹将当前分量设为1，其余分量继续衰减。')),
      ('td-lambda','td_lambda','TDLambda',7,'advanced',
       bi('TD(lambda): the conditions behind two views','TD(lambda)：两种视角相等，需要什么条件？'),
       bi('Build finite lambda returns, verify offline forward/backward equality and compute an online counterexample.','构造有限lambda回报，核验离线前后向等价，计算在线反例。'),
       ['n-step-returns','eligibility-traces'],['temporal-difference','monte-carlo-rl'],['rl-draft-2015','true-online-td-2014-scoped'],['TD(lambda)','TD(λ)','lambda-return','lambda回报'],
       [bi('Derive finite-episode lambda weights including the final residual mass.','推导有限回合lambda权重，包括最后剩余的全部权重。'),bi('Prove frozen-value accumulating-trace equivalence and show why ordinary online updates differ.','证明冻结价值时累积迹等价，并用计算说明普通在线更新为何不同。')],
       'PDF187 §7.2 finite lambda-return tail; PDF191–192 and195–196 §7.3–7.4 offline equality, online differences and true-online context. New algorithm theorem not independently audited. Read2026-09-23.',
       bi('Does ordinary online TD(lambda) always equal the frozen-value offline lambda-return update?','普通在线TD(lambda)是否总等于冻结价值的离线lambda回报更新？'),
       [bi('No; changed intermediate values generally change the later TD errors.','不等；中间价值改变，后续TD误差通常也改变。'),bi('Yes, for any step size and repeated visits.','相等，无论步长和重复访问如何。'),bi('Yes, whenever lambda is nonzero.','相等，只要lambda非零。')],
       bi('The offline identity uses one fixed value table throughout the episode. True-online methods target a different online forward view.','离线恒等式在整个回合中使用同一价值表；true-online方法对应另一种在线前向视角。')),
    ]
    ids={line.split('|')[0] for line in (R/'src/data/catalogue.txt').read_text().splitlines() if '|' in line};settings={}
    for topic,module,cls,formulas,level,title,description,prereqs,related,refs,aliases,objectives,locator,question,options,explanation in rows:
        assert set([topic,*prereqs,*related])<=ids,topic
        assert len({x.lower() for x in aliases})==len(aliases),topic
        settings[topic]=dict(module=module,testClass=cls,kind='concept',formulas=formulas,level=level,title=title,description=description,prerequisites=prereqs,related=related,aliases=aliases,objectives=objectives,sources=[sources[x] for x in refs],sourceLocators={'rl-draft-2015':locator},quiz=dict(question=question,options=options,answer=0,explanation=explanation))
    with target.open('x') as f:json.dump(settings,f,ensure_ascii=False,indent=2);f.write('\n')
    for topic in settings:(P/'drafts-014h'/topic).mkdir(parents=True,exist_ok=True)
    print('Six contracts; four new sources, one exact reuse, 37 planned equation pairs. No manuscripts published.')

if __name__=='__main__':main()
