"""Six original MC/TD figures computed from identical actual bilingual MDX."""
from pathlib import Path
import argparse,hashlib,html,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('mc_td_drawing',R/'scripts/render-knowledge-graph-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared,bi,bars,plot,series=base.audio,base.shared,base.bi,base.bars,base.plot,base.series
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('monte-carlo-rl','temporal-difference','sarsa','n-step-returns','eligibility-traces','td-lambda')
TITLES=[('Which visits count?','哪些访问进入平均？'),('Let the reward travel','奖励怎样传到更早状态'),('Use the sampled action','目标采用已采样动作'),('Wait, then update','先等待，再更新'),('Remember earlier visits','记住较早的访问'),('Same data, two timings','同一数据，两种更新时机')]


def compute(topic,production=False):
    if topic not in TOPICS:raise ValueError('Unknown topic')
    paths=[R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-014/drafts-014h/{topic}/{l}.mdx') for l in ['en','zh']]
    blocks=[re.findall(r'```python\n(.*?)\n```',p.read_text(),re.S) for p in paths]
    if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
    code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(paths[0]),'exec'),m.__dict__)
    r=json.loads(json.dumps(m.demo(),allow_nan=False))
    d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=r,numbers={},bars={},plots={},grids={},flows={},scope='Original synthetic returns, updates and sampling experiments. Counts, values and targets are distinguished; no empirical benchmark claim.')
    n,b,p,g,f=d['numbers'],d['bars'],d['plots'],d['grids'],d['flows']
    if topic=='monte-carlo-rl':
        b['means']=bars([bi('First visit','首次访问'),bi('Every visit','每次访问')],[r[k]['values'][0] for k in ['first','every']],[0,4],bi('State 0 / estimated return','状态0 / 估计回报'),[BLUE,TEAL])
        n.update(first_count=r['first']['counts'][0],every_count=r['every']['counts'][0])
        b['training']=bars([bi('First / 5000 episodes','首次 / 5000回合'),bi('Every / same episodes','每次 / 相同回合'),bi('Fresh seed / 2000','新种子 / 2000回合'),bi('Known model','已知模型')],[r['trained']['first']['values'][0],r['trained']['every']['values'][0],r['heldout_entry_mean'],r['model_reference'][0]],[0,5],bi('Entry value / advance-spin rule','入口价值 / 前进转盘规则'),[BLUE,TEAL,BLUE,ORANGE])
    elif topic=='temporal-difference':
        g['propagation']=dict(values=[r[k]['values'][:2] for k in ['first_episode','second_episode']],rows=[bi('Episode 1','回合1'),bi('Episode 2','回合2')],columns=[bi('Entry','入口'),bi('Room','房间')],domain=[0,4])
        b['boundary']=bars([bi('Cutoff at room','房间采集截断'),bi('True terminal','真正终止')],[r['cutoff_target'],r['terminal_target']],[0,4],bi('One-step target / reward 0','一步目标 / 奖励0'),[BLUE,ORANGE])
        n.update(trained_entry=r['trained']['values'][0],reference=r['model_reference'][0])
    elif topic=='sarsa':
        b['targets']=bars([bi('Sampled next action','已采样下一动作'),bi('Maximum next action','下一动作最大值')],[r['sampled_update']['target'],r['max_action_target']],[0,4],bi('Target / reward 0, gamma 0.9','目标 / 奖励0，gamma0.9'),[BLUE,ORANGE])
        n['updated_q']=r['sampled_update']['q'][0][1]
        g['trained_q']=dict(values=r['trained']['q'][:2],rows=[bi('Entry','入口'),bi('Room','房间')],columns=[bi('Exit','离开'),bi('Other','另一个')],domain=[0,5])
        b['policies']=bars([bi('Epsilon 0.2 rule','epsilon0.2规则'),bi('No-exploration optimum','无探索最优')],[r['fixed_behavior_reference'][0],r['optimal_reference'][0]],[0,5],bi('Model-derived entry value','模型推导的入口价值'),[TEAL,ORANGE])
    elif topic=='n-step-returns':
        g['targets']=dict(values=[r['fixed_value_targets'][str(k)] for k in [1,2,3]],rows=[bi('n = '+str(k),'n = '+str(k)) for k in [1,2,3]],columns=[bi('t = '+str(k),'t = '+str(k)) for k in range(3)],domain=[0,4])
        f['schedule']=[dict(label=bi('Start '+str(x['time'])+' / available '+str(x['available']),'起点'+str(x['time'])+' / 可用时刻'+str(x['available'])),value='target = '+format(x['target'],'.8g')) for x in r['online']['2']['trace']]
        n.update(cutoff=r['cutoff_target'],terminal=r['terminal_target'])
    elif topic=='eligibility-traces':
        rows=r['results'];p['traces']=plot([0,1,2],[series(k,[x['trace'][0] for x in rows[k]['history']],en,zh,c) for k,en,zh,c in [('accumulating','Accumulating','累积',BLUE),('replacing','Replacing','替换',TEAL)]],[0,2,0,1.6],bi('Visit index / states 0,1,0','访问下标 / 状态0、1、0'),bi('Trace of state 0','状态0的迹'))
        b['values']=bars([bi('Accumulating','累积'),bi('Replacing','替换')],[rows[k]['values'][0] for k in ['accumulating','replacing']],[0,2.1],bi('Final state-0 value','最终状态0价值'),[BLUE,TEAL])
        n.update(lambda_zero=r['lambda_zero']['values'][0],new_episode_state0=r['next_episode']['values'][0])
    else:
        rows=r['rows'];chosen=next(x for x in rows if x['lam']==.8)
        b['weights']=bars([bi('One step','一步'),bi('Two steps','两步'),bi('Complete tail','完整尾部')],chosen['weights'],[0,1],bi('Weights / 3 transitions, lambda 0.8','权重 / 3次转移，lambda0.8'),[BLUE,TEAL,ORANGE])
        p['timing']=plot([x['lam'] for x in rows],[series(k,[x[k]['values'][0] for x in rows],en,zh,c) for k,en,zh,c in [('forward','Offline / forward','离线 / 前向',BLUE),('online','Online / traces','在线 / 迹',ORANGE)]],[0,1,1.5,2.7],bi('Lambda / four computed settings','lambda / 四个计算设置'),bi('Final state-0 value / zoomed axis','最终状态0价值 / 局部标尺'))
        n.update(offline_gap=max(abs(a-b) for x in rows for a,b in zip(x['forward']['values'],x['backward']['values'])),weight_sum=sum(chosen['weights']))
    return audio.drawing.drawing.clean(d)


