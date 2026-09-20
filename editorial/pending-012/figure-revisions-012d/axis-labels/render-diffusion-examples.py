"""Compute 012d figures from actual paired MDX programs; no prototype fallback."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('shared',R/'scripts/render-codecs-metrics-examples.py');shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
audio=shared.audio
BLUE,TEAL,ORANGE=shared.BLUE,shared.TEAL,shared.ORANGE
bi,plot,series,bars=shared.bi,shared.plot,shared.series,shared.bars
TOPICS=('ddpm','ddim','score-matching','score-sde')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(lang):return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-012/drafts-012d/{topic}/{lang}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ('en','zh')]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical paired program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},plots={},bars={},grids={},scope='Original Gaussian teaching computations from actual MDX; not image benchmarks.')
 out,n,p,b=d['result'],d['numbers'],d['plots'],d['bars']
 if topic=='ddpm':
  post=m.coefficients()[2];exact=m.reverse_parameters(m.optimal(),'exact-gaussian')[2]
  p['conditional-variance']=plot(range(1,25),[series('given-x0',post,'Given noisy x and clean x0','给定带噪x及干净x0',ORANGE),series('unknown-x0',exact,'Given noisy x only','只给定带噪x',BLUE)],[1,24,0,.27],bi('Forward index t / 24 levels','前向索引t / 24级'),bi('Conditional variance / squared units','条件方差 / 平方单位'))
  b['final-variance']=bars([bi('Target','目标'),bi('Posterior policy','后验方差策略'),bi('Beta; last step noiseless','Beta；末步无噪声'),bi('Exact Gaussian reference','精确高斯参考')],[.36]+[out['reverse'][k][1] for k in ['posterior','beta','exact-gaussian']],[0,.4],bi('Final variance / true terminal start','最终方差 / 真实终端起点'),[TEAL,ORANGE,BLUE,TEAL])
  p['training']=plot(range(0,1201,200),[series('mse',out['training_mse'],'Noise MSE','噪声MSE')],[0,1200,0,1.05],bi('Gradient update / rate 2','梯度更新 / 步长2'),bi('Population noise MSE','总体噪声MSE'))
  n.update(coefficient_error=out['coefficient_error'],terminal_kl=out['terminal_kl_to_standard'])
 elif topic=='ddim':
  steps=[1,4,16,64,256];x=np.log2(steps)
  p['step-variance']=plot(x,[series('eta0',[out['steps'][str(k)]['eta0'][1] for k in steps],'eta=0','eta=0'),series('eta1',[out['steps'][str(k)]['eta1'][1] for k in steps],'eta=1','eta=1',ORANGE),series('target',[.36]*5,'Target','目标',TEAL)],[0,8,0,.4],bi('log2(update count) / 0,2,4,6,8','log2(更新次数) / 0、2、4、6、8'),bi('Final variance / true terminal start','最终方差 / 真实终端起点'))
  a=m.alpha(1);vt=a*.36+1-a
  b['total-variance']=bars([bi('Conditional mean','条件均值'),bi('Conditional uncertainty','条件不确定性'),bi('Total data variance','数据总方差')],[a*.36**2/vt,.36*(1-a)/vt,.36],[0,.4],bi('One jump / variance decomposition','一步跳跃 / 方差分解'),[BLUE,ORANGE,TEAL])
  n.update(seed_difference=out['deterministic_seed_error'],output_variance=out['deterministic_output_variance'],standard_mean=out['standard_prior_16'][0])
 elif topic=='score-matching':
  x=np.linspace(-2.5,2.5,81);clean=m.score(x,out['parameters']);blur=m.score(x,out['blurred_optimum']);bound=float(max(abs(clean).max(),abs(blur).max())*1.1)
  p['scores']=plot(x,[series('original',clean,'Fit to original data','原始数据拟合'),series('blurred',blur,'Fit after sigma=0.4 noise','sigma=0.4带噪拟合',ORANGE)],[-2.5,2.5,-bound,bound],bi('Position x','位置x'),bi('Spatial score / inverse units','空间score / 单位的倒数'))
  a=np.linspace(-4,2,49)
  p['boundary']=plot(a,[series('explicit',a*a/6,'True discrepancy','真实差异',TEAL),series('naive',a*a/6+a,'Boundary omitted','省略边界项',ORANGE)],[-4,2,-2,5],bi('Slope a / uniform data on [0,1]','斜率a / [0,1]均匀数据'),bi('Objective / half squared score error','目标 / 半平方score误差'))
  n.update(dsm_gap=out['dsm_minus_implicit'][0],objective=out['objective'][-1],coefficient_error=out['coefficient_error'])
 else:
  steps=[8,32,128,512];x=np.log2(steps)
  p['ode-errors']=plot(x,[series('position',np.log10([out['convergence'][str(k)]['ode_max_error'] for k in steps]),'Position error','位置误差'),series('density',np.log10([out['convergence'][str(k)]['log_density_error'] for k in steps]),'Log-density error','对数密度误差',ORANGE)],[3,9,-11,-2],bi('log2(RK4 steps) / 3,5,7,9','log2(RK4步数) / 3、5、7、9'),bi('log10(max absolute error)','log10(最大绝对误差)'))
  b['variance']=bars([bi('Target continuous solution','目标连续解'),bi('SDE: 128 EM steps','SDE：128步EM'),bi('SDE: 512 EM steps','SDE：512步EM'),bi('Wrong ODE: noise deleted','错误ODE：直接删噪声')],[.36,out['convergence']['128']['sde_moments'][1],out['convergence']['512']['sde_moments'][1],out['wrong_noiseless_reverse_variance']],[0,.4],bi('Final variance / true terminal start','最终方差 / 真实终端起点'),[TEAL,BLUE,BLUE,ORANGE])
  n.update(terminal_mean=out['terminal'][0],terminal_variance=out['terminal'][1],flow_jacobian=out['exact_flow_jacobian'])
 return audio.drawing.drawing.clean(d)

def render(topic,d,zh,mobile):
 titles={'ddpm':('Mean is only half the story','均值之外，还要核对方差'),'ddim':('A shorter route has a cost','缩短路径，也有代价'),'score-matching':('Which density has this slope?','这个斜率属于哪个密度？'),'score-sde':('Two clocks, two drifts','两个时钟，两种漂移')}
 c=audio.AudioFigure(360 if mobile else 640,titles[topic][zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的原创高斯教学计算，不是图像基准。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Original Gaussian teaching calculations from the article program; not image benchmarks.')
 def para(en,cn):c.para(c.choose(en,cn))
 def chart(k):c.chart(k,d['plots'][k])
 def bar(k):shared.draw_bars(c,k,d['bars'][k])
 def number(k,en,cn):c.number(d,k,en,cn)
 if topic=='ddpm':
  para('24 steps; data mean 0.7, variance 0.36. Compare different conditioning before choosing reverse noise.','24步；数据均值0.7、方差0.36。先区分条件，再选择反向噪声。')
  c.heading('Known x0 removes uncertainty','知道x0会减少不确定性');chart('conditional-variance')
  para('At t=1, the x0-conditioned variance is zero. Given only the noisy observation, the unknown clean value still has uncertainty.','t=1时，给定x0的方差为零。只知道带噪观测时，未知干净值仍有不确定性。')
  c.heading('Same mean, different spread','均值相同，分散程度不同');bar('final-variance')
  para('All final means are 0.7 here. The exact reference includes noise at the last step; it is not Algorithm 2 display sampling.','这里最终均值均为0.7。精确参考在末步也加噪声，不是算法2的展示采样。')
  c.heading('The regression reaches its optimum','回归达到自身最优解');chart('training');number('coefficient_error','Max coefficient error','最大系数误差');number('terminal_kl','Terminal KL to standard normal','终端到标准正态的KL')
  para('Positive final MSE is conditional uncertainty. The bars use the true terminal distribution; the KL separately quantifies prior mismatch.','最终正MSE来自条件不确定性。条形图从真实终端出发；KL单独衡量先验不匹配。')
 elif topic=='ddim':
  para('An exact Gaussian denoiser with A(t)=exp(-5t). No learned network; true terminal initialization unless stated otherwise.','精确高斯去噪器，A(t)=exp(-5t)。没有学习网络；除特别注明外均从真实终端初始化。')
  c.heading('More steps recover more spread','更多步骤恢复更多方差');chart('step-variance')
  para('Horizontal values 0,2,4,6,8 mean 1,4,16,64,256 updates. Even 256 steps do not give the exact target variance.','横轴0、2、4、6、8对应1、4、16、64、256次更新。256步仍未精确达到目标方差。')
  c.heading('One jump keeps a conditional mean','一步只保留条件均值');bar('total-variance')
  para('The first two bars sum to 0.36. A conditional mean is not a draw from the full conditional distribution.','前两项相加为0.36。条件均值不是完整条件分布的一次抽样。')
  c.heading('Deterministic can still vary','确定性映射仍可产生变化');number('seed_difference','eta=0: transition-seed difference','eta=0：过渡种子差异');number('output_variance','16 steps: sample output variance','16步：样本输出方差');number('standard_mean','Standard prior: 16-step mean','标准先验：16步均值')
  para('Fix 8192 initial draws, seed 21. Changing transition noise has no effect at eta=0; changing the initial latent still changes the output.','固定8192个初始点，seed21。eta=0时改变过渡噪声没有影响；改变初始潜变量仍会改变输出。')
 elif topic=='score-matching':
  para('A three-parameter quartic energy fitted to a two-Gaussian mixture. Spatial derivatives remove the partition function.','三参数四次能量拟合双高斯混合。对空间求导消去配分函数。')
  c.heading('Noise changes the target density','噪声改变目标密度');chart('scores')
  para('Each curve is the fitted model score, not the exact mixture score. Positive noise learns the smoothed distribution.','每条曲线是拟合模型的score，不是真实混合分布score。正噪声下学习的是平滑分布。')
  c.heading('A boundary changes the optimum','边界会改变最优点');chart('boundary')
  para('The naive minimum is a=-3; the true discrepancy is minimized at zero. Subtract the boundary term a to recover a squared over 6.','朴素最小点为a=-3，真实差异在零处最小。减去边界项a，才恢复a平方除以6。')
  number('dsm_gap','DSM minus smoothed implicit loss','DSM减平滑隐式目标');number('objective','Original-data implicit objective','原始数据隐式目标');number('coefficient_error','Max coefficient error','最大系数误差')
  para('At sigma=0.4 the constant gap is 3.125. An implicit objective may be negative after a parameter-independent constant is dropped.','sigma=0.4时常数差为3.125。去掉参数无关常数后，隐式目标可以为负。')
 else:
  para('VP process: beta=2, T=2, target mean 0.7 and variance 0.36. The exact score separates solver error from learning error.','VP过程：beta=2、T=2，目标均值0.7、方差0.36。精确score用于单独观察求解误差。')
  c.heading('Refining the correct equation','细化正确方程的步长');chart('ode-errors')
  para('Horizontal values 3,5,7,9 mean 8,32,128,512 steps. A vertical value of -8 means error 1e-8. Errors use three fixed probes.','横轴3、5、7、9对应8、32、128、512步。纵轴-8表示误差1e-8。误差使用三个固定探针。')
  c.heading('Deleting noise is a different ODE','删噪声得到的是另一个ODE');bar('variance')
  para('The probability-flow drift uses half the score coefficient. The wrong bar retains the full reverse drift with 128 RK4 steps.','概率流漂移采用一半score系数。错误条形保留完整反向漂移，用128步RK4求解。')
  number('terminal_mean','True terminal mean','真实终端均值');number('terminal_variance','True terminal variance','真实终端方差');number('flow_jacobian','Exact terminal-to-data Jacobian','精确终端到数据的雅可比')
  para('The true terminal is not exactly N(0,1). These experiments start from that true Gaussian, not a substituted standard prior.','真实终端不恰好为N(0,1)。这些实验从真实高斯出发，没有换成标准先验。')
 para('All numbers come from the complete article program. See the text for assumptions and exercises.','全部数值来自完整正文程序；假设和习题见正文。')
 return c.finish()

def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--production', action='store_true'); args = parser.parse_args()
    for topic in TOPICS:
        d = compute(topic, args.production)
        folder = R/'public/examples/generative'/topic; folder.mkdir(parents=True, exist_ok=True)
        path = folder/'data.json'
        if path.exists():
            old = json.loads(path.read_text())
            if not audio.drawing.drawing.equivalent(d, old): raise ValueError('Archive prior numeric data before replacement')
            d = old
        else:
            with path.open('x') as out: json.dump(d, out, ensure_ascii=False, indent=2, allow_nan=False); out.write('\n')
        for lang in ('en', 'zh'):
            for mobile in (False, True):
                path = folder/(lang+('-mobile' if mobile else '')+'.svg'); svg = render(topic, d, lang=='zh', mobile)
                if path.exists():
                    if path.read_text() != svg: raise ValueError('Archive prior SVG before replacement')
                else:
                    with path.open('x') as out: out.write(svg)
        print(topic+': four computed SVG variants')


if __name__ == '__main__': main()
