"""Compute 011h figures from exact bilingual MDX; no model inference.

Numeric data is immutable; redraws require renewed figure checks. --production
requires actual published files, never a draft fallback.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('audio_drawing',ROOT/'scripts/render-audio-foundations-examples.py')
audio=importlib.util.module_from_spec(spec);spec.loader.exec_module(audio)
BLUE,TEAL,ORANGE=audio.BLUE,audio.TEAL,audio.ORANGE
bi,series,plot=audio.bi,audio.series,audio.plot
TOPICS=('speech-recognition','hmm-speech','ctc','rnnt','whisper')
def grid(a,xen,xzh,yen,yzh,signed=False):
 a=np.array(a);return dict(values=a.tolist(),rows=list(range(a.shape[0])),columns=list(range(a.shape[1])),flip=False,signed=signed,xlabel=bi(xen,xzh),ylabel=bi(yen,yzh))
def compute(topic,production=False):
 def path(l):return ROOT/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-011/drafts-011h/{topic}/{l}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ('en','zh')]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('Exact bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),metrics={},numbers={},plots={},grids={},scope='Bounded synthetic text, states, logits and supplied diagnostics; no real speech recognition or model benchmark.')
 r=d['result'];v=d['metrics'];n=d['numbers'];p=d['plots'];g=d['grids']
 if topic=='speech-recognition':
  for system in ['A','B']:
   for kind in ['micro','macro']:v[system+':'+kind]=r[system][kind+'_error_rate']
  n.update(above_one=r['above_one']['micro_error_rate'],empty_insertions=r['empty']['empty_reference_insertions'],empty_micro=r['empty']['micro_error_rate'],empty_macro=r['empty']['macro_error_rate'],negation=r['semantic_counterexample']['micro_error_rate'])
 elif topic=='hmm-speech':
  g['posterior']=grid(np.array(r['inference']['posterior']).T,'Frame index t','帧索引 t','State s','状态 s')
  p['training']=plot(range(5),[series('log_likelihood',r['training_log_likelihood'],'Training log density','训练log密度')],[0,4,-6,.6],bi('EM update','EM更新次数'),bi('Log likelihood','对数似然'))
  dur=r['duration'];p['duration']=plot(dur['lengths'],[series('duration',dur['probabilities'],'p(stay) = 0.6','停留概率0.6',TEAL)],[1,6,0,.45],bi('Duration / frames','时长 / 帧'),bi('Probability mass','概率质量'))
  n.update(paths=len(r['enumeration']['paths']),log_total=r['inference']['log_likelihood'],log_best=r['inference']['viterbi_log_joint'],mean_duration=dur['mean'],tail=dur['tail_after_six'])
 elif topic=='ctc':
  prob=np.array(r['probabilities']);v['aa']=prob[0,1]*prob[1,1];v['a_blank']=prob[0,1]*prob[1,0];v['blank_a']=prob[0,0]*prob[1,1]
  v['empty']=r['enumeration']['best_path_probability'];v['a_total']=float(np.exp(r['inference']['log_probability']))
  g['posterior']=grid(r['inference']['posterior'],'Class: 0 blank, 1 a, 2 b','类别：0 blank，1 a，2 b','Frame t','帧 t')
  p['loss']=plot(range(7),[series('loss',r['training_losses'],'Target a','目标a')],[0,6,0,1],bi('Logit update','logit更新次数'),bi('Negative log probability','负对数概率'))
  n.update(minimum=r['repeated']['too_short']['minimum_frames'],repeated_mass=float(np.exp(r['repeated']['minimal']['log_probability'])))
 elif topic=='rnnt':
  g['blank']=grid(r['inference']['blank_posterior'],'Emitted labels u','已发标签数 u','Consumed positions t','已消耗声学位置 t')
  g['label']=grid(r['inference']['label_posterior'],'Emitted labels u','已发标签数 u','Consumed positions t','已消耗声学位置 t')
  for i,a in enumerate(r['enumeration']['alignments']):v['path:'+str(i)]=float(np.exp(a['log_probability']))
  p['loss']=plot(range(6),[series('loss',r['training_losses'],'Supplied f and g','给定f与g')],[0,5,0,3.5],bi('Vector update','向量更新次数'),bi('Negative log probability','负对数概率'))
  n.update(total=r['inference']['probability'],blank_sum=np.sum(r['inference']['blank_posterior']),label_sum=np.sum(r['inference']['label_posterior']),visits=np.sum(r['inference']['state_visits']),uniform=r['uniform']['inference']['probability'],single=r['longer_than_input']['inference']['probability'])
 else:
  p['normalized']=plot(range(4),[series('feature',r['normalized_first_band'],'Affine feature','仿射后特征')],[0,3,-1.6,1.6],bi('Power example index','功率例子索引'),bi('Normalized log-Mel','归一化log-Mel'))
  cases=[dict(name='silent',values=(-2,.9,3)),dict(name='boundary',values=(-1,.9,1)),dict(name='confident',values=(-.2,.9,3))]
  d['decisions']=[dict(name=c['name'],avg_logprob=c['values'][0],no_speech_prob=c['values'][1],compression_ratio=c['values'][2],**m.decision(*c['values'],temperature=.8)) for c in cases]
  g['decisions']=grid([[int(c[k]) for k in ['retry','skip','reset_prompt']] for c in d['decisions']],'0 retry, 1 skip, 2 reset','0重试，1跳过，2重置','Case: 0 silent, 1 boundary, 2 confident','情况：0静音，1等号，2高置信')
  n.update(silence=r['silence_first_band'][0],samples=r['geometry']['window_samples'],mel_frames=r['geometry']['mel_frames'],encoder_frames=r['geometry']['encoder_frames'],tick=r['geometry']['timestamp_seconds'])
 return audio.drawing.drawing.clean(d)

class SpeechFigure(audio.AudioFigure):
 def __init__(self,w,title,zh):
  super().__init__(w,title,zh)
  self.parts[1]=self.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的合成数据计算；没有运行语音识别模型。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Synthetic computations from the article program; no speech-recognition model was run.')

def render(topic,d,zh,mobile):
 titles={'speech-recognition':('Which error matters?','哪个错误影响结果？'),'hmm-speech':('States and hidden timing','状态与隐藏时长'),'ctc':('Paths are not labels','路径不等于标签串'),'rnnt':('Two axes, one final blank','两条轴，一个末空白'),'whisper':('Inspect the boundaries','检查边界条件')}
 c=SpeechFigure(360 if mobile else 640,titles[topic][zh],zh);t=c.choose;r=d['result'];v=d['metrics'];n=lambda k,en,cn:c.number(d,k,en,cn)
 def chart(k):c.chart(k,d['plots'][k])
 if topic=='speech-recognition':
  c.para(t('Two invented utterances: 10 words and 1 word. A errors: [0, 1]; B: [2, 0].','两句虚构转写：10词与1词。A错误数[0,1]，B为[2,0]。'))
  c.heading('The ranking reverses','排名会反转')
  for kind,en,cn in [('micro','Micro','按词聚合'),('macro','Macro','逐句平均')]:
   for system,color in [('A',BLUE),('B',ORANGE)]:c.metric(system+' / '+t(en,cn),v[system+':'+kind],.5,system+':'+kind,color)
  c.para(t('Same 0–0.5 scale. Lower is better here. Nonempty references in both cases.','同一0—0.5标尺，此处越低越好。两句参考都非空。'))
  c.heading('Empty is not perfect','空参考不等于完美')
  n('empty_insertions','Words inserted into empty reference','空参考误插词数');n('empty_micro','Pooled error rate','汇总错误率');n('empty_macro','Nonempty-only mean','仅非空句均值')
  c.para(t('Two invented words against empty, then a correct yes. Empty-reference WER is undefined; its insertions remain in the pooled numerator.','空参考误插两词，再加正确的yes。空参考逐句WER未定义，但插入仍进入聚合分子。'))
  c.heading('One deleted word','只删了一个词');c.para('do not enter → do enter','mono');n('negation','Word error rate','词错误率');n('above_one','go → go now please / WER','go扩成三个词 / WER')
  c.para(t('Losing not reverses the instruction. WER does not weight consequences, and insertions can make it exceed 1.','丢掉not反转指令。WER不衡量后果，插入还可使它超过1。'))
 elif topic=='hmm-speech':
  c.para(t('Six scalar frames; three Gaussian states. Every accepted path visits all states and pays the final exit.','六帧标量、三Gaussian状态。接受路径访问所有状态，并支付最终退出。'))
  c.grid('posterior',d['grids']['posterior']);c.para(t('Each column sums to 1; color is posterior state mass, not emission density.','每列和为1；颜色是状态后验质量，不是发射密度。'))
  n('paths','Legal segmentations','合法分段数');n('log_total','Total log likelihood','总log似然');n('log_best','Best-path log density','最佳路径log密度')
  c.para('Viterbi: 0, 0, 1, 1, 2, 2','mono');chart('training')
  c.para(t('Positive log density is allowed. Rising training likelihood is not test accuracy.','log密度可以为正；训练似然上升不等于测试准确率改善。'))
  c.heading('A geometric duration','几何时长');chart('duration');n('mean_duration','Mean / frames','均值 / 帧');n('tail','Mass after frame 6','超过6帧的尾质量')
 elif topic=='ctc':
  c.para(t('Both frames: blank 0.4, a 0.35, b 0.25. Blank is shown as _.','两帧都是blank 0.4、a 0.35、b 0.25。用_表示blank。'))
  c.heading('Sum paths with the same output','同一输出的路径要相加')
  for key,label in [('aa','a a'),('a_blank','a _'),('blank_a','_ a')]:c.metric(label,v[key],.5,key,TEAL)
  for key,en,cn,color in [('a_total','Output a total','输出a的总质量',BLUE),('empty','Greedy _ _ → empty','greedy _ _ → 空串',ORANGE)]:c.metric(t(en,cn),v[key],.5,key,color)
  c.para(t('Shared probability scale 0–0.5. Merge adjacent repetitions first; only then remove blank.','共同概率标尺0—0.5。先合并相邻重复，再删除blank。'))
  c.heading('Given the target a','已知目标为a');c.grid('posterior',d['grids']['posterior']);c.para(t('Each row sums to 1. Class b cannot occur on a path for this target.','每行和为1；这个目标的路径不可能包含b。'));chart('loss')
  c.heading('Repeated target aa','重复目标aa');n('minimum','Minimum frames','最低帧数');n('repeated_mass','Uniform two-class, 3-frame mass','两类均匀、3帧的质量')
  c.para(t('Only a _ a works at 3 frames. Two frames are infeasible, not zero loss.','3帧只有a _ a合法。两帧不可行，不是零损失。'))
 elif topic=='rnnt':
  c.para(t('T = 2 positions; target aa. Label: (t,u) → (t,u+1). Blank: (t,u) → (t+1,u). Final step must be blank.','T=2个位置，目标aa。标签：(t,u)→(t,u+1)；blank：(t,u)→(t+1,u)。末步必须blank。'))
  c.heading('Target-conditioned edge mass','目标条件下的边质量');c.para(t('Blank edges','blank边'));c.grid('blank',d['grids']['blank']);c.para(t('Label edges','标签边'));c.grid('label',d['grids']['label'])
  c.para(t('Each grid uses its own displayed color scale. Dead final-row blank edges have mass 0 before all labels are emitted.','各网格使用自己标出的色阶。最后声学行在标签未发完时，blank边质量为0。'))
  n('blank_sum','Blank posterior sum','blank后验和');n('label_sum','Label posterior sum','标签后验和');n('visits','Total visits','访问量总和')
  c.heading('Three alignments','三条对齐')
  for i in range(3):c.metric(t('Path ','路径 ')+str(i),v['path:'+str(i)],.05,'path:'+str(i))
  c.para(t('Path probabilities on scale 0–0.05; not posterior edge probabilities.','路径概率标尺0—0.05；不是上面的边后验。'));n('total','Sum of path probabilities','路径概率之和');n('uniform','Uniform 3-class result','三类均匀结果');n('single','1 position, aaa, 2 classes','1位置、aaa、2类')
  chart('loss');c.para(t('Only supplied f/g vectors are updated. No encoder, predictor or beam decoder is trained.','只更新给定f/g向量，没有训练编码器、预测器或beam解码器。'))
 else:
  c.para(t('Supplied Mel power; no STFT or audio inference. Four powers: 1e-12, 1e-4, 1, 100.','给定Mel功率，未做STFT或音频推理。四项功率：1e-12、1e-4、1、100。'));chart('normalized');n('silence','All-zero input becomes','全零输入得到')
  c.para(t('Absolute floor 1e-10; peak-minus-8 floor in log10; then (log + 4) / 4. This is not a hard [-1, 1] clamp.','绝对地板1e-10，log10域峰值下8地板，再做(log+4)/4；不是硬裁剪到[-1,1]。'))
  c.heading('Time geometry','时间几何');n('samples','Samples in 30 seconds','30秒样本数');n('mel_frames','Mel frames / hop 160','Mel帧数 / 步长160');n('encoder_frames','Encoder positions / stride 2','编码器位置 / 步长2');n('tick','Timestamp spacing / seconds','时间戳格距 / 秒')
  c.para(t('16 kHz input. A 20 ms grid does not bound actual alignment error.','输入16kHz。20ms网格不限制真实对齐误差。'))
  c.heading('Retry, skip, reset','重试、跳过、重置');c.grid('decisions',d['grids']['decisions'])
  c.para(t('All: no-speech 0.9, temperature 0.8. Rows (log probability, compression): (-2,3), (-1,1), (-0.2,3).','统一no-speech=0.9、温度0.8。各行(log概率,压缩比)：(-2,3)、(-1,1)、(-0.2,3)。'))
  c.para(t('Reset is a conditional outcome if this attempt is selected and the segment retained; it is not executed merely because retry is true.','重置列表示本次尝试被选中且片段被保留时的结果；不是重试为真就立即执行重置。'))
  c.para(t('At exactly -1, skip is true but retry false. Skipped segments never reach the later reset. Values are supplied diagnostics; ending retries does not prove a transcript correct.','恰在-1时跳过但不重试；跳过片段不会执行后续重置。这些是供给的诊断值，重试结束不证明转写正确。'))
 c.para(t('Synthetic teaching data. Full assumptions and exercises are in the article.','合成教学数据；完整假设与练习见正文。'))
 return c.finish()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
 for topic in TOPICS:
  d=compute(topic,args.production);folder=ROOT/'public/examples/audio'/topic;folder.mkdir(parents=True,exist_ok=True);p=folder/'data.json'
  if p.exists():
   if not audio.drawing.drawing.equivalent(d,json.loads(p.read_text())):raise ValueError('Preserve changed numerical evidence before regeneration')
  else:
   with p.open('x') as out:json.dump(d,out,indent=2,ensure_ascii=False,allow_nan=False);out.write('\n')
  for lang in ['en','zh']:
   for mobile in [False,True]:(folder/(lang+('-mobile' if mobile else '')+'.svg')).write_text(render(topic,d,lang=='zh',mobile))
  print(topic+': four computed SVGs')
if __name__=='__main__':main()
