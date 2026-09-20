"""012f original teaching figures, computed only from current paired MDX."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('shared',R/'scripts/render-codecs-metrics-examples.py');shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
audio=shared.audio
BLUE,TEAL,ORANGE=shared.BLUE,shared.TEAL,shared.ORANGE
bi,plot,series,bars=shared.bi,shared.plot,shared.series,shared.bars
TOPICS=('clip','multimodal-fusion','vision-language-models','text-to-image','image-editing-models','controlnet')
def compute(topic,production=False):
    if topic not in TOPICS:raise ValueError('Unknown topic')
    def path(lang):return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-012/drafts-012f/{topic}/{lang}.mdx')
    blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ('en','zh')]
    if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical paired program required')
    code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
    d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},plots={},bars={},grids={},scope='Original finite synthetic calculations from actual MDX, not pretrained image/language models or natural-image benchmarks.')
    r,p,b,n=d['result'],d['plots'],d['bars'],d['numbers']
    if topic=='clip':
        p['training']=plot(range(0,801,100),[series('loss',np.log10(r['training_loss']),'Symmetric pair loss','对称配对损失')],[0,800,-4,1],bi('Gradient update / step size 0.08','梯度更新 / 步长0.08'),bi('log10(loss) / natural-log objective','log10(损失) / 原目标用自然对数'))
        p['candidates']=plot([1,2,3],[series(str(s),r['candidate_probabilities'][str(s)],f'Scale {s}',f'尺度{s}',color) for s,color in [(2,BLUE),(20,ORANGE)]],[1,3,0,1],bi('Candidate index / similarities 1,0.8,0','候选编号 / 相似度1、0.8、0'),bi('Candidate probability','候选概率'))
        n.update(scale=r['logit_scale'],duplicates=r['duplicate_pair_loss'],heldout=r['heldout_pair_accuracy'])
    elif topic=='multimodal-fusion':
        b['interaction']=bars([bi('Linear concatenation','线性拼接'),bi('Product feature','乘积特征'),bi('Missing second modality','缺少第二模态'),bi('Reversed pairing','配对反转')],[r['concat_mse'],r['tensor_mse'],r['missing_b_mse'],r['reversed_pair_mse']],[0,4],bi('Mean squared error / balanced signs','均方误差 / 平衡符号'),[ORANGE,TEAL,BLUE,ORANGE])
        b['covariance']=bars([bi('First sensor alone','单独第一传感器'),bi('Naive weights: actual','朴素权重：实际'),bi('Covariance-aware optimum','考虑协方差的最优值')],[1.,r['naive_actual_variance'],r['true_fused_variance']],[0,1.2],bi('Actual error variance / squared units','实际误差方差 / 平方单位'),[BLUE,ORANGE,TEAL])
        n.update(naive_claim=r['independence_assumed_variance'],first_weight=r['precision_weights'][0])
    elif topic=='vision-language-models':
        p['attention']=plot([0,1],[series(str(i),r['attention_weights'][i],en,zh,color) for i,en,zh,color in [(0,'Ask left','询问左边',BLUE),(1,'Ask right','询问右边',ORANGE)]],[0,1,0,1],bi('Object position / 0=left,1=right','物体位置 / 0左、1右'),bi('Attention weight','注意力权重'))
        b['grounding']=bars([bi('Correct queried object','查询正确物体'),bi('Query the opposite object','查询相反物体'),bi('Mean-pool information bound','均值池化信息上界')],[r['token_accuracy'],r['opposite_object_accuracy'],r['mean_pool_information_bound']],[0,1],bi('Per-attribute accuracy / bound labeled','每属性准确率 / 上界单独注明'),[TEAL,ORANGE,BLUE])
        n.update(loss=r['training_loss'][-1],blind_loss=r['blind_loss'])
    elif topic=='text-to-image':
        d['grids']['images']=dict(values=r['images'],rows=4,columns=4)
        p['budget']=plot([1,2,4,8],[series('success',[r['perfect_orientation_reranker'][str(k)] for k in [1,2,4,8]],'Perfect orientation checker','完美方向检查器')],[1,8,0,1],bi('Independent candidate count','独立候选数量'),bi('Requested orientation probability','所需方向的概率'))
        b['validity']=bars([bi('Exact conditional sampling','精确条件采样'),bi('Independent pixel marginals','独立像素边缘')],[sum(r['horizontal_sequence_probabilities']),r['independent_valid_mass']],[0,1],bi('Mass on four horizontal images','四张水平图片的概率质量'),[TEAL,ORANGE])
        n.update(conditional_nll=r['conditional_nll'],unconditional_nll=r['unconditional_nll'])
    elif topic=='image-editing-models':
        values=[0,.01,.1,1,10];keys=['0','0.01','0.1','1','10'];x=np.log10(1+np.array(values))
        p['guide']=plot(x,[series('mean',[r['noise_variances'][k]['mean'] for k in keys],'Edited mean','编辑后均值'),series('prior',[.5]*5,'Prior mean','先验均值',TEAL),series('guide',[1.5]*5,'Fixed guide','固定引导',ORANGE)],[0,1.1,0,1.6],bi('log10(1+noise variance)','log10(1+噪声方差)'),bi('Position / scalar teaching model','位置 / 标量教学模型'))
        p['solver']=plot([0,3,6,9],[series('variance',np.log10([r['em_errors'][str(k)] for k in [1,8,64,512]]),'Variance error','方差误差',ORANGE)],[0,9,-4,0],bi('log2(Euler steps) / 0,3,6,9','log2(Euler步数) / 0、3、6、9'),bi('log10(absolute variance error)','log10(方差绝对误差)'))
        n.update(change=r['noise_variances']['1']['expected_squared_change'],kl=r['noise_variances']['1']['kl_to_prior'])
    else:
        p['training']=plot(range(0,3001,500),[series('loss',np.log10(r['training_half_mse']),'Controlled block','控制块')],[0,3000,-13,0],bi('Gradient update / step size 0.1','梯度更新 / 步长0.1'),bi('log10(half mean squared error)','log10(半均方误差)'))
        g=r['first_gradients'][0];b['initial-gradient']=bars([bi('Condition projection','条件投影'),bi('Copied block','副本块'),bi('Output projection','输出投影')],[g[k] for k in ['condition','copy','output']],[0,.15],bi('Initial parameter-gradient norm','初始参数梯度范数'),[BLUE,TEAL,ORANGE])
        n.update(next_condition=r['first_gradients'][1]['condition'],cancel_loss=r['balanced_control_only_loss'],cancel_gradient=r['balanced_control_only_gradient'],zero_hint_change=r['zero_condition_branch_change'])
    return audio.drawing.drawing.clean(d)

PANELS={
'clip':(('Match, then interpret','先匹配，再解释'),('Nine trained parameters on eight synthetic pairs. Held-out angles test the same geometric construction.','八组合成配对，九个学习参数。留出角度检验同一种几何构造。'),[('plot','training','A pair of linear towers','一对线性塔'),('plot','candidates','Scale changes confidence','尺度改变置信度')],[('scale','Learned logit scale','学习后的logit尺度'),('duplicates','Identical pairs: loss','完全相同配对：损失'),('heldout','Held-out pair accuracy','留出配对准确率')],('Duplicate pairs retain loss log(2). Candidate probabilities are relative to the supplied list, not calibrated truth probabilities.','重复配对仍有log(2)损失。候选概率相对于给定列表，不是校准的真实性概率。')),
'multimodal-fusion':(('More inputs can hurt','更多输入也可能更差'),('The target is the product of two independent signs. Compare a linear readout, an explicit interaction and broken inputs.','目标是两个独立符号的乘积。比较线性读出、显式交互与受损输入。'),[('bar','interaction','The relationship matters','关系本身很重要'),('bar','covariance','Correlated sensor errors','相关的传感器误差')],[('naive_claim','Naive reported variance','朴素方法报告的方差'),('first_weight','Optimal first-sensor weight','第一传感器的最优权重')],('Covariance is [[1,0.8],[0.8,4]]. Naive weights predict 0.8 variance but actually give 1.056. Nonlinear networks after concatenation are not covered by the linear failure.','协方差为[[1,0.8],[0.8,4]]。朴素权重预测方差0.8，实际为1.056。线性失败不代表拼接后接非线性网络也失败。')),
'vision-language-models':(('Keep the object binding','保留物体与位置的绑定'),('Two objects, two attributes and a left/right question. Train four bridge weights; positional pooling and binary token heads stay fixed.','两个物体、两种属性、左右问题。只训练四个桥接权重，位置池化与二元token头固定。'),[('plot','attention','Ask about a different side','询问不同的一侧'),('bar','grounding','Accuracy or information bound','准确率与信息上界')],[('loss','Final token loss','最终token损失'),('blind_loss','No visual features: loss','没有视觉特征：损失')],('The 0.75 bar is an enumerated upper bound after unordered mean pooling, not a trained model score. This example is not an LLM or Q-Former.','0.75条形是无序均值池化后枚举得到的上界，不是训练成绩。本例不是LLM或Q-Former。')),
'text-to-image':(('Pixels need dependence','像素需要彼此依赖'),('Eight original 4x4 binary images form the entire support. Blue means 1, white means 0; prompts are three labels, not natural language.','八张原创4×4二值图片构成全部支持集。蓝色为1，白色为0；提示为三个标签，不是自然语言。'),[('images','images','The complete image support','全部可能图片'),('bar','validity','Correct marginals are not enough','边缘正确还不够'),('plot','budget','A separate selection budget','另有候选择优预算')],[('conditional_nll','Conditional NLL / natural log','条件NLL / 自然对数'),('unconditional_nll','Unconditional NLL / natural log','无条件NLL / 自然对数')],('Each horizontal row has conditional probability 0.25. Best-of-K orientation success is 1-2^(-K) only for independent candidates and a perfect checker.','每条横行条件概率0.25。只有独立候选和完美检查器时，K候选方向成功率才为1-2^(-K)。')),
'image-editing-models':(('A guide is not a prior draw','引导不是先验样本'),('Gaussian prior: mean 0.5, variance 0.25; fixed guide 1.5. More perturbation trades preservation for movement toward this synthetic prior.','高斯先验均值0.5、方差0.25，固定引导1.5。更多扰动在保留与接近这个合成先验之间作取舍。'),[('plot','guide','Noise reduces guide influence','噪声减弱引导的影响'),('plot','solver','Exact score, finite-step error','精确score仍有有限步误差')],[('change','Noise variance 1: squared change','噪声方差1：平方变化'),('kl','Noise variance 1: KL to prior','噪声方差1：到先验的KL')],('Noise variances 0,0.01,0.1,1,10 use log10(1+s) horizontally. At zero noise the output is a point mass and KL is infinite. KL is not a human realism score.','噪声方差0、0.01、0.1、1、10以log10(1+s)表示横轴。零噪声输出为点质量，KL无限。KL不是人类真实感评分。')),
'controlnet':(('Watch the gradient gate','观察梯度怎样开门'),('Sixteen trained parameters in a two-channel block. The main target adds 0.3x+0.6c to a frozen base.','双通道块有16个训练参数。主目标在冻结底座上增加0.3x+0.6c。'),[('plot','training','Fit the finite control task','拟合有限控制任务'),('bar','initial-gradient','First-step gradients','首步梯度')],[('next_condition','Next step: condition-gradient norm','下一步：条件梯度范数'),('cancel_loss','Pure-condition target: loss','纯条件目标：损失'),('cancel_gradient','Pure-condition target: gradient norm','纯条件目标：梯度范数'),('zero_hint_change','Trained zero hint: max base change','训练后零提示：相对底座最大变化')],('Balanced independent conditions can cancel the full-batch initial gradient despite positive loss. Zeroing a hint does not disable a trained residual branch.','独立平衡条件可能使整批初始梯度抵消，即使损失为正。清零提示不等于禁用训练后的残差分支。'))}

def draw_images(c,record):
    values=np.asarray(record['values']);cols=2 if c.w==360 else 4;cell=18.;size=4*cell;gap=(c.w-40-cols*size)/(cols-1);top=c.y
    for k,im in enumerate(values):
        left=20+(k%cols)*(size+gap);y=top+(k//cols)*(size+40)
        label=('H' if k<4 else 'V')+str(k%4+1);c.text(left,y,label,'small')
        for i in range(4):
            for j in range(4):
                value=int(im[i,j]);color=BLUE if value else '#ffffff'
                c.parts.append(f'<rect x="{left+j*cell}" y="{y+10+i*cell}" width="{cell}" height="{cell}" fill="{color}" stroke="#b8c9df" stroke-width="0.6" data-image="{k}" data-row="{i}" data-column="{j}" data-value="{value}"/>')
    c.y=top+((len(values)+cols-1)//cols)*(size+40)
    c.para(c.choose('H1-H4: horizontal rows; V1-V4: vertical columns.','H1—H4：横行；V1—V4：纵列。'))

def render(topic,d,zh,mobile):
    title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
    c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的原创合成计算；不是自然图像或语言模型基准。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Original synthetic computations from the article program; not natural-image or language-model benchmarks.')
    c.para(intro[zh])
    for kind,key,en,cn in panels:
        c.heading(en,cn)
        if kind=='plot':c.chart(key,d['plots'][key])
        elif kind=='bar':shared.draw_bars(c,key,d['bars'][key])
        else:draw_images(c,d['grids'][key])
    for key,en,cn in numbers:c.number(d,key,en,cn)
    c.para(ending[zh]);return c.finish()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');a=parser.parse_args()
    for t in TOPICS:
        d=compute(t,a.production);folder=R/'public/examples/generative'/t;folder.mkdir(parents=True,exist_ok=True)
        outputs={folder/'data.json':json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'}
        for lang in ('en','zh'):
            for mobile in (False,True):outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')]=render(t,d,lang=='zh',mobile)
        for path,value in outputs.items():
            if path.exists():
                if path.read_text()!=value:raise ValueError(f'Preserve prior output before replacement: {path}')
            else:
                with path.open('x') as f:f.write(value)
        print(t+': four computed SVG variants')
if __name__=='__main__':main()
