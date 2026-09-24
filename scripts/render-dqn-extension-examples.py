"""Compute original 015a teaching figures from identical actual bilingual MDX programs."""
from pathlib import Path
import argparse
import hashlib
import html
import importlib.util
import json
import math
import re
import sys
import types

R = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('dqn_extension_drawing_base', R / 'scripts/render-knowledge-graph-examples.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
audio, shared, bi, bars = base.audio, base.shared, base.bi, base.bars
BLUE, TEAL, ORANGE = base.BLUE, base.TEAL, base.ORANGE
TOPICS = ('double-dqn', 'dueling-dqn', 'prioritized-replay', 'distributional-rl')
TITLES = [('Choose, then evaluate', '选择，再评价'), ('Common and relative value', '共同价值与相对价值'),
          ('Change the sampling law', '改变抽样规律'), ('Move probability mass', '移动概率质量')]


def grid(values, rows, columns, domain):
    return dict(values=values, rows=[bi(*x) for x in rows], columns=[bi(*x) for x in columns], domain=domain)


def compute(topic, production=False):
    if topic not in TOPICS:
        raise ValueError('Unknown topic')
    paths = [R / (f'src/content/articles/{lang}/{topic}.mdx' if production else
                  f'editorial/pending-015/drafts-015a/{topic}/{lang}.mdx') for lang in ['en', 'zh']]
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
             scope='Original exact-estimator, supervised-head, finite-buffer and five-atom calculations. No Atari replication, population comparison or general convergence claim.')
    r, n, b, g = result, d['numbers'], d['bars'], d['grids']
    if topic == 'double-dqn':
        g['choice'] = grid([r['online_values'], r['target_values']], [('Online', '在线'), ('Target', '目标')], [('a0','a0'), ('a1','a1')], [0,5])
        labels = [bi('Single max', '单一最大值'), bi('Independent', '独立评价'), bi('Same estimate', '复用估计')]
        for key, title in [('equal_means', bi('True values [0,0]', '真实价值[0,0]')), ('unequal_means', bi('True values [0,0.5]', '真实价值[0,0.5]'))]:
            v = r[key]
            b[key] = bars(labels, [v['single_mean'],v['independent_double_mean'],v['identical_estimators_mean']], [0,1], title, [ORANGE,TEAL,ORANGE])
        g['returns'] = grid([[a['greedy_return'],b['greedy_return']] for a,b in zip(r['comparisons']['dqn'],r['comparisons']['double'])],
                            [(str(i),str(i)) for i in range(8)], [('DQN','DQN'), ('Double','Double')], [0,.8])
        n.update(double_target=r['hand_double'][0], dqn_target=r['hand_dqn'][0],
                 unequal_max=r['unequal_means']['true_max'], dqn_mean=r['mean_returns']['dqn'], double_mean=r['mean_returns']['double'])
    elif topic == 'dueling-dqn':
        p = m.network(0)
        for value in p.values(): value[...] = 0.
        p['bv'][:] = 2.
        p['ba'][:] = [1.,2.,3.]
        q, (_,_,v,raw,centered) = m.forward(p, [[0.,0.]])
        g['split'] = grid([raw[0].tolist(),centered[0].tolist(),q[0].tolist()], [('Raw A','原始A'),('A−mean','减均值'),('Q','Q')],
                          [('a0','a0'),('a1','a1'),('a2','a2')], [-3,3])
        g['fitted'] = grid(r['predictions'], [('s0','s0'),('s1','s1'),('s2','s2')], [('a0','a0'),('a1','a1'),('a2','a2')], [-5,5])
        b['value'] = bars([bi('s0','s0'),bi('s1','s1'),bi('s2','s2')], r['value_head'], [0,2.2], bi('Fitted value = mean Q','拟合价值=Q均值'), [TEAL]*3)
        n.update(hand_value=float(v[0,0]), parameters=r['parameter_count'], steps=r['training_steps'],
                 loss_before=r['initial_loss'], loss_after=r['final_loss'], shift=r['raw_shift'], change=r['max_prediction_change_after_shift'])
    elif topic == 'prioritized-replay':
        v = r['initial']
        g['weights'] = grid([v['probabilities'],v['raw_weights'],v['normalized_weights']], [('P','概率P'),('Raw IS','原始IS'),('Max norm','除最大')],
                            [('i0','i0'),('i1','i1'),('i2','i2')], [0,2.5])
        b['means'] = bars([bi('Uniform','均匀'),bi('Uncorrected','未校正'),bi('Raw IS','原始IS'),bi('Max normalized','除最大后')],
                          [v['uniform_gradient'],v['prioritized_gradient'],v['corrected_gradient'],v['max_normalized_gradient']], [0,2.5],
                          bi('Expected scalar gradient','标量梯度期望'), [BLUE,ORANGE,TEAL,ORANGE])
        b['counts'] = bars([bi('i0','i0'),bi('i1','i1'),bi('i2','i2')], [r['counts'][str(i)] for i in range(3)], [0,8500],
                           bi('14000 draws / seed 7','14000次抽样 / 种子7'), [BLUE]*3)
        g['updates'] = grid([r['after_duplicate_update'],r['after_overwrite_probabilities']], [('Update','更新后'),('Overwrite','覆盖后')],
                            [('i0','i0'),('i1','i1'),('i2','i2')], [0,1])
    else:
        g['mass'] = grid([r['spread'],r['point'],r['projected'],r['terminal'],r['clipped']],
                         [('Spread','两端'),('Point','零点'),('Project','投影'),('Terminal','终止'),('Clipped','截断')],
                         [(str(int(z)),str(int(z))) for z in r['atoms']], [0,1])
        b['variances'] = bars([bi('Before transform','变换之前'),bi('After transform','变换之后'),bi('After projection','投影之后')],
                              [r['spread_stats']['variance'],r['transformed_unprojected_variance'],r['projected_stats']['variance']], [0,4.2],
                              bi('Variance is not preserved','方差不被保留'), [BLUE,TEAL,ORANGE])
        entropy = -sum(p*math.log(p) for p in r['projected'] if p)
        b['loss'] = bars([bi('Initial CE','初始交叉熵'),bi('Fitted CE','拟合交叉熵'),bi('Target entropy','目标熵')],
                         [r['initial_cross_entropy'],r['final_cross_entropy'],entropy], [0,1.7], bi('Fixed-target fit, 1000 steps','固定目标拟合，1000步'), [ORANGE,BLUE,TEAL])
        n.update(before_mean=r['transformed_unprojected_mean'], projected_mean=r['projected_stats']['mean'],
                 unclipped_mean=r['unclipped_mean'], clipped_mean=r['clipped_stats']['mean'])
    return audio.drawing.drawing.clean(d)


