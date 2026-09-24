"""One-shot original 015c contracts; never overwrite any settings file."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'editorial/pending-015'
B=lambda zh,en:dict(zh=zh,en=en)

def source(key,title,authors,url,year,zh,en,kind='paper'):
    return dict(id=key,title=title,authors=authors,url=url,year=year,kind=kind,accessed='2026-09-23',note=B(zh,en))

s={}
s['dpg']=source('silver-dpg-2014-methods-scoped','Deterministic Policy Gradient Algorithms — scoped derivation','David Silver; Guy Lever; Nicolas Heess; Thomas Degris; Daan Wierstra; Martin Riedmiller','https://proceedings.mlr.press/v32/silver14.html',2014,
 'PDF2—5文本，实看4/5；补充材料网页行0—266。核未归一化访问量、离策略近似和兼容动作梯度条件；未核完整实验或全部附录。',
 'Read PDF2–5, viewed4/5; supplement web lines0–266. Unnormalized occupancy, off-policy approximation and compatible action-gradient conditions; no full experiment or appendix audit.')
s['ddpg']=source('lillicrap-ddpg-v6-methods-scoped','Continuous control with deep reinforcement learning — arXiv v6 methods','Timothy P. Lillicrap; Jonathan J. Hunt; Alexander Pritzel; Nicolas Heess; Tom Erez; Yuval Tassa; David Silver; Daan Wierstra','https://arxiv.org/pdf/1509.02971v6',2019,
 '初稿2015-09-09，ICLR2016，所选v6为2019-07-05。读PDF2—5，实看5；回放、确定性链式更新、目标网络及探索；未复现实验或核后续表格。',
 'First2015-09-09, ICLR2016; selected v6 dated2019-07-05. Read PDF2–5, viewed5: replay, deterministic chain-rule updates, targets and exploration. No benchmark replication or later-table audit.')
s['td3']=source('fujimoto-td3-2018-methods-scoped','Addressing Function Approximation Error in Actor-Critic Methods — scoped methods','Scott Fujimoto; Herke van Hoof; David Meger','https://proceedings.mlr.press/v80/fujimoto18a.html',2018,
 'PMLR80:1587—1596。读PDF2—6，实看6；双Q相关性、低估、延迟及平滑。按式14/15和实现纠正Algorithm1的s/整除记号、式13缺γ；未核完整基准/补充证明。',
 'PMLR80:1587–1596. Read PDF2–6, viewed6: correlated critics, underestimation, delay and smoothing. Eqs14/15 and code resolve Algorithm1 state/divisibility notation and missing gamma in Eq13; no complete benchmark or supplement audit.')
s['soft']=source('haarnoja-softq-2017-methods-scoped','Reinforcement Learning with Deep Energy-Based Policies — scoped soft Bellman equations','Tuomas Haarnoja; Haoran Tang; Pieter Abbeel; Sergey Levine','https://proceedings.mlr.press/v70/haarnoja17a.html',2017,
 'PMLR70:1352—1361。读PDF2—4；软Q/V、配分函数、有界性条件；未核SVGD完整实现或实验。有限动作教学和独立log估计偏差检验另行标注。',
 'PMLR70:1352–1361. Read PDF2–4: soft Q/V, partition function and boundedness conditions. No complete SVGD implementation or experiment audit; finite-action teaching and independent log-estimation checks are separately labeled.')
s['sac18']=source('haarnoja-sac-2018-methods-scoped','Soft Actor-Critic — ICML2018 scoped methods','Tuomas Haarnoja; Aurick Zhou; Pieter Abbeel; Sergey Levine','https://proceedings.mlr.press/v80/haarnoja18b.html',2018,
 'PMLR80:1861—1870。读PDF3—5；精确有限动作理论与近似训练分开，核显式V、目标V、双Q和重参数化；未读全部附录/复现实验。',
 'PMLR80:1861–1870. Read PDF3–5: exact finite-action theory versus approximate training, explicit V/target V, twin Q and reparameterization. Full appendices and benchmark replication excluded.')
s['sac19']=source('haarnoja-sac-applications-v2-methods-scoped','Soft Actor-Critic Algorithms and Applications — arXiv v2 methods','Tuomas Haarnoja; Aurick Zhou; Kristian Hartikainen; George Tucker; Sehoon Ha; Jie Tan; Vikash Kumar; Henry Zhu; Abhishek Gupta; Pieter Abbeel; Sergey Levine','https://arxiv.org/pdf/1812.05905v2',2019,
 '初稿2018-12-13，v2为2019-01-29。读PDF4—8及16，实看6；目标Q、当前随机演员、双目标温度和tanh Jacobian。式7的Q(s,s)以式9核正；未完成全证明审计或机器人复现。',
 'First2018-12-13, v2 dated2019-01-29. Read PDF4–8 and16, viewed6: target Q, current stochastic actor, dual temperature and tanh Jacobian. Eq9 resolves Eq7 Q(s,s) notation; no complete proof audit or robot replication.')
commit='038665d62d569055401d91856abb287263096178'
for alg,zh,en in [
 ('ddpg','文档1—258、PyTorch主文件162—284、core全61行；rho系数、停止目标梯度、演员穿过Q和旧Gym时间上限。','Docs1–258, main PyTorch file162–284, all61 core lines; rho convention, detached targets, actor gradients through Q and old Gym timeout handling.'),
 ('td3','文档1—28及32—140、主文件181—325、core全62行；两次裁剪、双Q、Q1演员及局部计时器。','Docs1–28 and32–140, main file181–325, all62 core lines; two clips, twin Q, Q1 actor and local update clock.'),
 ('sac','文档1—236、主文件179—323、core全98行；固定alpha、当前策略、tanh稳定密度及归一化动作坐标约定。','Docs1–236, main file179–323, all98 core lines; fixed alpha, current policy, stable tanh density and normalized action coordinates.')]:
 s[alg+'code']=source('spinup-'+alg+'-038665d-methods-scoped','Spinning Up — '+alg.upper()+' fixed-commit methods','OpenAI; Joshua Achiam and contributors','https://github.com/openai/spinningup/blob/'+commit+'/docs/algorithms/'+alg+'.rst',2020,zh+' 固定提交；仅参考，未执行或复制上游。',en+' Fixed commit; reference only, no upstream execution or copying.','project')

specs=[
 ('ddpg','d','DeterministicControlTests',6,'DDPG：沿着动作梯度调整控制量','DDPG: adjust continuous actions through a critic',
 '从有界旋钮出发，推导确定性演员更新，辨清回放分布和目标网络。','Derive a deterministic actor update for a bounded control, keeping replay distributions and target networks distinct.',
 ['policy-gradients','chain-rule','experience-replay'],['td3','sac','target-networks'],['DDPG','deterministic policy gradient','确定性策略梯度'],['dpg','ddpg','ddpgcode'],
 [('写出演员、评论家与目标副本各自的更新，核对动作导数。','Write actor, critic and target updates and check the action derivative.'),('解释为什么均匀回放不自动给出起点目标的精确梯度。','Explain why uniform replay does not automatically give the exact start-state objective gradient.')],
 ('训练演员时，应如何处理评论家？','How should the critic be handled during actor training?',
 [('固定其参数，仍沿动作输入传播导数。','Hold critic parameters fixed but differentiate through its action input.'),('把整个Q输出停止梯度。','Detach the entire Q output.'),('只更新目标演员。','Update only the target actor.')],
 '演员需要动作导数乘演员Jacobian；冻结评论家参数不等于切断动作路径。','The actor needs the action derivative times its Jacobian; freezing critic parameters does not cut that path.')),
 ('td3','t','DeterministicControlTests',6,'TD3：两位评论家与慢半拍的演员','TD3: twin critics and a delayed actor',
 '拆开双Q最小值、目标动作平滑与延迟更新，并实测它们改变了哪些计算。','Separate minimum twin-Q targets, action smoothing and delayed updates, then measure the computations they change.',
 ['ddpg','double-dqn','target-networks'],['sac','experience-replay'],['TD3','Twin Delayed DDPG','双延迟确定性策略梯度'],['td3','td3code'],
 [('区分探索噪声与目标平滑，分别执行噪声和动作裁剪。','Distinguish exploration from target smoothing and apply both noise and action clipping.'),('用持久计数实现延迟更新，并说明双Q最小值为何不是可信下界。','Implement delay with a persistent counter and explain why minimum twin Q is not a certified lower bound.')],
 ('经典TD3的演员更新使用什么？','What does the classic TD3 actor maximize?',
 [('第一位在线评论家的Q。','The first online critic Q.'),('两位目标评论家的平均值。','The mean of the target critics.'),('环境探索噪声的熵。','The entropy of exploration noise.')],
 '双Q的最小值用于备份，经典TD3演员仍优化Q1；SAC的演员公式另有区别。','Minimum twin Q is used for backups; the classic TD3 actor still optimizes Q1, unlike the SAC actor formula.')),
 ('maximum-entropy-rl','m','MaximumEntropyTests',6,'最大熵强化学习：给选择余地定价','Maximum entropy RL: put a price on keeping options',
 '从两条路线算出熵奖励、软Bellman备份和温度改变的最优分布。','Use two routes to calculate entropy rewards, soft Bellman backups and temperature-dependent policies.',
 ['entropy','bellman-equations','maximum-entropy'],['sac','policy-gradients'],['maximum entropy RL','MaxEnt RL','熵正则化强化学习'],['soft','sac18'],
 [('用KL恒等式推导有限动作Boltzmann策略与log-sum-exp。','Derive a finite-action Boltzmann policy and log-sum-exp through a KL identity.'),('核对软Bellman残差，区分软价值、纯奖励和连续微分熵。','Check soft Bellman residuals and distinguish soft value, plain reward and differential entropy.')],
 ('两个动作Q都为0且alpha=0.5，软价值是多少？','Two actions both have Q=0 and alpha=0.5. What is the soft value?',
 [('0.5 ln 2。','0.5 ln 2.'),('0，因为奖励是0。','0, since reward is zero.'),('1，因为动作有两个。','1, since there are two actions.')],
 '均匀分布熵为ln 2，软价值把0.5倍熵加入期望Q；这不是新增的环境奖励。','The uniform policy has entropy ln 2; soft value adds half of it to expected Q, not to the environment reward.')),
 ('sac','s','SACTests',7,'SAC：把随机策略也写进价值目标','SAC: include a stochastic policy in the value target',
 '追踪重参数化、tanh密度、双Q和温度，区分2018版与后续实现。','Trace reparameterization, tanh densities, twin Q and temperature while distinguishing the 2018 and later algorithms.',
 ['maximum-entropy-rl','reparameterization','ddpg'],['td3','actor-critic'],['SAC','Soft Actor-Critic','软演员评论家'],['sac18','sac19','saccode'],
 [('计算压缩高斯动作的log密度并核对演员路径导数。','Compute squashed Gaussian log density and check pathwise actor derivatives.'),('区分固定温度、自动温度及动作坐标改变后的熵目标。','Distinguish fixed and learned temperature and transform entropy targets consistently with action coordinates.')],
 ('后续无独立V的SAC怎样生成目标中的下一动作？','How does later SAC without a separate V generate the next target action?',
 [('从当前随机策略采样。','Sample the current stochastic policy.'),('直接读取回放中的下一个动作。','Read the next action from replay.'),('给目标确定性演员加TD3噪声。','Add TD3 noise to a target deterministic actor.')],
 '转移来自回放，下一动作重新由当前策略生成；目标评论家估值，并减去alpha log pi。','Replay supplies transitions; the current policy samples fresh next actions, target critics value them, and alpha log pi is subtracted.'))]

out={}
ids={line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
for t,mod,cls,n,zh,en,dzh,den,pre,rel,aliases,srcs,objectives,quiz in specs:
 assert t in ids and set(pre+rel)<=ids,(t,set(pre+rel)-ids)
 qzh,qen,options,ezh,een=quiz
 out[t]=dict(module=mod,testClass=cls,kind='concept',formulas=n,level='advanced',title=B(zh,en),description=B(dzh,den),
 prerequisites=pre,related=rel,aliases=aliases,objectives=[B(*x) for x in objectives],sources=[s[k] for k in srcs],sourceLocators={},
 quiz=dict(question=B(qzh,qen),options=[B(*x) for x in options],answer=0,explanation=B(ezh,een)))
with (P/'settings-015c.json').open('x') as f:json.dump(out,f,ensure_ascii=False,indent=2);f.write('\n')
print('Four topic contracts; nine scoped sources; no publication.')
