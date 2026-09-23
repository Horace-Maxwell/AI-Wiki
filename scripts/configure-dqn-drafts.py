"""Create scoped contracts for the final three topics of batch014, without publication."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / 'editorial/pending-014'


def bi(en, zh):
    return {'en': en, 'zh': zh}


def main():
    output = P / 'settings-014j.json'
    assert not output.exists(), 'Preserve prior contracts and evidence'
    specs = [
        ('mnih-dqn-2013-v1-scoped', 'Playing Atari with Deep Reinforcement Learning — arXiv v1',
         'Volodymyr Mnih; Koray Kavukcuoglu; David Silver; Alex Graves; Ioannis Antonoglou; Daan Wierstra; Martin Riedmiller',
         'https://arxiv.org/pdf/1312.5602v1', 'paper', 2013,
         'Read PDF1 identity/abstract,3–5,6 opening architecture/training paragraphs; viewed3/5. Explicit2013-12-19v1, not2015 Nature algorithm. No score-table audit or Atari reproduction. Derive loss gradient independently: printed target-minus-Q expression is an update direction, not the stated square-loss gradient.',
         '读PDF1身份/摘要、3—5、6开头架构/训练段；实看3/5。明确2013-12-19v1，不混成2015算法；未核成绩表或复现Atari。平方损失梯度自行推导，不照抄原文target减Q的更新方向。'),
        ('mnih-dqn-2015-methods-scoped', 'Human-level control through deep reinforcement learning — scoped Methods reading',
         'Volodymyr Mnih; Koray Kavukcuoglu; David Silver; Andrei A. Rusu; Joel Veness; Marc G. Bellemare; Alex Graves; Martin Riedmiller; Andreas K. Fidjeland; Georg Ostrovski; Stig Petersen; Charles Beattie; Amir Sadik; Ioannis Antonoglou; Helen King; Dharshan Kumaran; Daan Wierstra; Shane Legg; Demis Hassabis',
         'https://web.stanford.edu/class/psych209/Readings/MnihEtAlHassibis15NatureControlDeepRL.pdf', 'paper', 2015,
         'Read PDF1 identity/abstract,6 left-column Methods and right-column evaluation,7; viewed7. Separate target network, uniform replay and stated training conditions only; score/extended tables not audited. Printed variance decomposition and gradient sign require independent correction; no general convergence claim or benchmark replication.',
         '读PDF1身份/摘要、6左栏Methods及右栏评估、7；实看7。核独立目标网络、均匀回放和训练条件，未核分数/扩展表。方差分解和梯度符号独立推导修正；不作普遍收敛或基准复现主张。'),
        ('farama-step-api-2023', 'Deep Dive: Gymnasium Step API', 'The Farama Foundation',
         'https://farama.org/Gymnasium-Terminated-Truncated-Step-API', 'documentation', 2023,
         'Read full2023-10-27 article on API motivation, alternatives and theory. Terminal versus collection truncation and time-remaining state for finite-horizon tasks. No current installation or third-party tutorial audit performed.',
         '读2023-10-27全文的API动机、备选和理论；核终止/采集截断、有限时域状态需含剩余时间。未安装当前库或复核文中第三方教程调查。'),
        ('spinup-ddpg-038665d-scoped', 'Spinning Up: replay and target-network mechanisms at fixed commit', 'OpenAI; Joshua Achiam and contributors',
         'https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/spinup/algos/pytorch/ddpg/ddpg.py', 'project', 2020,
         'Fixed2020-02-07 commit; read code1–52,145–230,255–280, full readme.md/MIT LICENSE, docs Q-learning-side section. Ring storage, replacement sampling, deepcopy, no_grad and Polyak convention. Old length-based done heuristic not copied. No upstream execution, source reuse or DDPG benchmark audit.',
         '固定2020-02-07提交；读源码1—52、145—230、255—280、完整readme.md/MIT LICENSE及文档Q-learning小节。核环形缓存、有放回、deepcopy、no_grad和Polyak约定；不复制旧长度done启发式。未执行/复用源码或核DDPG基准。'),
        ('lin-replay-1992-abstract-scoped', 'Self-improving reactive agents based on reinforcement learning, planning and teaching — metadata and abstract', 'Long-Ji Lin',
         'https://link.springer.com/article/10.1007/BF00992699', 'paper', 1992,
         'Publisher identity/abstract only: May1992, Machine Learning8:293–321, comparison including experience replay. Full-text retrieval failed; this supports historical attribution only, not the exact replay protocol or empirical results.',
         '只读出版方身份/摘要：1992年5月、Machine Learning8:293—321、比较方法含经验回放。全文获取失败，仅支持历史归属，不支持具体采样协议或实验结论。'),
    ]
    sources = {sid: dict(id=sid, title=title, authors=authors, url=url, kind=kind, year=year,
                        accessed='2026-09-23', note=bi(en, zh))
               for sid, title, authors, url, kind, year, en, zh in specs}
    paper13, paper15, farama, spinup, lin = sources
    rows = [
        ('dqn', 'dqn', 'DQN', 7,
         bi('DQN: learning action values with a neural network', 'DQN：用神经网络学习动作价值'),
         bi('Derive the selected-action loss and test a nonlinear NumPy learner against a hand-solvable environment.', '推导所选动作的损失，在可手算环境中检查非线性NumPy网络，并保留探索失败的种子。'),
         ['q-learning', 'backpropagation'], ['experience-replay', 'target-networks', 'double-dqn'],
         ['Deep Q-Network', '深度Q网络', 'DQN'], [paper13, paper15, farama],
         [bi('Derive the semi-gradient with a fixed bootstrap target and distinguish termination from truncation.', '推导固定自举目标的半梯度，区分终止与截断。'),
          bi('Interpret seed-dependent learning and distinguish the teaching MDP from Atari benchmarks.', '解释学习对种子的依赖，区分教学MDP与Atari基准。')],
         bi('The sampler stops an otherwise continuing transition at its collection limit. Should its target automatically become just the reward?', '采集器达到步数限制，但任务未终止；目标是否自动只剩本步奖励？'),
         [bi('No; bootstrap from the actual next observation when the task continues.', '否，任务仍继续时从实际下一观测自举。'),
          bi('Yes; resetting a collector always means zero future task reward.', '是，重置采集器总表示未来任务奖励为零。'),
          bi('Only replay capacity decides whether to bootstrap.', '是否自举只由回放容量决定。')],
         bi('Use task termination for the mask. A reset observation is not the next observation of the stored transition.', '屏蔽依据任务终止；重置后的观测不是所存转移的下一观测。')),
        ('experience-replay', 'replay', 'Replay', 5,
         bi('Experience replay: what is actually sampled from memory?', '经验回放：从记忆里抽到的究竟是什么？'),
         bi('Follow a ring buffer through overwrites; calculate duplicate batches and explain the distribution it preserves.', '跟踪环形覆盖、计算批内重复概率，解释缓存保留的数据分布及其局限。'),
         ['q-learning', 'independence'], ['dqn', 'target-networks', 'prioritized-replay'],
         ['replay buffer', 'experience replay', '经验重放'], [paper13, paper15, spinup, lin],
         [bi('Trace valid entries, capacity and uniform sampling with and without replacement.', '跟踪有效条目、容量和有/无放回均匀抽样。'),
          bi('Explain why replay neither restores overwritten data nor creates new independent environment observations.', '解释回放为何不能恢复被覆盖数据，也不能产生新的独立环境观测。')],
         bi('A three-entry buffer is sampled three times with replacement. What is the probability of at least one repeated entry?', '三条记录的缓存有放回抽三次，至少一条重复的概率是多少？'),
         [bi('7/9: six of the27 ordered batches contain three distinct entries.', '7/9：27种有序批次中只有6种各不相同。'),
          bi('0: a batch always contains each valid entry once.', '0：每个批次总会各取一条。'),
          bi('1/3: batch size equals capacity.', '1/3：批大小等于容量。')],
         bi('All-distinct probability is3×2×1/3³=2/9. Replacement permits repetition within the same update.', '全不同概率为3×2×1/3³=2/9；有放回允许同一次更新重复使用记录。')),
        ('target-networks', 'target', 'Target', 6,
         bi('Target networks: hold the answer still while updating the predictor', '目标网络：更新预测时，先让目标停一会儿'),
         bi('Compare hard copies and soft averages, derive the coefficient convention, and verify independent parameter storage.', '比较硬复制与软平均，推导系数约定，并检查参数存储确实独立。'),
         ['q-learning', 'backpropagation'], ['dqn', 'experience-replay', 'ddpg'],
         ['target network', 'Polyak averaging', '目标参数'], [paper15, spinup, farama],
         [bi('Separate the online gradient update from target synchronization and interpret the update clock.', '分清在线梯度更新与目标同步，解释更新时钟。'),
          bi('Compute hard and soft target trajectories without aliasing the online network.', '计算硬/软目标轨迹，避免与在线网络共享数组。')],
         bi('An old target parameter is2, the new online value is10, and tau0.25 weights the new value. What is the updated target?', '旧目标参数为2，新在线参数为10，tau=0.25表示新值权重；更新后目标是多少？'),
         [bi('4:0.75×2+0.25×10.', '4：0.75×2+0.25×10。'),
          bi('8: tau always weights the old value.', '8：tau总表示旧值权重。'),
          bi('10: every soft update is a hard copy.', '10：软更新就是直接复制。')],
         bi('Coefficient names are not universal. Here tau weights online; the rho convention weights old target, so rho=1−tau.', '系数名没有统一约定；这里tau乘在线值，rho约定乘旧目标，因此rho=1−tau。')),
    ]
    result = {}
    for topic, module, klass, formulas, title, desc, prereqs, related, aliases, sids, objectives, question, options, explanation in rows:
        result[topic] = dict(module=module, testClass=klass, kind='concept', formulas=formulas,
                             level='intermediate', title=title, description=desc,
                             prerequisites=prereqs, related=related, aliases=aliases,
                             objectives=objectives, sources=[sources[sid] for sid in sids], sourceLocators={},
                             quiz=dict(question=question, options=options, answer=0, explanation=explanation))
    with output.open('x') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('Three independent topic contracts, five scoped source candidates; no manuscripts or publication.')


if __name__ == '__main__':
    main()
