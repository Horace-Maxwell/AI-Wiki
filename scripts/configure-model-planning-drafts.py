"""Create 015d topic contracts once; sources record actual reading limits."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]; P=ROOT/'editorial/pending-015'
B=lambda zh,en:dict(zh=zh,en=en)
def source(id,title,authors,url,year,kind,zh,en):
 return dict(id=id,title=title,authors=authors,url=url,year=year,kind=kind,accessed='2026-09-23',note=B(zh,en))
book=source('sutton-barto-working-draft-model-planning-015d','Reinforcement Learning: An Introduction — second-edition working draft, chapter 8','Richard S. Sutton; Andrew G. Barto','https://web.stanford.edu/class/psych209/Readings/SuttonBartoIPRLBook2ndEd.pdf',2015,'book',
 '©2014/2015工作稿，非2018完成版。读物理PDF209—220，实看215；模型、Dyna、变化环境和Dyna-Q+脚注。未核后续优先扫掠算法；PDF SHA与范围存研究记录。',
 'Copyright2014/2015 working draft, not the final2018 edition. Read physical PDF209–220, viewed215: models, Dyna, changing environments and Dyna-Q+ footnote. Later prioritized-sweeping algorithm not audited; PDF hash and scope retained in research records.')
mbpo=source('janner-mbpo-2019-model-use-015d','When to Trust Your Model: Model-Based Policy Optimization — scoped methods','Michael Janner; Justin Fu; Marvin Zhang; Sergey Levine','https://proceedings.neurips.cc/paper/2019/hash/5faf461eff3099671ad63c6f3f094f7f-Abstract.html',2019,'paper',
 'NeurIPS32；读会议PDF1前1800字符及2—6全文，实看4/6。模型误差、策略分布变化、真实状态短分支、概率模型集成；未核完整附录、基准或转抄第5页编码含混公式。',
 'NeurIPS32; read first1800 characters of PDF1 and all text of2–6, viewed4/6. Model error, policy shift, short branches from real states and probabilistic ensembles; no complete appendix/benchmark audit or transcription of ambiguous PDF5 formulas.')
commit='96bc203617a70eba6b7784a8f876aaf218b2c914'
code=source('zhang-dyna-96bc203-methods-015d','Reinforcement Learning: An Introduction — fixed chapter 8 implementation','Shangtong Zhang and contributors','https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/'+commit+'/chapter08/maze.py',2024,'project',
 '固定提交2024-04-16；maze.py139—244、286—334，README1—8/45—68及MIT许可证核读。两级抽样、最后观测模型与真实计时；未执行/复制上游，非教材作者官方实现或整图复现。',
 'Fixed commit2024-04-16; read maze.py139–244/286–334, README1–8/45–68 and MIT license. Hierarchical sampling, last-observation model and real-time clock; no upstream execution/copying, not an official textbook-author implementation or figure replication.')
specs={
 'model-based-rl':dict(module='M',testClass='ModelTests',kind='concept',level='intermediate',formulas=7,
 title=B('基于模型的强化学习：先学世界，再决定往哪走','Model-based RL: learn the world before choosing a route'),
 description=B('从经验转移表做规划，算清模型误差、真实样本与模拟预算，识别未覆盖动作的陷阱。','Plan with empirical transitions, separate model error from real samples and computation, and expose an uncovered-action trap.'),
 aliases=['model-based RL','MBRL','基于模型的强化学习','模型式强化学习'],prerequisites=['markov-decision-processes','bellman-equations','value-iteration'],related=['dyna','world-models','muzero'],
 objectives=[B('从转移计数与奖励均值建立有限模型，用Bellman残差判断规划是否算完。','Build a finite model from transition counts and mean rewards; use a Bellman residual to assess planning.'),B('区分数值误差、模型误差和策略实际回报，并解释短模型分支的动机。','Separate numerical error, model error and real policy return, and explain short model branches.')],sources=[book,mbpo],sourceLocators={},
 quiz=dict(question=B('经验模型中的Bellman残差接近零，能说明什么？','What does a near-zero Bellman residual in an empirical model establish?'),options=[B('对该模型的规划接近固定点。','Planning is near a fixed point of that model.'),B('真实环境中的策略一定最优。','The policy is necessarily optimal in the real environment.'),B('没有见过的动作已经得到验证。','Unobserved actions have been validated.')],answer=0,explanation=B('残差衡量计算是否一致；模型与真实环境的差异需要另外评估。','A residual measures computational consistency; disagreement between the model and reality needs separate assessment.'))),
 'dyna':dict(module='D',testClass='DynaTests',kind='concept',level='intermediate',formulas=6,
 title=B('Dyna：让一条真实经验多用几次','Dyna: put a real transition to work more than once'),
 description=B('把直接价值学习、模型学习与模拟备份接起来，观察迷宫奖励怎样向起点传播。','Connect direct value learning, model learning and simulated backups, then watch maze rewards propagate toward the start.'),
 aliases=['Dyna','Dyna-Q','Dyna-Q+','Dyna architecture'],prerequisites=['model-based-rl','q-learning'],related=['experience-replay','mcts','value-iteration'],
 objectives=[B('实现真实更新、最后观测模型和随机规划三个环节，分别记录计算预算。','Implement real updates, a last-observation model and random planning while counting their budgets separately.'),B('辨别两级抽样、终止掩码及环境变化，并说明模型不能凭空发现捷径。','Distinguish hierarchical sampling, terminal masking and environment changes; explain why models cannot invent unseen shortcuts.')],sources=[book,code],sourceLocators={},
 quiz=dict(question=B('一处墙变成通道，但模型还保存旧的撞墙结果。只做普通Dyna-Q规划会怎样？','A wall opens, but the model retains the old collision. What does ordinary Dyna-Q planning alone do?'),options=[B('继续使用旧转移，直到新的真实经验修正模型。','Keep using the old transition until new real experience corrects it.'),B('从规划次数直接推断墙已消失。','Infer the opening from the number of planning updates.'),B('自动得到Dyna-Q+的全部探索机制。','Automatically acquire all Dyna-Q+ exploration mechanisms.')],answer=0,explanation=B('模拟只使用模型已有信息；环境变化必须通过真实观测发现。','Simulation uses the model’s current information; real observations must reveal the environmental change.')))}
ids={line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
for topic,spec in specs.items(): assert set([topic]+spec['prerequisites']+spec['related'])<=ids,(topic,set(spec['prerequisites'])-ids)
with (P/'settings-015d.json').open('x') as f: json.dump(specs,f,ensure_ascii=False,indent=2); f.write('\n')
print('Two contracts, three scoped sources; not published.')
