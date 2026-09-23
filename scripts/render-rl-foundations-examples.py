"""Original RL illustrations, calculated from the identical bilingual MDX programs."""
from pathlib import Path
import argparse
import hashlib
import html
import importlib.util
import json
import math
import re
import types

R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('rl_drawing_base',R/'scripts/render-knowledge-graph-examples.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared,bi,bars,plot,series=base.audio,base.shared,base.bi,base.bars,base.plot,base.series
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('reinforcement-learning','rewards-returns','policies-values','policy-evaluation','policy-iteration','value-iteration')
TITLES=[('Try a rule, count returns','试一条规则，统计回报'),('A longer route can lose','走得更久，也可能亏损'),('When do you flip a coin?','你在哪个时刻抛硬币？'),('Same rule, two sweeps','同一规则，两种扫描'),('Improve, then evaluate','改进，再评估'),('Same actions, new values','动作相同，价值仍在变')]


def compute(topic,production=False):
    if topic not in TOPICS:raise ValueError('Unknown topic')
    paths=[R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-014/drafts-014g/{topic}/{l}.mdx') for l in ['en','zh']]
    blocks=[re.findall(r'```python\n(.*?)\n```',p.read_text(),re.S) for p in paths]
    if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('Require one identical bilingual program')
    code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(paths[0]),'exec'),m.__dict__)
    r=json.loads(json.dumps(m.demo(),allow_nan=False))
    d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=r,numbers={},bars={},plots={},grids={},flows={},scope='Original finite teaching models; empirical means, exact model values and error certificates are distinguished. No public benchmark.')
    n,b,p,g,f=d['numbers'],d['bars'],d['plots'],d['grids'],d['flows']
    if topic=='reinforcement-learning':
        rows=r['training']['history']
        p['learning']=plot([x['episodes_per_policy'] for x in rows],[series(str(i),[x['means'][i] for x in rows],en,zh,c) for i,en,zh,c in [(0,'Exit','离开',ORANGE),(1,'Advance, exit','前进再离开',BLUE),(2,'Advance, spin','前进再旋转',TEAL)]],[0,200,0,6],bi('Episodes per rule','每条规则的回合数'),bi('Mean discounted return','平均折扣回报'))
        b['comparison']=bars([bi('Training / 200','训练 / 200回合'),bi('Fresh seed / 2000','新种子 / 2000回合'),bi('Exact model','精确模型')],[r['training']['means'][2],r['heldout_seed_mean'],r['model_reference'][2]],[0,5],bi('Selected rule / gamma = 0.9','选中规则 / gamma = 0.9'),[BLUE,TEAL,ORANGE])
        n.update(training_steps=r['training']['environment_steps'],cutoff_bound=r['max_100_step_omitted_return'])
    elif topic=='rewards-returns':
        original=r['discounts'][2]
        b['original']=bars([bi('Short [2]','短路 [2]'),bi('Long [0,0,3]','长路 [0,0,3]')],[original['short'],original['long']],[-.5,3],bi('Return / gamma = 0.9','回报 / gamma = 0.9'),[BLUE,TEAL])
        b['shifted']=bars([bi('Short [1]','短路 [1]'),bi('Long [-1,-1,2]','长路 [-1,-1,2]')],[r['shifted_minus_one']['short'],r['shifted_minus_one']['long']],[-.5,3],bi('Same scale / reward minus 1','相同标尺 / 每步奖励减1'),[BLUE,ORANGE])
        n.update(zero_boundary=r['zero_terminal_potential']['boundary'],nonzero_boundary=r['nonzero_terminal_potential']['boundary'],bootstrapped=r['cutoff_with_bootstrap'],unbootstrapped=r['cutoff_without_bootstrap'])
    elif topic=='policies-values':
        g['values']=dict(values=[[r['values'][i],*r['action_values'][i]] for i in range(2)],rows=[bi('Entry','入口'),bi('Room','房间')],columns=[bi('v','v'),bi('q(exit)','q(离开)'),bi('q(other)','q(另一个)')],domain=[0,5])
        b['occupancy']=bars([bi('Entry','入口'),bi('Room','房间'),bi('Terminal','终止')],r['discounted_occupancy'],[0,1],bi('Normalized discounted mass','归一化折扣占据质量'),[BLUE,TEAL,ORANGE])
        b['mixtures']=bars([bi('Flip every visit','每次到访抛硬币'),bi('Flip once at start','开始时只抛一次')],[r['values'][0],r['half_mixture_of_whole_policies'][0]],[0,4],bi('Expected return / start at entry','期望回报 / 从入口开始'),[BLUE,TEAL])
    elif topic=='policy-evaluation':
        P,rewards=m.model();policy=m.policy_matrix([1,1,0],P)
        d['full_traces']={}
        for row in r['methods']:
            mode=row['mode'];_,trace=m.iterative_evaluation(P,rewards,policy,mode=mode)
            exact=m.exact_value(P,rewards,policy,.9)
            errors=[max(abs(a-b) for a,b in zip(x['value'],exact)) for x in trace]
            bounds=[x['error_bound'] for x in trace]
            if not all(x>0 for x in errors+bounds):raise ValueError('Log chart requires positive errors, no clipping to epsilon')
            d['full_traces'][mode]=dict(trace=trace,actual_errors=errors)
            p[mode]=plot([x['sweep'] for x in trace],[series('error',[math.log10(x) for x in errors],'Actual error','实际误差',BLUE),series('bound',[math.log10(x) for x in bounds],'Residual bound','残差界',ORANGE)],[0,100,-10,2],bi('Full sweeps / same axis','完整扫描次数 / 相同标尺'),bi('log10(max error or bound)','log10(最大误差或界)'))
            n[mode]=row['sweeps']
    elif topic=='policy-iteration':
        f['policies']=[dict(label=bi('Rule '+str(i)+': '+str(row['actions'][:2]),'规则'+str(i)+'：'+str(row['actions'][:2])),value='v(entry) = '+format(row['values'][0],'.8g')) for i,row in enumerate(r['result']['trace'])]
        # The article's separate one-state near-tie example, executed with its own functions.
        P=m.np.ones((1,2,1));reward=m.np.array([[0.,5e-7]])
        held=m.policy_iteration(P,reward,tie_tolerance=1e-6)
        better=m.exact_value(P,reward,m.policy_matrix([1],P),.9)
        d['near_tie']=dict(result=held,better_value=better.tolist())
        n.update(tolerance=held['tie_tolerance'],remaining_gap=float(better[0]-held['values'][0]),certificate=held['value_error_bound'])
    else:
        early=r['result']['selected_trace'][1:4]
        g['early']=dict(values=[x['values'][:2] for x in early],rows=[bi('Sweep '+str(x['sweep']),'扫描'+str(x['sweep'])) for x in early],columns=[bi('v(entry)','v(入口)'),bi('v(room)','v(房间)')],domain=[0,5])
        d['early_actions']=[x['greedy_actions'][:2] for x in early]
        rows=r['discount_comparison']
        b['discount']=bars([bi('gamma '+str(x['gamma']),'gamma '+str(x['gamma'])) for x in rows],[x['sweeps'] for x in rows],[0,160],bi('Full sweeps / bound <= 1e-9','完整扫描 / 误差界 <= 1e-9'),[BLUE,BLUE,TEAL,ORANGE])
        n.update(early_residual=early[-1]['residual'],value_bound=r['result']['value_error_bound'],policy_bound=r['result']['greedy_policy_loss_bound'])
    return audio.drawing.drawing.clean(d)


