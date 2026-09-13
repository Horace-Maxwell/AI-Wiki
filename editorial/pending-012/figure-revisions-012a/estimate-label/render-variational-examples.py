"""Compute 012a illustrations from actual paired MDX. Never silently overwrite figures."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('shared',R/'scripts/render-codecs-metrics-examples.py');shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
audio=shared.audio;BLUE,TEAL,ORANGE=shared.BLUE,shared.TEAL,shared.ORANGE
bi,plot,series,bars=shared.bi,shared.plot,shared.series,shared.bars
TOPICS=('pixelcnn','variational-autoencoders','elbo','reparameterization')

def grid(a,en,zh):
    a=np.asarray(a)
    return dict(values=a.tolist(),rows=list(range(a.shape[0])),columns=list(range(a.shape[1])),flip=False,signed=False,xlabel=bi('Column index / zero based','列索引 / 从0开始'),ylabel=bi(en,zh))

def normal(x,mean,variance):
    return np.exp(-.5*(np.asarray(x)-mean)**2/variance)/np.sqrt(2*np.pi*variance)

def compute(topic,production=False):
    if topic not in TOPICS:raise ValueError('Unknown topic')
    def path(l):return R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-012/drafts-012a/{topic}/{l}.mdx')
    blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ('en','zh')]
    if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('Exact complete bilingual program required')
    code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
    d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},plots={},grids={},bars={},scope='Original bounded teaching calculations, not natural-image benchmarks or upstream replication.')
    r=d['result'];n=d['numbers'];p=d['plots'];g=d['grids'];b=d['bars']
    if topic=='pixelcnn':
        params,history=m.fit();causal=np.zeros((5,5));causal[:4]=1;causal[4,0]=1
        reachable=np.zeros((5,5))
        for row,col in m.receptive(8):reachable[row,col]=1
        g['mask-a']=grid(m.MASK_A,'Mask A / row index','A掩码 / 行索引');g['mask-b']=grid(m.MASK_B,'Mask B / row index','B掩码 / 行索引')
        g['causal']=grid(causal,'Past of (4,1) / row index','(4,1)的过去 / 行索引');g['reachable']=grid(reachable,'Reachable, depth 8 / row index','8层可达 / 行索引')
        p['loss']=plot(range(0,401,100),[series('nll',history,'Model cross-entropy','模型交叉熵'),series('entropy',[r['target_entropy_nats']]*5,'Target entropy','目标熵',ORANGE)],[0,400,2.6,4.3],bi('Training update / every 100 steps','训练步 / 每100步取点'),bi('Nats per six-pixel image','每六像素图nat'))
        p['joint']=plot(range(64),[series('target',m.target_density(),'Target distribution','目标分布'),series('model',m.density(params),'Trained model','训练模型',TEAL)],[0,63,0,.3],bi('Binary state index / 000000 to 111111','二进制状态编号 / 000000至111111'),bi('Joint probability / all 64 states','联合概率 / 全64状态'))
        n.update(mass=r['mass'],missing=int(causal.sum()-reachable.sum()),nll=history[-1],bpp=r['bits_per_pixel'][-1])
    elif topic=='variational-autoencoders':
        params=m.INITIAL.copy();trace=[]
        for step in range(1201):
            if step%100==0:trace.append(dict(step=step,**m.analytic(params)))
            if step<1200:params-=.01*m.objective(params)[1]
        d['trace']=trace;x=np.linspace(-2,3,101);a=m.analytic(params,[1.]);mu=params[2]+params[3];v=np.exp(params[4]+params[5])
        p['loss']=plot([t['step'] for t in trace],[series('elbo',[t['negative_elbo'] for t in trace],'Exact negative ELBO','精确负ELBO'),series('nll',[t['marginal_nll'] for t in trace],'True marginal NLL','真实边缘NLL',ORANGE)],[0,1200,1.5,3.6],bi('Full-batch update / every 100 steps','全批更新 / 每100步取点'),bi('Nats per observation','每观测nat'))
        p['posterior']=plot(x,[series('prior',normal(x,0,1),'Prior N(0,1)','先验N(0,1)',ORANGE),series('posterior',normal(x,a['posterior_mean'][0],a['posterior_variance']),'True posterior','真实后验'),series('q',normal(x,mu,v),'Encoder q','编码器q',TEAL)],[-2,3,0,1.1],bi('Latent z / observation x=1','潜变量z / 观测x=1'),bi('Probability density / trained model','概率密度 / 已训练模型'))
        b['parts']=bars([bi('Reconstruction NLL','重建NLL'),bi('Prior KL','先验KL')],[r['analytic']['reconstruction_nll'],r['analytic']['kl_prior']],[0,1],bi('Additive terms / nats per observation','相加的两项 / 每观测nat'),[BLUE,TEAL])
        b['estimates']=bars([bi('Exact negative ELBO','精确负ELBO'),bi('True marginal NLL','真实边缘NLL'),bi('One MC estimate','一次MC估计')],[r['analytic']['negative_elbo'],r['analytic']['marginal_nll'],r['fixed_seed_mc_negative_elbo']],[0,1.8],bi('Nats per observation / common final model','每观测nat / 同一最终模型'),[BLUE,TEAL,ORANGE])
        n.update(gap=r['analytic']['posterior_kl'],posterior_variance=a['posterior_variance'])
    elif topic=='elbo':
        qs=np.linspace(.02,.98,49);d['q_cases']=[m.discrete([.1,.4],[q,1-q]) for q in qs]
        p['bound']=plot(qs,[series('elbo',[a['elbo'] for a in d['q_cases']],'Exact ELBO','精确ELBO'),series('evidence',[np.log(.5)]*len(qs),'Log evidence','对数证据',ORANGE)],[.02,.98,-2.3,-.5],bi('q(z=0) / posterior value is 0.2','q(z=0) / 后验取值0.2'),bi('Natural log / fixed joint masses (0.1,0.4)','自然对数 / 固定联合质量(0.1,0.4)'))
        b['samples']=bars([bi('Draw z=0','抽到z=0'),bi('Draw z=1','抽到z=1'),bi('Expected ELBO','期望ELBO'),bi('Log evidence','对数证据')],[*r['loose']['single_sample_terms'],r['loose']['elbo'],r['loose']['log_evidence']],[-1.8,0],bi('Natural log / q=(0.5,0.5)','自然对数 / q=(0.5,0.5)'),[BLUE,ORANGE,TEAL,BLUE])
        means=np.linspace(-.6,2.2,57);d['gaussian_cases']=[m.gaussian(mean=float(x),variance=.2) for x in means]
        p['gap']=plot(means,[series('difference',[a['log_evidence']-a['elbo'] for a in d['gaussian_cases']],'Log evidence minus ELBO','对数证据减ELBO'),series('kl',[a['gap'] for a in d['gaussian_cases']],'Posterior KL','后验KL',ORANGE)],[-.6,2.2,0,5],bi('Gaussian q mean / variance fixed at 0.2','高斯q的均值 / 方差固定0.2'),bi('Gap / nats, x=1 and noise variance=0.25','差距 / nat，x=1、噪声方差0.25'))
        n.update(loose_gap=r['loose']['gap'],tight_gap=r['tight']['gap'],restricted_gap=r['restricted']['gap'])
        d['impossible']=r['impossible']
    else:
        mus=np.linspace(-2,2,41);d['moment_cases']=[m.exact(mu=float(x),rho=0,target=0) for x in mus]
        for i,key in enumerate(['mean','log-scale']):
            p[key]=plot(mus,[series('path',[a['path_variance'][i] for a in d['moment_cases']],'Pathwise','路径法'),series('score',[a['score_variance'][i] for a in d['moment_cases']],'Raw score','原始得分',ORANGE),series('baseline',[a['mean_baseline_score_variance'][i] for a in d['moment_cases']],'Fixed mean baseline','固定均值基线',TEAL)],[-2,2,0,90 if i==0 else 360],bi('Mean offset delta / sigma=1, target=0','均值偏差delta / sigma=1、目标0'),bi('Variance of '+('mu' if i==0 else 'rho')+' gradient','对'+('mu' if i==0 else 'rho')+'梯度的方差'))
        a=r['discrete'];b['discrete']=bars([bi('True derivative','真实导数'),bi('Naive path derivative','朴素路径导数'),bi('Score expectation','得分期望'),bi('Fixed baseline','固定基线'),bi('Same-batch mean baseline','同批均值基线')],[a['true_derivative_p'],a['naive_path_derivative_almost_everywhere'],a['score_expectation'],a['fixed_baseline_expectation'],a['same_batch_mean_baseline_expectation']],[0,1.1],bi('d E[b] / d p, Bernoulli p=0.3','对p求期望导数，Bernoulli p=0.3'),[BLUE,ORANGE,TEAL,TEAL,ORANGE])
        n.update(gradient_mu=r['exact']['gradient'][0],gradient_rho=r['exact']['gradient'][1])
    return audio.drawing.drawing.clean(d)

def render(topic,d,zh,mobile):
    titles={'pixelcnn':('Which pixels are visible?','究竟能看见哪些像素'), 'variational-autoencoders':('Three losses to separate','分清三个损失值'),'elbo':('A bound, not every sample','下界不约束每次采样'),'reparameterization':('Different gradient noise','不同方法的梯度噪声')}
    c=audio.AudioFigure(360 if mobile else 640,titles[topic][zh],zh)
    c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的概率教学计算，坐标和单位明确；不代表图像基准。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Probability teaching calculations from the article program, with explicit axes and units; not an image benchmark.')
    def para(en,cn):c.para(c.choose(en,cn))
    def chart(k):c.chart(k,d['plots'][k])
    def matrix(k):c.grid(k,d['grids'][k])
    def bar(k):shared.draw_bars(c,k,d['bars'][k])
    def number(k,en,cn):c.number(d,k,en,cn)
    if topic=='pixelcnn':
        para('A binary model, not RGB. Blue means an allowed connection; the center differs between A and B.','二值模型，不是RGB。蓝格表示允许连接，A与B的中心不同。')
        c.heading('Block the first-layer target','首层排除当前目标');matrix('mask-a');matrix('mask-b')
        c.heading('Past does not mean reachable','已经生成，不等于可达');matrix('causal');matrix('reachable')
        para('Target (4,1), zero-based coordinates. The past contains (3,4), but eight 3x3 layers cannot reach it. No downward return path can fill this gap.','目标(4,1)，坐标从0开始。过去包含(3,4)，但8层3x3掩码仍不可达；没有向下返回的路径来补齐。')
        number('missing','Past cells still unseen','仍不可见的过去格数')
        c.heading('Fit all 64 binary images','拟合全部64种二值图');chart('loss');chart('joint')
        number('mass','Joint mass sum','联合质量和');number('nll','Final nats / image','最终nat / 每图');number('bpp','Final bits / pixel','最终bits / 每像素')
        para('Exact synthetic weights; lines join discrete state IDs. No held-out images, gates, dual stacks or PixelCNN++ implementation.','使用精确合成权重；连线连接离散状态编号。无留出图像，没有实现门控、双栈或PixelCNN++。')
    elif topic=='variational-autoencoders':
        para('Six scalar observations and six parameters. Two quadrature nodes give the exact quadratic expectation here, not random SGVB.','六个标量观测、六个参数。双节点积分对当前二次项精确，不是随机SGVB。')
        c.heading('Bound and likelihood evolve','下界与似然一起变化');chart('loss')
        para('Each point uses its own current model. The two curves get close; equality is not assumed.','每个点使用当步模型。两条曲线逐渐接近，不假设已经相等。')
        c.heading('A posterior for observation 1','观测1对应的后验');chart('posterior');number('posterior_variance','True posterior variance','真实后验方差');number('gap','Mean posterior KL / final','最终平均后验KL')
        para('Blue and green nearly overlap. Prior and posterior have different roles; zero prior KL is not the training goal by itself.','蓝绿曲线接近重合。先验与后验的角色不同，单独让先验KL归零不是训练目标。')
        c.heading('Add the two exact terms','相加得到精确目标');bar('parts')
        c.heading('One draw can cross the bound','一次估计可以越过严格界');bar('estimates')
        para('MC: seed 12, 32 samples per observation. A sampled negative ELBO can fall below true NLL; only the exact expectation is an upper bound.','MC使用种子12、每观测32次抽样。采样负ELBO可以低于真实NLL；严格上界是精确期望。')
    elif topic=='elbo':
        para('Fix joint masses at (0.1,0.4). Change q while the model and log evidence stay fixed.','联合质量固定为(0.1,0.4)。只改变q，模型与对数证据不变。')
        c.heading('Tight at the true posterior','真实后验处取等');chart('bound')
        number('loose_gap','Gap / uniform q','均匀q的差距');number('tight_gap','Gap / posterior q','后验q的差距');number('restricted_gap','Gap / q=(1,0)','q=(1,0)的差距')
        c.heading('Two possible single draws','一次抽样的两个可能值');bar('samples')
        para('All bars share a negative-to-zero scale. Draw z=1 gives log(0.8), above log evidence log(0.5). Its expectation still obeys the bound.','条形共享负值至0的标尺。抽到z=1得到log(0.8)，高于对数证据log(0.5)，但期望仍满足界。')
        c.heading('Compute the gap two ways','两条路径计算同一差距');chart('gap')
        para('The curves coincide: independently calculated evidence minus ELBO equals Gaussian posterior KL. Minimum at mean 0.8.','两线重合：独立计算的证据减ELBO等于高斯后验KL。均值0.8时最小。')
        para('Impossible support: ELBO = -infinity, KL = +infinity. No finite bar or fake zero is assigned. Zero evidence makes the posterior undefined.','不可能支持：ELBO为负无穷，KL为正无穷。不画有限条形，也不补零。证据为0时后验无定义。')
    else:
        para('Exact Gaussian quadratic moments. These curves fix sigma=1 and target=0, while the horizontal axis varies the mean offset.','高斯二次函数的精确矩。曲线固定sigma=1、目标0，横轴改变均值偏差。')
        c.heading('Noise in the mean gradient','均值梯度的噪声');chart('mean')
        c.heading('Noise in the scale gradient','尺度梯度的噪声');chart('log-scale')
        para('Fixed baseline = exact mean loss, held constant in the score estimator. The comparison is specific to this function, not a universal variance ranking.','固定基线取精确平均损失，在得分估计中当常数。这个方差比较只针对当前函数，不是通用排名。')
        c.heading('Return to the article example','回到正文参数');number('gradient_mu','True gradient / mu','真实梯度 / mu');number('gradient_rho','True gradient / rho','真实梯度 / rho')
        para('Here mu=0.7, rho=-0.3 and target=-0.2. rho is log standard deviation, not log variance.','此处mu=0.7、rho=-0.3、目标-0.2。rho为对数标准差，不是对数方差。')
        c.heading('A discrete threshold fails','离散阈值让路径法失效');bar('discrete')
        para('Bars are expectations, not one observed gradient. Same-batch baseline uses N=2 and halves the true derivative; a fixed baseline does not. Derivatives are with respect to p, not its logit.','条形是期望，不是一次观测梯度。同批基线使用N=2，将真导数缩成一半；固定基线不会。这里对p求导，不是对logit。')
    para('Computed from the complete bilingual article program; see the text for derivations and exercises.','由完整双语正文程序计算；推导与习题见正文。')
    return c.finish()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
    for topic in TOPICS:
        d=compute(topic,args.production);folder=R/'public/examples/generative'/topic;folder.mkdir(parents=True,exist_ok=True)
        path=folder/'data.json'
        if path.exists():
            old=json.loads(path.read_text())
            if not audio.drawing.drawing.equivalent(d,old):raise ValueError('Preserve prior numeric snapshot')
            d=old
        else:
            with path.open('x') as f:json.dump(d,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
        for lang in ['en','zh']:
            for mobile in [False,True]:
                path=folder/(lang+('-mobile' if mobile else '')+'.svg');svg=render(topic,d,lang=='zh',mobile)
                if path.exists():
                    if path.read_text()!=svg:raise ValueError('Archive the old SVG before replacing it')
                else:
                    with path.open('x') as f:f.write(svg)
        print(topic+': four SVG variants')
if __name__=='__main__':main()
