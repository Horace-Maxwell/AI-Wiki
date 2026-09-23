"""Five original bandit figures computed from identical actual bilingual MDX."""
from pathlib import Path
import argparse,ast,math,hashlib,html,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('bandit_drawing',R/'scripts/render-knowledge-graph-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared,bi,bars,plot,series=base.audio,base.shared,base.bi,base.bars,base.plot,base.series
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('exploration-exploitation','multi-armed-bandits','ucb','thompson-sampling','contextual-bandits')
TITLES=[('What does exploration buy?','探索买来了什么？'),('A reward is not a mean','奖励不等于均值'),('Mean plus uncertainty','均值加不确定半径'),('Sample a success probability','抽一个成功概率'),('Choose with context','情境改变选择')]


def compute(topic,production=False):
    if topic not in TOPICS:raise ValueError('Unknown topic')
    paths=[R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-014/drafts-014i/{topic}/{l}.mdx') for l in ['en','zh']]
    blocks=[re.findall(r'```python\n(.*?)\n```',p.read_text(),re.S) for p in paths]
    if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
    code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(paths[0]),'exec'),m.__dict__)
    r=json.loads(json.dumps(m.demo(),allow_nan=False))
    d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=r,numbers={},bars={},plots={},grids={},flows={},scope='Original synthetic bandit experiments. Reward, pseudo-regret, standard error, posterior parameters and theoretical bounds are distinct; no original-paper benchmark reproduction.')
    n,b,p,g,f=d['numbers'],d['bars'],d['plots'],d['grids'],d['flows']
    if topic=='exploration-exploitation':
        b['policy']=bars([bi('Arm 0','臂0'),bi('Arm 1','臂1'),bi('Arm 2','臂2')],r['policy'],[0,.5],bi('Action probability / epsilon 0.3','动作概率 / epsilon0.3'),[ORANGE,BLUE,BLUE])
        names=[('greedy','Greedy','贪心'),('constant','Fixed 0.1','固定0.1'),('slow','Slow 1/sqrt(t)','慢1/√t'),('fast','Fast 1/t²','快1/t²')]
        labels=[];values=[]
        for k,en,zh in names:
            v=r['comparisons'][k]['pseudoregret'];labels.append(bi(en+f" / SE {v['se']:.4g}",zh+f" / SE {v['se']:.4g}"));values.append(v['mean'])
        b['loss']=bars(labels,values,[0,60],bi('Mean cumulative pseudo-regret','平均累计伪遗憾'),[ORANGE,BLUE,TEAL,ORANGE])
        n['lock_pulls']=r['lock']['counts'][0]-1;n['floor']=r['constant_exploration_floor']
    elif topic=='multi-armed-bandits':
        hand=r['hand'];f['observed']=[dict(label=bi('Arm '+str(a)+' / '+str(hand['counts'][a])+' pulls','臂'+str(a)+' / '+str(hand['counts'][a])+'次'),value='mean = '+format(r['estimates'][a],'.8g')) for a in range(3)]
        b['accounting']=bars([bi('Mean-gap loss','均值差损失'),bi('Minus reward noise','减去奖励噪声'),bi('Observed shortfall','观测收益差')],[hand['pseudoregret'],-hand['reward_noise'],hand['observed_shortfall']],[-1.2,1.4],bi('Same six-pull trace','同一六次拉取轨迹'),[BLUE,ORANGE,TEAL])
        b['lucky']=bars([bi('Pseudo-regret','伪遗憾'),bi('Observed shortfall','观测收益差')],[r['lucky']['pseudoregret'],r['lucky']['observed_shortfall']],[-1,1],bi('Three successes / optimal arm','最优臂 / 三次全成功'),[BLUE,TEAL])
        n.update(round_robin=r['pseudoregret']['mean'],observed_mean=r['observed_shortfall']['mean'],observed_se=r['observed_shortfall']['se'])
    elif topic=='ucb':
        ex=r['index_example'];g['components']=dict(values=[[a,b] for a,b in zip(ex['estimates'],ex['radii'])],rows=[bi('Arm 0 / 90','臂0 / 90'),bi('Arm 1 / 10','臂1 / 10')],columns=[bi('Mean','均值'),bi('Radius','半径')],domain=[0,1])
        b['index']=bars([bi('Arm 0','臂0'),bi('Arm 1','臂1')],ex['scores'],[0,1.5],bi('Sum of the two components','两项相加的指数'),[BLUE,TEAL])
        b['guarantees']=bars([bi('Sample mean / 30 runs','样本均值 / 30次'),bi('Expected-regret bound','期望遗憾上界'),bi('Pathwise upper bound','单路径粗上界')],[r['pseudoregret']['mean'],r['theorem_expected_bound'],r['trivial_path_bound']],[0,400],bi('800 pulls / different meanings','800次拉取 / 三种用途'),[BLUE,ORANGE,ORANGE])
        n.update(sample_se=r['pseudoregret']['se'],fourth_clock=r['single_seed']['early'][3]['completed'])
    elif topic=='thompson-sampling':
        ex=r['posterior_example'];xs=[i/20 for i in range(21)];curves=[]
        for i,(a,beta) in enumerate(zip(ex['alpha'],ex['beta'])):
            assert a>=1 and beta>=1 and float(a).is_integer() and float(beta).is_integer()
            coef=math.factorial(int(a+beta-1))/(math.factorial(int(a-1))*math.factorial(int(beta-1)))
            ys=[coef*x**(a-1)*(1-x)**(beta-1) for x in xs]
            curves.append(series(str(i),ys,'Arm '+str(i),'臂'+str(i),[BLUE,TEAL][i]))
        p['density']=plot(xs,curves,[0,1,0,2.1],bi('Success-probability parameter','成功概率参数'),bi('Posterior density','后验密度'))
        b['selection']=bars([bi('Exact integral','精确积分'),bi('20000 draws','20000次抽样')],[ex['exact_probability_arm0'],ex['sampled_probability_arm0']],[0,1],bi('Probability of choosing arm 0','选臂0的概率'),[BLUE,TEAL])
        b['learning']=bars([bi('Posterior sampling','后验采样'),bi('Posterior-mean greedy','后验均值贪心')],[r['comparisons'][k]['mean'] for k in ['sample','mean']],[0,60],bi('Mean pseudo-regret / 800 rounds','平均伪遗憾 / 800轮'),[BLUE,ORANGE])
        n.update(sample_se=r['comparisons']['sample']['se'],greedy_se=r['comparisons']['mean']['se'])
    else:
        function=next(n for n in ast.parse(code).body if isinstance(n,ast.FunctionDef) and n.name=='train')
        assignments=[n for n in function.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='means' for t in n.targets)]
        assert len(assignments)==1
        reward_table=ast.literal_eval(assignments[0].value)
        g['rewards']=dict(values=reward_table,rows=[bi('Context 0','情境0'),bi('Context 1','情境1')],columns=[bi('Action 0','动作0'),bi('Action 1','动作1')],domain=[0,1])
        b['policy']=bars([bi('Always action 0','固定动作0'),bi('Always action 1','固定动作1'),bi('Use context','按情境选择')],[sum(row[0] for row in g['rewards']['values'])/2,r['best_context_free_value'],r['context_oracle_value']],[0,1],bi('Known-model expected reward','已知模型期望奖励'),[ORANGE,BLUE,TEAL])
        n.update(replay_mean=r['replay']['reward']['mean'],replay_se=r['replay']['reward']['se'],matches=r['replay']['target'],scans=r['replay']['scans']['mean'])
        b['bias']=bars([bi('Nonuniform matching','非均匀匹配'),bi('Target population','目标人群')],[r['biased_match_example']['match_mean'],r['biased_match_example']['target_value']],[0,1],bi('Separate selection-bias example','独立的筛选偏差例子'),[ORANGE,TEAL])
    return audio.drawing.drawing.clean(d)


