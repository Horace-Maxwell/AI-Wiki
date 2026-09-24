"""Create four independent 015a topic contracts; no manuscript or publication."""
from pathlib import Path
import json

P = Path(__file__).resolve().parents[1] / 'editorial/pending-015'


def bi(en, zh):
    return dict(en=en, zh=zh)


def main():
    output = P / 'settings-015a.json'
    assert not output.exists()
    specs = [
        ('hasselt-double-q-2010-scoped', 'Double Q-learning — scoped estimator and algorithm reading',
         'Hado van Hasselt', 'https://papers.neurips.cc/paper_files/paper/2010/file/091d584fced301b442654dd8c23b3fc9-Paper.pdf', 2010,
         'Read PDF2–4: maximum bias, independent double estimators, Lemma1 and tabular update narrative. Independence and unbiased evaluation are assumptions, not properties guaranteed by delayed neural copies. No later full convergence proof or benchmark replication.',
         '读PDF2—4：最大值偏差、独立双估计、Lemma1及表格更新叙述。独立且无偏的评价是前提，不是延迟网络副本自动具备的性质；未核后面完整收敛证明或复现基准。'),
        ('hasselt-double-dqn-2015-v3-scoped', 'Deep Reinforcement Learning with Double Q-learning — arXiv v3',
         'Hado van Hasselt; Arthur Guez; David Silver', 'https://arxiv.org/pdf/1509.06461v3', 2015,
         'Read PDF2 and4; viewed4. First preprint2015-09-22, selected v3 dated2015-12-08, metadata AAAI2016. Online selection, target evaluation and periodic copies; explicitly correlated estimators. No appendix proof, score-table audit or Atari reproduction.',
         '读PDF2、4并实看4。初稿2015-09-22，本次v3为2015-12-08，元数据标AAAI2016。在线选择、目标评价、周期复制，两估计器仍相关；未核附录证明或成绩表，未复现Atari。'),
        ('wang-dueling-2016-scoped', 'Dueling Network Architectures for Deep Reinforcement Learning — scoped architecture reading',
         'Ziyu Wang; Tom Schaul; Matteo Hessel; Hado van Hasselt; Marc Lanctot; Nando de Freitas', 'https://proceedings.mlr.press/v48/wangf16.pdf', 2016,
         'ICML2016, PMLR48:1995–2003. Read PDF2–4 and opening5500 characters of5; viewed full5. Mean aggregation Eq9, changed value semantics and remaining raw-advantage shift freedom. No later score-table or saliency-method audit, no speedup replication.',
         'ICML2016、PMLR48:1995—2003。读PDF2—4、5前5500字符并实看整页5。核式9均值聚合、价值语义变化及原始优势平移自由度；未核后面成绩表或归因方法，未复现加速。'),
        ('schaul-per-2016-v4-scoped', 'Prioritized Experience Replay — arXiv v4',
         'Tom Schaul; John Quan; Ioannis Antonoglou; David Silver', 'https://arxiv.org/pdf/1511.05952v4', 2016,
         'Read PDF3–5; viewed5. First preprint2015-11-18, selected v4 dated2016-02-25, ICLR2016. Positive priorities, proportional/rank variants and IS weights. Distinguish raw correction from max normalization; no guaranteed visit before eviction. No full appendix or Atari replication.',
         '读PDF3—5并实看5。初稿2015-11-18，本次v4为2016-02-25、ICLR2016。核正优先级、比例/排名和IS权重；原始校正与最大归一化分开，不保证覆盖前访问；未核全部附录或复现Atari。'),
        ('bellemare-distributional-2017-scoped', 'A Distributional Perspective on Reinforcement Learning — scoped categorical-method reading',
         'Marc G. Bellemare; Will Dabney; Rémi Munos', 'https://proceedings.mlr.press/v70/bellemare17a/bellemare17a.pdf', 2017,
         'ICML2017, PMLR70:449–458. Read PDF2–3,4 left column,5–6; viewed6. Return distributions, fixed-policy contraction assumptions, categorical projection Eq7 and cross-entropy. Preserve exact-atom mass even when the printed Algorithm1 floor and ceiling coincide. No full proof or score audit.',
         'ICML2017、PMLR70:449—458。读PDF2—3、4左栏、5—6并实看6。核回报分布、固定策略收缩前提、式7投影及交叉熵；原算法上下取整相等时仍需保留原子质量。未核完整证明或成绩表。'),
        ('hessel-rainbow-2017-v1-scoped', 'Rainbow: Combining Improvements in Deep Reinforcement Learning — arXiv v1 methods',
         'Matteo Hessel; Joseph Modayil; Hado van Hasselt; Tom Schaul; Georg Ostrovski; Will Dabney; Dan Horgan; Bilal Piot; Mohammad Azar; David Silver', 'https://arxiv.org/pdf/1710.02298v1', 2017,
         'Selected2017-10-06v1, then under review for AAAI2018; not verified final2018 bytes. Read PDF2–3 methods: Double Q, PER, dueling mean, categorical softmax and integrated targets. Distributional Rainbow uses KL priority. No later full architecture, benchmark or ablation audit.',
         '固定2017-10-06v1，当时AAAI2018审稿中，不冒充最终2018字节。读PDF2—3方法：双估计、PER、dueling均值、分类softmax与集成目标。分布Rainbow用KL优先级；未核后续完整架构、榜单或消融。'),
    ]
    sources = {sid: dict(id=sid, title=title, authors=authors, url=url, kind='paper', year=year,
                        accessed='2026-09-23', note=bi(en, zh))
               for sid, title, authors, url, year, en, zh in specs}
    dq, dd, du, per, cat, rainbow = sources
    rows = [
        ('double-dqn', 'double', 'Double', 6,
         bi('Double DQN: choose with one estimate, evaluate with another', 'Double DQN：选择动作与评价动作分开做'),
         bi('Enumerate maximum-estimator bias, compute the double target, and compare two learners without hiding failed seeds.', '枚举最大值估计的偏差，手算双估计目标，并保留小网络对比中的失败种子。'),
         ['dqn', 'target-networks', 'expectation-variance'], ['dueling-dqn', 'prioritized-replay'],
         ['Double Q-learning', 'DDQN', '双重Q学习'], [dq, dd, rainbow],
         [bi('Separate action selection from evaluation and state when independent double estimates can underestimate.', '分离动作选择与评价，说清独立双估计出现低估的条件。'),
          bi('Implement the delayed-network target without claiming estimator independence or guaranteed performance gains.', '实现延迟网络目标，不把相关估计器说成独立，也不保证性能提升。')],
         bi('Online next-state values are[5,4], target values[1,3], reward2 and gamma0.9. What is the nonterminal Double DQN target?', '下一状态在线值[5,4]、目标值[1,3]，奖励2、gamma=0.9；未终止的Double DQN目标是多少？'),
         [bi('2.9: select action0 online, then evaluate its target value1.', '2.9：在线选动作0，再取其目标值1。'),
          bi('4.7: maximize the target values.', '4.7：直接最大化目标网络值。'),
          bi('6.5: evaluate using the online maximum.', '6.5：用在线最大值评价。')],
         bi('The argmax comes from the online network; the selected value comes from the target network. At termination the target is just2.', 'argmax来自在线网络，所选动作的数值来自目标网络；若任务终止，目标只剩2。')),
        ('dueling-dqn', 'dueling', 'Dueling', 6,
         bi('Dueling DQN: split a value prediction into shared and relative parts', 'Dueling DQN：把动作价值拆成共同部分与相对部分'),
         bi('Derive mean-centered advantages, inspect the remaining shift freedom, and train a tiny shared encoder.', '推导优势均值中心化，检查仍存在的平移自由度，并训练一个小型共享编码器。'),
         ['dqn', 'backpropagation'], ['double-dqn', 'distributional-rl'],
         ['dueling network', 'value stream', 'advantage stream', '决斗网络'], [du, rainbow],
         [bi('Derive mean aggregation and distinguish its value head from the maximum action value.', '推导均值聚合，区分价值分支与最大动作价值。'),
          bi('Backpropagate through both heads and recognize the raw advantage shift that leaves Q unchanged.', '反传两个分支，识别不改变Q的原始优势整体平移。')],
         bi('With V=2 and raw advantages[1,2,3], what are the mean-aggregated Q values?', 'V=2，原始优势为[1,2,3]；均值聚合后的Q值是什么？'),
         [bi('[1,2,3], whose arithmetic mean is2.', '[1,2,3]，算术均值为2。'),
          bi('[3,4,5], because centering is optional here.', '[3,4,5]，这里不需要中心化。'),
          bi('[0,1,2], because the formula subtracts the maximum.', '[0,1,2]，因为公式减去最大值。')],
         bi('Subtract the raw mean2 before adding V. Adding the same constant to every raw advantage still leaves Q unchanged.', '先减原始优势均值2，再加V；给全部原始优势加同一常数仍不改变Q。')),
        ('prioritized-replay', 'prioritized', 'Prioritized', 6,
         bi('Prioritized replay: sample unevenly, account for the change', '优先经验回放：多抽难样本，也要算清偏移'),
         bi('Build a sum tree, calculate sampling and importance weights, and distinguish exact correction from rescaling.', '构建求和树，计算抽样概率与重要性权重，区分精确校正和缩放。'),
         ['experience-replay', 'importance-sampling'], ['dqn', 'double-dqn', 'distributional-rl'],
         ['PER', 'prioritized experience replay', 'sum tree', '优先回放'], [per, rainbow],
         [bi('Compute positive priorities, inverse-CDF draws and duplicate-index updates in a finite replay buffer.', '计算有限缓存的正优先级、逆CDF抽样及重复索引更新。'),
          bi('Derive raw beta1 correction for a fixed-buffer uniform mean and explain global max normalization.', '推导beta=1对固定缓存均匀均值的原始校正，解释全缓存最大权重归一化。')],
         bi('A three-entry buffer has P=[1/7,2/7,4/7]. Which raw beta1 importance weights restore its uniform mean?', '三条缓存的P=[1/7,2/7,4/7]；哪组原始beta=1权重恢复均匀均值？'),
         [bi('[7/3,7/6,7/12], each equal to1/(3P).', '[7/3,7/6,7/12]，各等于1/(3P)。'),
          bi('[1,1/2,1/4], with exactly the same expected magnitude.', '[1,1/2,1/4]，且期望幅度完全相同。'),
          bi('[1,2,4], to favor the largest priority twice.', '[1,2,4]，让高优先级再多一次权重。')],
         bi('Sum P_i w_i g_i equals the uniform mean. Dividing by the global maximum7/3 rescales that expectation by3/7.', '加权期望sum P_i w_i g_i等于均匀均值；再除全缓存最大权重7/3会把该期望缩成3/7。')),
        ('distributional-rl', 'categorical', 'Categorical', 7,
         bi('Distributional reinforcement learning: predict more than the mean return', '回报分布强化学习：预测的不只是平均回报'),
         bi('Compare equal means with different risks; project a return distribution onto five atoms without losing probability mass.', '比较同均值、不同波动的回报，将分布投影到五个原子，并检查概率质量。'),
         ['dqn', 'expectation-variance', 'cross-entropy'], ['double-dqn', 'prioritized-replay'],
         ['distributional RL', 'C51', 'categorical DQN', '分布强化学习', '分布式价值强化学习'], [cat, rainbow],
         [bi('Distinguish a random return distribution from uncertainty about unknown model parameters.', '区分随机回报的分布与未知模型参数的不确定性。'),
          bi('Implement categorical projection and cross-entropy, preserving exact atoms and exposing support clipping.', '实现分类投影与交叉熵，保留整数原子质量并说明支持截断。')],
         bi('On support[-2,-1,0,1,2], a terminal transition pays exactly0. Where should all projected mass go?', '支持为[-2,-1,0,1,2]，终止转移的奖励恰为0；投影后全部质量应在哪里？'),
         [bi('At atom0, giving probabilities[0,0,1,0,0].', '在原子0，概率为[0,0,1,0,0]。'),
          bi('Nowhere: equal floor and ceiling make both increments zero.', '全部消失：上下取整相等所以两项都为零。'),
          bi('Uniformly across all five atoms.', '均匀分散到五个原子。')],
         bi('A terminal return is the immediate reward. Landing exactly on a support atom must preserve all mass; it is not an empty interpolation interval.', '终止回报就是即时奖励；恰好落在支持原子上必须保留全部质量，不能把它当成空插值区间。')),
    ]
    result = {}
    for topic, module, klass, formulas, title, desc, prereqs, related, aliases, sids, objectives, question, options, explanation in rows:
        result[topic] = dict(module=module, testClass=klass, kind='concept', formulas=formulas,
                             level='advanced', title=title, description=desc, prerequisites=prereqs,
                             related=related, aliases=aliases, objectives=objectives,
                             sources=[sources[sid] for sid in sids], sourceLocators={},
                             quiz=dict(question=question, options=options, answer=0, explanation=explanation))
    with output.open('x') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('Four topic contracts,25 planned formula pairs,six scoped source candidates; no publication.')


if __name__ == '__main__':
    main()