def render(topic, d, zh, mobile):
    c = audio.AudioFigure(360 if mobile else 640, TITLES[TOPICS.index(topic)][zh], zh)
    t = c.choose
    c.parts[1] = re.sub(r'<desc id="desc">.*?</desc>', '<desc id="desc">'+html.escape(t(
        'Computed teaching data: double estimates, centered advantages, replay weights and categorical return projection.',
        '真实教学计算：双估计、中心化优势、回放权重及分类回报投影。'))+'</desc>', c.parts[1])
    def num(key,en,cn): c.number(d,key,en,cn)
    def bar(key): shared.draw_bars(c,key,d['bars'][key])
    def matrix(key): base.matrix(c,key,d['grids'][key])
    if topic == 'double-dqn':
        c.para(t('Reward 2; discount 0.9; not terminal.', '奖励2；折扣0.9；未终止。'))
        matrix('choice')
        c.para(t('Online picks a0; target reads 1.', '在线选a0；目标网络读出1。'))
        num('double_target','Double target','Double目标')
        num('dqn_target','DQN target','DQN目标')
        c.heading('Exact noise enumeration','精确噪声枚举')
        bar('equal_means');bar('unequal_means')
        num('unequal_max','Second case: true maximum','第二例真实最大值')
        c.para(t('Independent evaluation can underestimate.', '独立评价也可能低估。'))
        c.heading('Separate control experiment','另一个控制实验')
        c.para(t('Rows: seeds 0–7; final greedy returns.', '各行：种子0—7；最终贪心回报。'))
        matrix('returns')
        num('dqn_mean','DQN eight-run mean','DQN八次均值')
        num('double_mean','Double eight-run mean','Double八次均值')
        c.para(t('No mean-return gain in this small task.', '本小任务未见平均回报提升。'))
    elif topic == 'dueling-dqn':
        c.para(t('Subtract the raw mean, then add V.', '减去原始均值，再加V。'))
        num('hand_value','Hand example: V','手算例V')
        matrix('split')
        c.para(t('V is mean Q, not max Q.', 'V是Q均值，不是Q最大值。'))
        c.heading('Nine fixed supervised targets','九个固定监督目标')
        num('parameters','Network parameters','网络参数量')
        num('steps','Full-batch updates','全批更新次数')
        c.para(t('Matrix: fitted Q, not supplied targets.', '矩阵为拟合Q，不是给定目标。'))
        matrix('fitted');bar('value')
        num('loss_before','Initial half-MSE','初始半均方损失')
        num('loss_after','Final half-MSE','最终半均方损失')
        c.heading('Raw shift still cancels','原始平移仍会抵消')
        num('shift','Added to each raw bias','各原始偏置增加')
        num('change','Maximum Q change','Q最大变化')
        c.para(t('Fit check; no RL speed comparison.', '拟合检查；未比较RL学习速度。'))
    elif topic == 'prioritized-replay':
        c.para(t('Priorities [1,2,4]; alpha 1; beta 1.', '优先级[1,2,4]；alpha1；beta1。'))
        c.heading('Probability is not a weight','概率不等于权重')
        matrix('weights')
        c.para(t('Fixed gradients [-2,1,4].', '固定梯度[−2,1,4]。'))
        bar('means')
        c.para(t('Raw IS restores 1; normalization scales it.', '原始IS恢复1；归一化又缩放它。'))
        bar('counts')
        c.heading('Updates and overwrites','更新与覆盖')
        c.para(t('Rows show the new sampling probabilities.', '各行显示更新后的抽样概率。'))
        matrix('updates')
        c.para(t('Last repeated update wins: [1,7,4].', '重复取最后更新：[1,7,4]。'))
        c.para(t('New record gets 7; retained IDs [3,1,2].', '新记录取7；保留编号[3,1,2]。'))
        c.para(t('High priority does not guarantee a visit.', '高优先级不保证被抽到。'))
    else:
        c.para(t('Columns are return atoms, not actions.', '列为回报原子，不是动作。'))
        matrix('mass')
        c.para(t('Project: reward 0.5, discount 0.5.', '投影：奖励0.5、折扣0.5。'))
        c.para(t('Terminal: reward 0. No mass is lost.', '终止：奖励0。质量不会丢失。'))
        c.para(t('Clipped: reward 3, discount 0.5.', '截断：奖励3、折扣0.5。'))
        num('before_mean','Transformed mean','变换后均值')
        num('projected_mean','Projected mean','投影后均值')
        bar('variances')
        num('unclipped_mean','Reward-3 mean before clipping','奖励3：截断前均值')
        num('clipped_mean','Reward-3 mean after clipping','奖励3：截断后均值')
        bar('loss')
        c.para(t('Five-atom arithmetic; no full C51 agent.', '五原子算术；非完整C51智能体。'))
    return c.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--production', action='store_true')
    args = parser.parse_args()
    outputs = {}
    for topic in TOPICS:
        d = compute(topic,args.production)
        folder = R / 'public/examples/generative' / topic
        outputs[folder/'data.json'] = json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
        for lang in ['en','zh']:
            for mobile in [False,True]:
                outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')] = render(topic,d,lang=='zh',mobile)
    for path,value in outputs.items():
        if path.exists() and path.read_text()!=value:
            raise ValueError('Preserve existing output: '+str(path))
    for path,value in outputs.items():
        if not path.exists():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('x') as f: f.write(value)
    print('Four computed figures /16 bilingual responsive SVGs.')


if __name__ == '__main__':
    main()
