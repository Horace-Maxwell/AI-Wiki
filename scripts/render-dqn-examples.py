"""Original 014j figures computed from identical actual bilingual MDX programs."""
from pathlib import Path
import argparse
import hashlib
import html
import importlib.util
import itertools
import json
import re
import sys
import types

R = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('dqn_drawing_base', R / 'scripts/render-knowledge-graph-examples.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
audio, shared, bi, bars, plot, series = base.audio, base.shared, base.bi, base.bars, base.plot, base.series
BLUE, TEAL, ORANGE = base.BLUE, base.TEAL, base.ORANGE
TOPICS = ('dqn', 'experience-replay', 'target-networks')
TITLES = [('Learning is uneven', '学习结果并不整齐'), ('What memory retains', '记忆里还剩什么'), ('When targets move', '目标何时移动')]


def compute(topic, production=False):
    if topic not in TOPICS:
        raise ValueError('Unknown topic')
    paths = [R / (f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-014/drafts-014j/{topic}/{lang}.mdx') for lang in ['en', 'zh']]
    blocks = [re.findall(r'```python\n(.*?)\n```', p.read_text(), re.S) for p in paths]
    if len(blocks[0]) != 1 or blocks[0] != blocks[1]:
        raise ValueError('One identical bilingual program required')
    code = blocks[0][0] + '\n'
    m = types.ModuleType('figure_' + topic.replace('-', '_'))
    sys.modules[m.__name__] = m
    exec(compile(code, str(paths[0]), 'exec'), m.__dict__)
    result = json.loads(json.dumps(m.demo(), allow_nan=False))
    d = dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(), result=result,
             numbers={}, bars={}, plots={}, grids={},
             scope='Original four-state teaching MDP, finite replay and prescribed target timing. No Atari replication, population success-rate estimate or convergence claim.')
    n, b, p, g, r = d['numbers'], d['bars'], d['plots'], d['grids'], result
    if topic == 'dqn':
        gamma = r['gamma']
        q = [[0., 0.] for _ in range(4)]
        model = []
        for state in reversed(range(4)):
            for action in range(2):
                reward, ns, done = m.transition(state, action)
                q[state][action] = reward + (0 if done else gamma * max(q[ns]))
                model.append(dict(state=state, action=action, reward=reward, next_state=ns, terminated=done))
        d['model'] = model
        g['optimal'] = dict(values=q, rows=[bi('s' + str(i), '状态' + str(i)) for i in range(4)],
                            columns=[bi('Exit', '退出'), bi('Right', '向右')], domain=[0, 1])
        b['returns'] = bars([bi('Seed ' + str(row['seed']), '种子' + str(row['seed'])) for row in r['runs']],
                            [row['greedy_return'] for row in r['runs']], [0, .8],
                            bi('Final greedy return', '最终贪心回报'),
                            [TEAL if row['policy'] == [1, 1, 1, 1] else ORANGE for row in r['runs']])
        n.update(mean=r['mean_return'], optimal=max(q[0]), parameters=sum(v.size for v in m.network().values()),
                 steps=r['runs'][0]['steps'], max_error=r['maximum_q_error'])
    elif topic == 'experience-replay':
        buffer = m.Replay(r['capacity'])
        for row in r['trace']:
            i = row['inserted']
            buffer.add(m.Transition(i, i, i % 2, float(i), i + 1, False, i == 4))
        physical = [row.identity for row in buffer.rows]
        chronological = [row.identity for row in buffer.chronological()]
        g['retained'] = dict(values=[physical, chronological], rows=[bi('Slots', '槽位'), bi('Time', '时间')],
                             columns=[bi(str(i), str(i)) for i in range(3)], domain=[0, 4])
        n['pointer'] = buffer.cursor
        triples = list(itertools.product(range(buffer.size), repeat=3))
        d['triples'] = [dict(indices=list(x), repeated=len(set(x)) < len(x)) for x in triples]
        b['duplicates'] = bars([bi('Exact', '精确概率'), bi('6000 batches', '6000批实验')],
                               [r['duplicate_probability'], r['measured_duplicate_fraction']], [0, 1],
                               bi('A batch has a repeated row', '一批中至少重复一行'), [BLUE, TEAL])
        b['counts'] = bars([bi('ID ' + k, '编号' + k) for k in r['counts']], list(r['counts'].values()), [0, 4500],
                           bi('12000 uniform draws / seed 17', '12000次均匀抽样 / 种子17'), [BLUE] * 3)
        b['means'] = bars([bi('All five records', '全部五行'), bi('Retained three', '保留三行')],
                          [r['all_five_reward_mean'], r['kept_reward_mean']], [0, 4],
                          bi('Different empirical means', '不同经验均值'), [ORANGE, BLUE])
        n.update(repeated=sum(x['repeated'] for x in d['triples']), total=len(triples))
    else:
        rows = r['scalar_trace']
        g['clock'] = dict(values=[[row['online'], row['hard_used'], row['hard_next']] for row in rows],
                          rows=[bi(str(row['update']), str(row['update'])) for row in rows],
                          columns=[bi('Online', '在线'), bi('Used', '本次用'), bi('Next', '下次用')], domain=[0, 6])
        p['soft'] = plot([row['update'] for row in rows],
                         [series('online', [row['online'] for row in rows], 'Online after step', '更新后在线值', BLUE),
                          series('soft', [row['soft_next'] for row in rows], 'Soft, ready next', '软目标下次值', TEAL)],
                         [1, 6, 0, 6], bi('Prescribed update index', '规定的更新序号'), bi('Parameter value', '参数值'))
        g['network'] = dict(values=[list(x) for x in zip(r['targets_before'], r['targets_after_online_step'], r['targets_after_copy'])],
                            rows=[bi('s0', '状态0'), bi('s1', '状态1'), bi('s2', '状态2'), bi('End', '终止')],
                            columns=[bi('Before', '之前'), bi('Online', '在线后'), bi('Copy', '复制后')], domain=[-.25, 1])
        n.update(tau=r['tau_new_weight'], rho=r['equivalent_rho_old_weight'],
                 loss_before=r['half_squared_loss_before'], loss_after=r['half_squared_loss_after'])
    return audio.drawing.drawing.clean(d)


def render(topic, d, zh, mobile):
    c = audio.AudioFigure(360 if mobile else 640, TITLES[TOPICS.index(topic)][zh], zh)
    t = c.choose
    c.parts[1] = re.sub(r'<desc id="desc">.*?</desc>', '<desc id="desc">' + html.escape(t(
        'Computed teaching examples: seed outcomes, retained records, and target-update timing. Synthetic examples only.',
        '真实计算的教学例：种子结果、保留记录和目标更新时间；均为合成例子。')) + '</desc>', c.parts[1])
    def num(key, en, cn): c.number(d, key, en, cn)
    def bar(key): shared.draw_bars(c, key, d['bars'][key])
    def grid(key): base.matrix(c, key, d['grids'][key])
    if topic == 'dqn':
        c.para(t('Four rooms; exit now or move right.', '四个房间；立即退出或向右走。'))
        c.para(t('Only the last right move pays 1.', '只有最后一次右移得到1。'))
        c.heading('Exact optimal Q', '精确最优Q')
        grid('optimal')
        num('optimal', 'Optimal start return', '起点最优回报')
        c.heading('Eight seeds, same setup', '同一设置，八个种子')
        num('parameters', 'Network parameters', '网络参数量')
        num('steps', 'Decisions per run', '每次决策数')
        c.para(t('1–8–8–2 tanh network; epsilon 0.25.', '1–8–8–2 tanh网络；epsilon0.25。'))
        bar('returns')
        num('mean', 'Eight-run mean', '八次均值')
        num('max_error', 'Largest final Q error', '最终Q最大误差')
        c.para(t('Four runs learn right; four exit early.', '四次学会向右，四次仍提前退出。'))
        c.para(t('This is a small MDP, not Atari.', '这是小型MDP，不是Atari复现。'))
    elif topic == 'experience-replay':
        c.para(t('Capacity 3; insert IDs 0 through 4.', '容量3；依次插入编号0到4。'))
        c.heading('Two orders, same rows', '两种顺序，同三行')
        grid('retained')
        num('pointer', 'Next write slot', '下次写入槽位')
        c.para(t('Slot 2 holds ID 2, the oldest row.', '槽位2存编号2，是最老的一行。'))
        c.heading('With replacement', '有放回抽样')
        c.para(t('Three draws per batch; duplicates allowed.', '每批抽三次，允许重复。'))
        num('repeated', 'Repeated-index triples', '含重复索引的三元组')
        num('total', 'All ordered triples', '全部有序三元组')
        bar('duplicates')
        bar('counts')
        c.heading('Forgetting changes data', '遗忘改变数据分布')
        bar('means')
        c.para(t('More draws cannot restore overwritten rows.', '多抽几次也找不回被覆盖的行。'))
    else:
        c.para(t('Prescribed online values 1 to 6.', '规定在线值依次为1到6。'))
        c.para(t('A timing example, not a learning curve.', '这是时机示例，不是学习曲线。'))
        c.heading('Copy after every 3 steps', '每三次更新后复制')
        grid('clock')
        c.para(t('Step 3 uses 0; step 4 uses 3.', '第3次用0，第4次才用3。'))
        c.heading('Soft averaging', '软平均')
        num('tau', 'New-value weight', '新值权重')
        num('rho', 'Old-value weight', '旧值权重')
        c.chart('soft', d['plots']['soft'])
        c.heading('One real network step', '一次真实网络更新')
        grid('network')
        c.para(t('Online update leaves targets fixed.', '仅更新在线网络，目标不动。'))
        c.para(t('Copy changes live targets; terminal stays 1.', '复制改变非终止目标，终止仍为1。'))
        num('loss_before', 'Fixed-batch loss before', '固定批次更新前损失')
        num('loss_after', 'Fixed-batch loss after', '固定批次更新后损失')
    return c.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--production', action='store_true')
    args = parser.parse_args()
    outputs = {}
    for topic in TOPICS:
        d = compute(topic, args.production)
        folder = R / 'public/examples/generative' / topic
        outputs[folder / 'data.json'] = json.dumps(d, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
        for lang in ['en', 'zh']:
            for mobile in [False, True]:
                outputs[folder / (lang + ('-mobile' if mobile else '') + '.svg')] = render(topic, d, lang == 'zh', mobile)
    for path, value in outputs.items():
        if path.exists() and path.read_text() != value:
            raise ValueError('Preserve previous output: ' + str(path))
    for path, value in outputs.items():
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('x') as f:
                f.write(value)
    print('Three computed figures /12 bilingual responsive SVGs.')


if __name__ == '__main__':
    main()
