"""Render original 011k calculations from exact bilingual MDX programs."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('audio_drawing',R/'scripts/render-audio-foundations-examples.py');audio=importlib.util.module_from_spec(spec);spec.loader.exec_module(audio)
BLUE,TEAL,ORANGE=audio.BLUE,audio.TEAL,audio.ORANGE
bi,plot,series=audio.bi,audio.plot,audio.series
TOPICS=('speech-enhancement','source-separation')
def grid(values,columns,xen,xzh,yen,yzh,signed=False):
 a=np.asarray(values);return dict(values=a.tolist(),rows=list(range(len(a))),columns=columns,flip=False,signed=signed,xlabel=bi(xen,xzh),ylabel=bi(yen,yzh))
def compute(topic,production=False):
 def path(lang):return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-011/drafts-011k/{topic}/{lang}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ('en','zh')]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('Exact bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},metrics={},plots={},grids={},scope='Original synthetic signals and small fitted model; no speech corpus or generalization measurement.')
 r=d['result'];n=d['numbers'];v=d['metrics'];p=d['plots'];g=d['grids']
 if topic=='speech-enhancement':
  v.update({f'gain:{key}':value for key,value in r['three_gains'].items()});v['before']=r['before']['mse'];v['stale']=r['stale_calibration']['mse'];v.update({f'mse:{key}':value['score']['mse'] for key,value in r['methods'].items()})
  p['wave']=plot(range(64,96),[series('target',r['waveform']['speech'],'Target tone','目标纯音'),series('mixture',r['waveform']['mixture'],'Noisy mixture','带噪混合',ORANGE),series('enhanced',r['methods']['magnitude']['values'],'Magnitude subtraction','幅度相减',TEAL)],[64,95,-1,1],bi('Sample index / displayed excerpt','样本索引 / 显示片段'),bi('Amplitude / synthetic signal','幅度 / 合成信号'))
  p['risk']=plot([q['gain'] for q in r['risk']],[series('risk',[q['risk'] for q in r['risk']],'Expected squared error','期望平方误差')],[0,1,0,1],bi('Scalar gain','标量增益'),bi('Risk / powers both 1','风险 / 两种功率均为1'))
  n.update(raw_gain=r['cancellation']['raw_band_gain'],clipped_gain=r['cancellation']['clipped'],wrong_output=r['cancellation']['clipped_estimate'],calibration_frames=r['calibration_frames'])
 else:
  history=r['training']['history'];p['loss']=plot(np.arange(len(history))*20,[series('loss',history,'Same-mixture training MSE','同混合物训练MSE')],[0,200,0,.07],bi('Gradient steps','梯度更新步数'),bi('Waveform mean squared error','波形均方误差'))
  p['wave']=plot(range(32),[series('reference',r['waveform']['sources'][0],'Reference source 0','参考声源0'),series('output',r['waveform']['estimates'][0],'Output track 0','输出轨道0',TEAL)],[0,31,-.7,.7],bi('Sample index / first 32 of 128','样本索引 / 128点中的前32点'),bi('Amplitude / synthetic tones','幅度 / 合成纯音'))
  g['learned']=grid(r['masks_at_tones'],[8,40],'Fourier bin','傅里叶频点','Output track','输出轨道')
  q=r['phase_counterexample'];g['oracle']=grid(np.array([q['amplitude'],q['power'],q['phase']]).T,[0,1,2],'0 amplitude; 1 power; 2 PSM','0幅度；1功率；2 PSM','Reference source','参考声源',True)
  v.update(whole=r['temporal_swap']['whole_clip_mse'],block0=r['temporal_swap']['independent_block_mse'][0],block1=r['temporal_swap']['independent_block_mse'][1])
  n.update(initial=r['training']['first'],final=r['training']['last'],sum_error=r['mixture_residual'],mixture=q['mixture'])
 return audio.drawing.drawing.clean(d)

def render(topic,d,zh,mobile):
 titles={'speech-enhancement':('What the gain removes','增益减掉了什么'),'source-separation':('One mixture, two outputs','一个混合物，两条输出')}
 c=audio.AudioFigure(360 if mobile else 640,titles[topic][zh],zh);t=c.choose;v=d['metrics']
 def n(k,en,cn):c.number(d,k,en,cn)
 if topic=='speech-enhancement':
  c.para(t('Observed magnitude 3, noise magnitude 2 and power 4. All bars are amplitude gains, on a 0–1 scale.','观测幅度3，噪声幅度2、功率4。条形均为幅度增益，标尺0—1。'))
  for k,en,cn,color in [('magnitude','Magnitude subtraction','幅度相减',BLUE),('power','Power subtraction','功率相减',TEAL),('wiener','Plug-in Wiener','代入Wiener',ORANGE)]:c.metric(t(en,cn),v['gain:'+k],1,'gain:'+k,color)
  c.heading('Which gain minimizes risk?','哪个增益使风险最小？');c.chart('risk',d['plots']['risk']);c.para(t('Independent zero-mean components, both powers 1. Optimal gain 0.5; risk 0.5. Line segments join the five evaluated gains.','独立零均值分量，两种功率均为1；最优增益0.5、风险0.5。连线连接五个已计算增益。'))
  c.heading('Reconstructed samples','重建后的样本');c.chart('wave',d['plots']['wave']);n('calibration_frames','Complete noise frames','完整噪声校准帧')
  c.para(t('512 synthetic samples at an illustrative 8 kHz. Three gains use the same noise profile and floor 0.02. MSE scale below: 0–0.1.','示例8kHz下512个合成样本；三方法用同一噪声估计和0.02增益下限。下方MSE标尺0—0.1。'))
  for k,en,cn,color in [('before','Before processing','处理前',ORANGE),('mse:magnitude','Magnitude subtraction','幅度相减',BLUE),('mse:power','Power subtraction','功率相减',TEAL),('mse:wiener','Plug-in Wiener','代入Wiener',BLUE),('stale','Changed noise, old profile','噪声改变，沿用旧估计',ORANGE)]:c.metric(t(en,cn),v[k],.1,k,color)
  c.heading('Cancellation defeats clipping','裁剪修复不了相干抵消');n('raw_gain','Raw band energy-ratio gain','原始频带能量比增益');n('clipped_gain','Gain clipped to one','裁到1的增益');n('wrong_output','Clipped output coefficient','裁剪后的输出系数')
  c.para(t('Target 1 plus noise -1.5 gives mixture -0.5. Clipping cannot restore the target sign. These tones are not a speech benchmark.','目标1加噪声-1.5得到混合-0.5；裁剪恢复不了目标符号。这些纯音不是语音基准。'))
 else:
  c.para(t('A two-output, four-feature mask model fits one 128-sample mixture of two tones. No held-out audio or unseen-speaker test.','双输出、四特征掩码模型拟合一个128点双纯音混合物，没有留出音频或未见说话人测试。'))
  c.chart('loss',d['plots']['loss']);n('initial','Initial waveform MSE','初始波形MSE');n('final','Final same-mixture MSE','最终同混合物MSE')
  c.heading('Masks and reconstructed samples','掩码与重建样本');c.grid('learned',d['grids']['learned']);c.para(t('Columns sum to 1. Frequency bins 8 and 40 contain the two tones.','每列和为1；频点8与40对应两个纯音。'));c.chart('wave',d['plots']['wave']);n('sum_error','Max output-sum error','输出总和最大误差')
  c.heading('Short scores hide a track swap','短块评分藏起了中途换轨')
  for k,en,cn,color in [('whole','One whole-clip assignment','一个整段指派',ORANGE),('block0','First block independently','第一块独立指派',BLUE),('block1','Second block independently','第二块独立指派',TEAL)]:c.metric(t(en,cn),v[k],1,k,color)
  c.para(t('Waveform MSE, scale 0–1. Two four-sample blocks swap identities; block-wise zero does not prove a continuous speaker track.','波形MSE标尺0—1；两个四样本块交换身份，逐块为零不证明说话人轨道连续。'))
  c.heading('Three oracle mask definitions','三种理想掩码定义');c.grid('oracle',d['grids']['oracle']);n('mixture','Mixture coefficient','混合系数')
  c.para(t('Sources 1 and -1.5. PSM values -2 and 3 recover this real example; a negative mask flips phase. Zero-mixture cancellation cannot be undone by a finite mask.','声源1与-1.5；PSM为-2和3，可恢复此实数例子，负掩码会翻转相位。混合为零的抵消不能由有限掩码逆转。'))
 c.para(t('Computed teaching data; complete assumptions, code and exercises are in the article.','教学数据实际计算；完整假设、程序和练习见正文。'));return c.finish()

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
 for topic in TOPICS:
  d=compute(topic,args.production);folder=R/'public/examples/audio'/topic;folder.mkdir(parents=True,exist_ok=True);p=folder/'data.json'
  if p.exists():
   if not audio.drawing.drawing.equivalent(d,json.loads(p.read_text())):raise ValueError('Preserve prior numerical evidence')
  else:
   with p.open('x') as out:json.dump(d,out,indent=2,ensure_ascii=False,allow_nan=False);out.write('\n')
  for lang in ['en','zh']:
   for mobile in [False,True]:(folder/(lang+('-mobile' if mobile else '')+'.svg')).write_text(render(topic,d,lang=='zh',mobile))
  print(topic+': four computed SVGs')
if __name__=='__main__':main()