def render(topic,d,zh,mobile):
    c=audio.AudioFigure(360 if mobile else 640,TITLES[TOPICS.index(topic)][zh],zh);t=c.choose
    desc=t('Computed teaching examples. Axes distinguish returns, counts and error bounds.','正文程序计算的教学例子；分别标明回报、次数与误差界。')
    c.parts[1]=re.sub(r'<desc id="desc">.*?</desc>','<desc id="desc">'+html.escape(desc)+'</desc>',c.parts[1])
    def num(key,en,cn):c.number(d,key,en,cn)
    if topic=='reinforcement-learning':
        c.para(t('Three fixed rules; a learner sees transitions, not the probability table.','三条固定规则；学习器看交互，不看概率表。'))
        c.chart('learning',d['plots']['learning'])
        c.para(t('Dots are recorded means; lines connect them.','点为记录均值，线只连接记录点。'))
        c.para(t('One random seed, no confidence band.','单个随机种子，没有置信带。'))
        c.heading('Check the chosen rule','检查选中的规则');shared.draw_bars(c,'comparison',d['bars']['comparison'])
        num('training_steps','Training steps','训练步数');num('cutoff_bound','100-step tail bound','100步尾部界')
        c.para(t('The exact model is a teaching reference, not an input to training.','精确模型值用于对照，不参与训练。'))
    elif topic=='rewards-returns':
        c.heading('Before the per-step charge','收取每步费用之前');shared.draw_bars(c,'original',d['bars']['original'])
        c.heading('After charging one each step','每步收取1之后');shared.draw_bars(c,'shifted',d['bars']['shifted'])
        c.para(t('Variable episode lengths reverse the preference. Rewards stop at termination.','回合长度不同，偏好随之反转。奖励在终止时停止。'))
        c.heading('Shaping needs the endpoint','塑形还要看终点')
        c.para(t('Two steps; start potential 2; gamma 0.9. Change = -2 + 0.9² × end potential.','两步，起点势为2，gamma为0.9。变化量 = -2 + 0.9² × 终点势。'))
        num('zero_boundary','End potential 0 / change','终点势0 / 变化');num('nonzero_boundary','End potential 5 / change','终点势5 / 变化')
        c.heading('Cutoff is not termination','截断不等于终止')
        num('bootstrapped','[0] + bootstrap 4','[0] + 自举4');num('unbootstrapped','[0] without bootstrap','[0]不自举')
    elif topic=='policies-values':
        c.para(t('Each nonterminal visit: choose each action with probability 1/2. Gamma 0.9.','每次到访非终止状态，各以1/2选两动作。gamma为0.9。'))
        base.matrix(c,'values',d['grids']['values'])
        c.para(t('v averages the two q values. Terminal values are all zero.','v是两个q的平均；终止状态的值都为零。'))
        c.heading('Keep terminal occupancy','保留终止状态的占据');shared.draw_bars(c,'occupancy',d['bars']['occupancy'])
        c.para(t('Start at entry. Terminal self-loops continue with zero rewards. Mass sums to 1.','从入口开始，终止后以零奖励自循环。质量之和为1。'))
        c.heading('Two different randomizations','两种不同的随机化');shared.draw_bars(c,'mixtures',d['bars']['mixtures'])
        c.para(t('Once at start: choose exit/exit or advance/spin, then keep that whole rule.','开始时选离开/离开或前进/旋转，之后始终采用那条完整规则。'))
    elif topic=='policy-evaluation':
        c.para(t('Fixed advance/spin rule. Gamma 0.9; start with zero values.','固定前进/旋转规则；gamma为0.9，从零价值开始。'))
        for key,en,cn in [('synchronous','Synchronous','同步'),('in-place','Entry-first in-place','入口优先的原地扫描')]:
            c.heading(en,cn);c.chart(key,d['plots'][key]);num(key,'Sweeps at stop','停止时扫描数')
        c.para(t('Same axes. -9 means 1e-9. Error uses the exact linear-system solution.','两图标尺相同；-9表示1e-9。实际误差对照线性方程精确解。'))
        c.para(t('The current residual certifies each stored value. Fewer sweeps here is not a universal speed claim.','当前残差为每组存储值给出证书。本例扫描少不代表普遍更快。'))
    elif topic=='policy-iteration':
        c.para(t('Action pairs: [entry, room]. 0 = exit; 1 = advance or spin. Gamma 0.9.','动作对：[入口, 房间]。0为离开，1为前进或旋转。gamma为0.9。'))
        base.flow(c,'policies',d['flows']['policies'])
        c.para(t('Each rule is evaluated fully before improvement. Exact ties keep the incumbent.','每条规则先完整评估再改进；精确同分保留当前动作。'))
        c.heading('A separate near-tie case','另一个近同分例子')
        c.para(t('One state, two self-loop actions. Rewards 0 and 5e-7; start with action 0.','一状态，两动作都自循环。奖励0与5e-7，初始动作0。'))
        num('tolerance','Tie tolerance','同分容差');num('remaining_gap','Remaining value gap','剩余价值差');num('certificate','Residual certificate','残差证书')
        c.para(t('Small tolerated advantages can leave nonzero loss.','容许小优势不改进，会留下非零损失。'))
    else:
        c.para(t('Gamma 0.9. Begin with zero values; update all states together.','gamma为0.9；从零开始，同步更新。'))
        base.matrix(c,'early',d['grids']['early'])
        for i,actions in enumerate(d['early_actions'],1):c.para(t('Sweep ','扫描')+str(i)+': '+str(actions),'mono',f'data-early-actions="{i}"')
        c.para(t('Actions are extracted from each updated value. Sweeps 2 and 3 agree, but values differ.','动作从更新后的值提取。扫描2和3动作相同，价值却不同。'))
        num('early_residual','Sweep 3 residual','扫描3残差')
        c.heading('Change the discount','改变折扣');shared.draw_bars(c,'discount',d['bars']['discount'])
        c.para(t('Same toy model and initial values. Discount changes the objective as well as convergence.','相同模型与初始值；折扣改变目标，也改变收敛过程。'))
        c.heading('Certificates at gamma 0.9','gamma为0.9时的证书')
        num('value_bound','Value error bound','价值误差界');num('policy_bound','Greedy-policy loss bound','贪心策略损失界')
        c.para(t('These are sufficient bounds, not measured losses.','这些是充分上界，不是实测损失。'))
    return c.finish()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args();outputs={}
    for topic in TOPICS:
        d=compute(topic,args.production);folder=R/'public/examples/generative'/topic
        outputs[folder/'data.json']=json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
        for lang in ['en','zh']:
            for mobile in [False,True]:outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')]=render(topic,d,lang=='zh',mobile)
    for path,text in outputs.items():
        if path.exists() and path.read_text()!=text:raise ValueError('Preserve previous output: '+str(path))
    for path,text in outputs.items():
        if not path.exists():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('x') as f:f.write(text)
    print('Six computed figures, 24 bilingual responsive SVG variants.')


if __name__=='__main__':main()