def render(topic,d,zh,mobile):
    c=audio.AudioFigure(360 if mobile else 640,TITLES[TOPICS.index(topic)][zh],zh);t=c.choose
    c.parts[1]=re.sub(r'<desc id="desc">.*?</desc>','<desc id="desc">'+html.escape(t('Original calculated examples. Visit counts, targets, values and timing are labeled.','原创计算例；访问计数、目标、价值与时刻分别标明。'))+'</desc>',c.parts[1])
    def num(k,en,cn):c.number(d,k,en,cn)
    def bar(k):shared.draw_bars(c,k,d['bars'][k])
    if topic=='monte-carlo-rl':
        c.para(t('States: 0 → 1 → 0 → terminal','状态：0 → 1 → 0 → 终止'),'mono')
        c.para(t('Rewards: 0, 1.6, 2. Gamma 0.9.','奖励：0、1.6、2；gamma0.9。'))
        c.para(t('Returns: 3.06, 3.4, 2.','回报：3.06、3.4、2。'))
        bar('means');num('first_count','First-visit count','首次访问计数');num('every_count','Every-visit count','每次访问计数')
        c.heading('A separate sampling experiment','另一个采样实验');bar('training')
        c.para(t('The hand-built path and training policy differ.','手造轨迹与训练策略不同。'))
        c.para(t('Same training data, different accepted visits.','相同训练数据，纳入访问不同。'))
    elif topic=='temporal-difference':
        c.para(t('Route: entry → room → terminal','路线：入口 → 房间 → 终止'))
        c.para(t('Rewards 0,4; initial values 0.','奖励0、4；初值为零。'))
        c.para(t('Alpha 0.5; gamma 0.9.','alpha0.5；gamma0.9。'))
        base.matrix(c,'propagation',d['grids']['propagation'])
        c.heading('Stop collecting, or end the task?','结束采集，还是结束任务？')
        c.para(t('Separate input: room value 4.','独立输入：房间价值4。'));bar('boundary')
        c.heading('Stochastic arcade / 5000 episodes','随机街机 / 5000回合')
        num('trained_entry','Sampled entry value','采样入口价值');num('reference','Known-model entry value','模型入口价值')
        c.para(t('One fixed seed; no error certificate.','单个固定种子，没有误差证书。'))
    elif topic=='sarsa':
        c.para(t('Next-action values: 4 and 1.','下一动作价值：4和1。'))
        c.para(t('Exploration sampled the action worth 1.','探索采样了价值1的动作。'));bar('targets')
        num('updated_q','Old Q 5, alpha 0.5 → new Q','旧Q5、alpha0.5 → 新Q')
        c.heading('Learned Q / 20000 episodes','学到的Q / 20000回合');base.matrix(c,'trained_q',d['grids']['trained_q'])
        c.para(t('Other = advance at entry, spin in room.','另一动作：入口前进，房间转盘。'))
        c.heading('State value is a different quantity','状态价值是另一个量');bar('policies')
        c.para(t('Fixed behavior around advance/spin.','围绕前进/转盘的固定行为策略。'))
    elif topic=='n-step-returns':
        c.para(t('States 0,1,0,terminal; rewards 0,1.6,2.','状态0、1、0、终止；奖励0、1.6、2。'))
        c.para(t('Fixed table [1,2,0]; gamma 0.9.','固定表[1,2,0]；gamma0.9。'))
        base.matrix(c,'targets',d['grids']['targets'])
        c.heading('n=2 / update when ready','n=2 / 可用时才更新');base.flow(c,'schedule',d['flows']['schedule'])
        c.para(t('Arrows show execution order, not elapsed time.','箭头表示执行顺序，不表示耗时。'))
        c.heading('One observed reward 0, n=5','只见奖励0，n=5')
        num('cutoff','Cutoff / next value 4','截断 / 后继价值4');num('terminal','True termination','真正终止')
    elif topic=='eligibility-traces':
        c.para(t('Visits 0,1,0; gamma × lambda = 0.72.','访问0、1、0；gamma×lambda=0.72。'))
        c.chart('traces',d['plots']['traces'])
        c.para(t('Accumulating can exceed 1.','累积迹可以超过1。'))
        c.heading('Distribute the same final TD error','分配同一个最终TD误差')
        c.para(t('Alpha 0.5; final delta 0.2904.','alpha0.5；最终delta0.2904。'));bar('values')
        num('lambda_zero','State 0 / lambda 0','状态0 / lambda0');num('new_episode_state0','New episode / state 0','新回合 / 状态0')
        c.para(t('New episode visits only state 1.','新回合只访问状态1。'))
    else:
        c.para(t('Same repeated-state episode; alpha 0.5.','相同重复状态回合；alpha0.5。'));bar('weights');num('weight_sum','Weight sum','权重和')
        c.heading('Freeze or update the table?','冻结价值表，还是立即更新？');c.chart('timing',d['plots']['timing'])
        c.para(t('Dots are calculations; lines connect them.','点为计算结果，线连接这些点。'))
        num('offline_gap','Offline view discrepancy','离线两视角的数值差')
        c.para(t('Forward and backward offline results agree.','离线前后向结果相等。'))
        c.para(t('Ordinary online traces can differ.','普通在线迹可以得到不同结果。'))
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
    print('Six computed figures / 24 bilingual responsive SVGs.')
if __name__=='__main__':main()