def render(topic,d,zh,mobile):
    c=audio.AudioFigure(360 if mobile else 640,TITLES[TOPICS.index(topic)][zh],zh);t=c.choose
    c.parts[1]=re.sub(r'<desc id="desc">.*?</desc>','<desc id="desc">'+html.escape(t('Original computed bandit examples. Means, noise, sampling uncertainty and theorem bounds are labeled separately.','原创老虎机计算例；均值、噪声、采样不确定性和定理界分别标明。'))+'</desc>',c.parts[1])
    def num(k,en,cn):c.number(d,k,en,cn)
    def bar(k):shared.draw_bars(c,k,d['bars'][k])
    if topic=='exploration-exploitation':
        c.para(t('Estimates: [0.2, 0.5, 0.5].','估计：[0.2,0.5,0.5]。'));bar('policy')
        c.para(t('Exploration includes greedy actions.','探索也可选到贪心动作。'))
        c.heading('Four schedules / one instance','四种速度 / 一个实例')
        c.para(t('800 rounds; 30 paired seed labels.','800轮；30个配对种子。'));bar('loss')
        c.para(t('SE is across-run standard error.','SE是跨运行标准误。'))
        c.para(t('Bars show means, not error bounds.','条形表示均值，不是误差界。'))
        num('floor','Three-arm fixed-epsilon loss floor','三臂固定epsilon的损失下界')
        c.heading('Separate two-button lock','独立双按钮锁定例')
        num('lock_pulls','Further pulls of arm A','继续拉取A的次数')
        c.para(t('A pays 0.4; B mean 0.8 first failed.','A固定0.4；均值0.8的B首试失败。'))
    elif topic=='multi-armed-bandits':
        c.para(t('Actions: 0,1,2,2,0,2.','动作：0、1、2、2、0、2。'))
        c.para(t('Rewards: 1,0,1,1,0,1.','奖励：1、0、1、1、0、1。'));base.flow(c,'observed',[dict(row,value=row['value'].replace('mean = ','均值 = ') if zh else row['value']) for row in d['flows']['observed']])
        c.parts=[part for part in c.parts if 'data-flow-edge="observed:' not in part]
        c.para(t('Cards show counts and empirical means.','方框展示各臂计数与经验均值。'))
        c.heading('1.15 − 0.95 = 0.20','1.15 − 0.95 = 0.20');bar('accounting')
        c.heading('A lucky optimal arm','好运的最优臂');bar('lucky')
        c.heading('Fixed round-robin / 40 runs','固定轮流分配 / 40次')
        c.para(t(f"{d['result']['horizon']} pulls per run.",f"每次{d['result']['horizon']}次拉取。"))
        num('round_robin','Pseudo-regret each run','每次运行伪遗憾');num('observed_mean','Mean observed shortfall','观测收益差均值');num('observed_se','Across-run SE','跨运行标准误')
    elif topic=='ucb':
        c.para(t('100 completed pulls; counts 90 and 10.','已完成100次；计数90和10。'));base.matrix(c,'components',d['grids']['components']);bar('index')
        c.para(t('The larger index chooses arm 1.','指数较大，选臂1。'))
        c.heading('Three different quantities','三个量，用途不同');bar('guarantees');num('sample_se','Sample mean SE','样本均值标准误')
        c.para(t('One empirical mean does not prove a theorem.','单个经验均值不能证明定理。'))
        num('fourth_clock','Completed pulls before decision 4','第四次决策前已完成次数')
    elif topic=='thompson-sampling':
        c.para(t('Posteriors: Beta(2,1), Beta(1,1).','后验：Beta(2,1)、Beta(1,1)。'));c.chart('density',d['plots']['density']);bar('selection')
        c.para(t('No new feedback during these 20000 draws.','这20000次抽样没有新反馈。'))
        c.heading('Separate learning / 30 seeds','独立学习实验 / 30种子');bar('learning')
        num('sample_se','Sampling SE','采样方案标准误');num('greedy_se','Mean-greedy SE','均值贪心标准误')
        c.para(t('No forced initial pull of every arm.','没有强制各臂初始拉一次。'))
    else:
        c.para(t('Two equally likely synthetic contexts.','两种等概率合成情境。'));base.matrix(c,'rewards',d['grids']['rewards']);bar('policy')
        c.heading('Fresh uniform logs / 30 seeds','新均匀日志 / 30种子')
        num('replay_mean','Replay reward mean','回放奖励均值');num('replay_se','Across-run SE','跨运行标准误');num('matches','Accepted events each run','每次接受事件数');num('scans','Mean rows scanned','平均扫描行数')
        c.para(t('Expected scans: 800, not a fixed stop.','期望扫描800行，不是固定停止点。'))
        c.heading('A different logging rule','换一种记录规则');bar('bias')
        c.para(t('Retained context weights: 0.9 and 0.1.','保留情境权重：0.9与0.1。'))
    return c.finish()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args();outputs={}
    for topic in TOPICS:
        d=compute(topic,args.production);folder=R/'public/examples/generative'/topic
        outputs[folder/'data.json']=json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
        for lang in ['en','zh']:
            for mobile in [False,True]:outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')]=render(topic,d,lang=='zh',mobile)
    for path,text in outputs.items():
        if path.exists() and path.read_text()!=text:raise ValueError('Preserve prior output: '+str(path))
    for path,text in outputs.items():
        if not path.exists():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('x') as f:f.write(text)
    print('Five computed figures / 20 bilingual responsive SVGs.')
if __name__=='__main__':main()
