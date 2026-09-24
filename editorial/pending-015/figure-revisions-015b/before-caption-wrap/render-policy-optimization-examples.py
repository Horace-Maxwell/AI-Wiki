"""Original 015b computed figures from identical actual bilingual MDX programs."""
from pathlib import Path
import argparse
import contextlib
import hashlib
import html
import importlib.util
import io
import json
import math
import re
import types

R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('policy_figure_base',R/'scripts/render-knowledge-graph-examples.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared,bi,bars,plot,series=base.audio,base.shared,base.bi,base.bars,base.plot,base.series
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('policy-gradients','reinforce','actor-critic','advantage-estimation','trpo','ppo')
TITLES=[('Check the gradient','核对策略梯度'),('A baseline can add variance','基线也会增加方差'),
        ('Where critic error enters','评论家误差从哪进入'),('Two boundary switches','两个边界开关'),
        ('Check the actual step','检查实际更新步'),('A flat term is not a bound','剪平目标不等于限界')]


def grid(values,rows,columns,domain):
    return dict(values=values,rows=[bi(*x) for x in rows],columns=[bi(*x) for x in columns],domain=domain)


def compute(topic,production=False):
    if topic not in TOPICS:raise ValueError('Unknown topic')
    paths=[R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-015/drafts-015b/{topic}/{l}.mdx') for l in ('en','zh')]
    blocks=[re.findall(r'```python\n(.*?)\n```',p.read_text(),re.S) for p in paths]
    if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
    code=blocks[0][0]+'\n';m=types.ModuleType('figure_'+topic.replace('-','_'))
    exec(compile(code,str(paths[0]),'exec'),m.__dict__)
    out=io.StringIO()
    with contextlib.redirect_stdout(out):m.main()
    result=json.loads(out.getvalue())
    d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=result,numbers={},bars={},plots={},grids={},
           scope='Original finite-MDP, Bernoulli, fragment and exact-context calculations; not paper benchmark replication or general improvement guarantees.')
    n,b,g,p=d['numbers'],d['bars'],d['grids'],d['plots']
    if topic=='policy-gradients':
        r=result
        g['gradient']=grid([r['score_gradient'],r['finite_difference'],r['missing_outer_discount']],
          [('Score','得分法'),('Diff','差分'),('No time','漏时间')],[('start','起点'),('left','左路'),('right','右路')],[-.15,.15])
        gammas=[i/20 for i in range(21)]
        values=[m.evaluate([0.,0.,0.],x)[1] for x in gammas]
        p['discount']=plot(gammas,[series('start',[v[0] for v in values],'Start logit','起点logit',BLUE),
           series('left',[v[1] for v in values],'Left logit','左路logit',ORANGE),
           series('right',[v[2] for v in values],'Right logit','右路logit',TEAL)], [0,1,-.05,.15],bi('Discount gamma / zero logits','折扣gamma / 三个logit为零'),bi('Derivative of start return','起点回报的导数'))
        n.update(value=r['value'],max_difference=max(abs(a-b) for a,b in zip(r['score_gradient'],r['finite_difference'])),
                 baseline_change=max(abs(a-b) for a,b in zip(r['score_gradient'],r['with_time_baseline'])))
    elif topic=='reinforce':
        r=result['p_0_8_moments']
        b['variance']=bars([bi('b = 0','b = 0'),bi('b = V = 0.8','b = V = 0.8'),bi('b = 0.2','b = 0.2')],
            [r[str(x)]['variance'] for x in (0.,.8,.2)],[0,.06],bi('Logit-gradient variance / float arithmetic','logit梯度方差 / 浮点计算'),[BLUE,ORANGE,TEAL])
        g['seeds']=grid([[a['return'],b['return']] for a,b in zip(result['runs']['zero_baseline'],result['runs']['learned_baseline'])],
            [(str(i),str(i)) for i in range(8)],[('zero','零基线'),('learned','学基线')],[0,.8])
        n.update(mean_gradient=r['0.0']['mean'],variance_ratio=r['0.8']['variance']/r['0.0']['variance'],
                 initial=result['initial_return'],optimal=result['optimal_return'])
    elif topic=='actor-critic':
        r=result['runs'][0]
        g['critic']=grid([r['critic'],r['exact_values']], [('critic','评论家'),('exact','精确值')],
                        [('start','起点'),('left','左路'),('right','右路')],[0,1])
        b['boundary']=bars([bi('True terminal','真终止'),bi('Time limit only','仅时间截断')],
                          [result['boundary']['terminal'],result['boundary']['time_limit']],[0,11],bi('TD error / r=2, V=0.4, next V=10','TD误差 / r=2，V=0.4，下一值10'),[BLUE,ORANGE])
        g['seeds']=grid([[r['return'],r['critic_max_error']] for r in result['runs']],
                       [(str(i),str(i)) for i in range(8)],[('return','回报'),('max err','最大误差')],[0,.8])
        n['biased_gradient_increment']=.9*.5*(1-.5)*1.
    elif topic=='advantage-estimation':
        args=([1.,2.,3.],[.2,.4,.6],[.4,.6,.8],[False]*3,[False,False,True])
        g['horizons']=grid([m.gae(*args,lam=l)['advantages'] for l in (0.,.8,1.)],
                 [('λ=0','λ=0'),('λ=0.8','λ=0.8'),('λ=1','λ=1')],[('t0','t0'),('t1','t1'),('t2','t2')],[0,6])
        b['boundary']=bars([bi('True terminal','真终止'),bi('Time limit only','仅时间截断')],
                 [result['terminal']['advantages'][0],result['time_limit']['advantages'][0]],[0,11],bi('Single-transition advantage','单转移优势'),[BLUE,ORANGE])
        n.update(reset_safe=result['reset_boundary']['advantages'][0],new_episode_reward=100.,
                 lambda_one=result['lambda_one']['advantages'][0])
    elif topic=='trpo':
        h=result['history'];indices=list(range(13))
        p['returns']=plot(indices,[series('return',[.5]+[x['value'] for x in h],'Exact expected return','精确期望回报',TEAL)],
                           [0,12,0,1],bi('Accepted update count','已接受更新次数'),bi('Fixed-context expected reward','固定上下文的期望奖励'))
        b['rare']=bars([bi('Mean over states','状态平均'),bi('Rare-state maximum','稀有状态最大')],
               [result['rare_state']['mean_kl'],result['rare_state']['max_kl']],[0,1.7],bi('Old || new KL / nats','旧 || 新 KL / nat'),[TEAL,ORANGE])
        old=[-5.718394353194116,-7.826232910558913];limit=.013312618180956411
        new,info=m.trust_step(old,m.batch(old),limit=limit,damping=0.)
        full=[2*v-o for v,o in zip(new,old)]
        b['backtrack']=bars([bi('Full candidate','完整候选步'),bi('Accepted half','接受半步'),bi('KL limit','KL上限')],
             [m.mean_kl(full,m.batch(old)),info['kl'],limit],[0,.018],bi('Separate exact backtracking example','另一个精确回溯例'),[ORANGE,TEAL,BLUE])
        n.update(final_return=h[-1]['value'],final_kl=h[-1]['kl'],fraction=info['fraction'])
    else:
        ratios=[.5+i/100 for i in range(101)]
        for a,key in [(2.,'positive'),(-2.,'negative')]:
            p[key]=plot(ratios,[series('clipped',[m.clipped_term(r,a) for r in ratios],'PPO clipped term','PPO剪切项',TEAL),
               series('unclipped',[r*a for r in ratios],'Unclipped ratio × A','未剪切ratio × A',ORANGE)],
               [.5,1.5,0,3] if a>0 else [.5,1.5,-3,0],bi('Probability ratio / epsilon = 0.2','概率比 / epsilon=0.2'),bi(f'Advantage A = {a:g}',f'优势A = {a:g}'))
        over=result['one_step_overshoot']
        b['ratio']=bars([bi('Upper clip point','剪切上拐点'),bi('After one large step','一个大步之后')],
                        [1.2,over['max_ratio']],[0,2.1],bi('Observed action-1 probability ratio','实际动作1概率比'),[BLUE,ORANGE])
        n.update(overshoot_logit=over['logit'],overshoot_kl=over['kl'],steps=over['steps'])
    return audio.drawing.drawing.clean(d)


def render(topic,d,zh,mobile):
    c=audio.AudioFigure(360 if mobile else 640,TITLES[TOPICS.index(topic)][zh],zh);t=c.choose
    desc=t('Computed policy gradients, baselines, bootstrap boundaries, trust regions and clipping. Independent teaching examples, not benchmarks.',
           '真实计算的策略梯度、基线、自举边界、信任域和剪切；独立教学例，非基准复现。')
    c.parts[1]=re.sub(r'<desc id="desc">.*?</desc>','<desc id="desc">'+html.escape(desc)+'</desc>',c.parts[1])
    def num(k,en,cn):c.number(d,k,en,cn)
    def bar(k):shared.draw_bars(c,k,d['bars'][k])
    def matrix(k):base.matrix(c,k,d['grids'][k])
    def curve(k):c.chart(k,d['plots'][k])
    if topic=='policy-gradients':
        c.para(t('Four trajectories; logits [0.2, -0.4, 0.7].','四条轨迹；logit为[0.2,-0.4,0.7]。'))
        c.para(t('Discount = 0.9; rows compare gradients.','折扣0.9；各行比较三维梯度。'))
        matrix('gradient');num('value','Expected discounted return','期望折扣回报')
        num('max_difference','Score vs finite difference / max gap','得分法与差分 / 最大差')
        num('baseline_change','Fixed-baseline change / max gap','固定基线前后 / 最大差')
        c.heading('Change the objective discount','改变目标中的折扣');curve('discount')
        c.para(t('The second decision also needs its time weight.','第二次决策仍需要外层时间权重。'))
    elif topic=='reinforce':
        c.para(t('One-step Bernoulli: p=0.8, reward=action.','单步Bernoulli：p=0.8，奖励=动作。'))
        bar('variance');c.para(t('At b=0.2, exact variance is zero; the tiny residue is roundoff.', 'b=0.2时精确方差为零，极小残差来自浮点舍入。'));num('mean_gradient','Mean gradient / all three baselines','三个基线的梯度均值')
        num('variance_ratio','Value baseline / zero variance ratio','价值基线与零基线方差比')
        c.heading('Separate two-step training game','另一个两步训练游戏')
        c.para(t('Rows: seeds 0–7. Both variants retain all runs.','各行是种子0—7，两组保留全部运行。'))
        matrix('seeds');num('initial','Initial expected return','初始期望回报');num('optimal','Optimal deterministic return','最优确定性回报')
        c.para(t('These small runs do not establish a baseline advantage.','这些小规模运行不证明基线训练更优。'))
    elif topic=='actor-critic':
        c.para(t('Episode boundaries change the bootstrap.','回合边界决定是否保留自举。'));bar('boundary')
        c.heading('Learned and exact values / seed 0','学习值与精确值 / 种子0');matrix('critic')
        c.para(t('6000 two-step episodes; three state values.','6000个两步回合；三个状态值。'))
        c.heading('All eight seeds','全部八个种子');matrix('seeds')
        c.para(t('High return does not certify every critic value.','回报高不代表每个状态值都准确。'))
        c.heading('Separate case: zero logits','另例：三个logit为零');num('biased_gradient_increment','Right-state error +1 / start bias','右路值高估1 / 起点梯度偏移')
    elif topic=='advantage-estimation':
        c.para(t('Rewards [1,2,3]; values [0.2,0.4,0.6,0.8].','奖励[1,2,3]；值[0.2,0.4,0.6,0.8]。'))
        c.para(t('Discount 0.9; retain the fragment endpoint value.','折扣0.9；保留片段末值。'));matrix('horizons')
        num('lambda_one','Lambda 1 / first advantage','lambda=1 / 第一个优势')
        c.heading('Same transition, different boundary','同一转移，不同边界')
        c.para(t('Reward 2; current value 0.4; next value 10.','奖励2；当前值0.4；下一值10。'));bar('boundary')
        c.heading('Do not cross a reset','不要跨重置传播')
        c.para(t('Truncated row: reward 1; next value 2.','截断行：奖励1，下一值2。'))
        num('new_episode_reward','Reward in the new episode','新回合奖励');num('reset_safe','Previous advantage / trace cut','上一回合优势 / 切断迹')
    elif topic=='trpo':
        c.para(t('Three fixed contexts; shared two-parameter policy.','三个固定上下文；共享两个策略参数。'));curve('returns')
        num('final_return','Final expected return','最终期望回报');num('final_kl','Final accepted KL','最后接受步KL')
        c.heading('Average is not maximum','平均值不是最大值')
        c.para(t('Rare-state weight 0.001; mean limit 0.01.','稀有状态权重0.001；平均上限0.01。'));bar('rare')
        c.heading('A full step can fail','完整候选步也会失败');bar('backtrack');num('fraction','Accepted step fraction','接受步长比例')
        c.para(t('Full candidate rejected; half step passes actual KL.','完整步被拒绝；半步通过实际KL检查。'))
    else:
        c.para(t('Positive and negative advantages clip opposite sides.','正负优势在相反方向剪平。'));curve('positive');curve('negative')
        c.heading('One update can overshoot','一次更新就能越界');bar('ratio')
        num('overshoot_logit','Logit after rate-10 update','步长10更新后的logit')
        num('overshoot_kl','Actual old || new KL','实际旧 || 新 KL');num('steps','Updates before early stopping','早停前已执行更新数')
        c.para(t('Stopping the next update does not undo this one.','停止下一步，不会撤销已经越界的一步。'))
    return c.finish()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
    outputs={}
    for topic in TOPICS:
        d=compute(topic,args.production);folder=R/'public/examples/generative'/topic
        outputs[folder/'data.json']=json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
        for lang in ('en','zh'):
            for mobile in (False,True):outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')]=render(topic,d,lang=='zh',mobile)
    for path,text in outputs.items():
        if path.exists() and path.read_text()!=text:raise ValueError('Preserve existing figure: '+str(path))
    for path,text in outputs.items():
        if not path.exists():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('x') as f:f.write(text)
    print('Six computed figure groups; 24 bilingual responsive SVGs.')


if __name__=='__main__':main()
