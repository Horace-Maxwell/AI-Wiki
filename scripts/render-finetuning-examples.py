"""Compute 013d adaptation figures from complete identical bilingual programs."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('training_figures',R/'scripts/render-training-data-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared=base.audio,base.shared
bi,plot,series,bars=base.bi,base.plot,base.series,base.bars
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('instruction-tuning','supervised-finetuning','lora','qlora','adapters','prompt-tuning')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(lang):return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-013/drafts-013d/{topic}/{lang}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ['en','zh']]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},plots={},bars={},grids={},scope='Original bit tasks, bigram losses and small adaptation models; no pretrained language model or hardware benchmark.')
 r,n,p,b=d['result'],d['numbers'],d['plots'],d['bars']
 if topic=='instruction-tuning':
  keys=['train_accuracy','new_template_accuracy','unknown_word_accuracy','unseen_task_accuracy','no_instruction_accuracy']
  labels=[bi('Training tasks','训练任务'),bi('Known-word templates','已知词新模板'),bi('Unknown task words','陌生任务词'),bi('Unseen XOR task','未见XOR任务'),bi('No instruction','没有指令')]
  b['accuracy']=bars(labels,[r[k] for k in keys],[0,1],bi('Exact finite-set accuracy / not an LLM','有限集合准确率 / 不是LLM'))
  p['loss']=plot([v['step'] for v in r['trace']],[series('loss',[v['loss'] for v in r['trace']],'Training cross-entropy','训练交叉熵')],[0,1200,0,.75],bi('Full-batch gradient updates','全批梯度更新'),bi('Mean loss / eight authored records','平均损失 / 八条原创记录'))
  n.update(training_rows=r['training_rows'],coefficients=len(r['weights']),final_loss=r['trace'][-1]['loss'])
 elif topic=='supervised-finetuning':
  b['token_weights']=bars([bi('Short response / total','短回答 / 总权重'),bi('Long response / total','长回答 / 总权重')],[sum(r['token']['weights'][:4]),sum(r['token']['weights'][4:])],[0,1],bi('Token-average objective','词元平均目标'))
  b['sequence_weights']=bars([bi('Short response / total','短回答 / 总权重'),bi('Long response / total','长回答 / 总权重')],[sum(r['sequence']['weights'][:4]),sum(r['sequence']['weights'][4:])],[0,1],bi('Equal-example objective','样本同权目标'))
  b['eos']=bars([bi('Token average','词元平均'),bi('Example average','样本平均')],[r[k]['eos_after_y'] for k in ['token','sequence']],[0,1],bi('Learned probability of EOS after Y','学到的Y之后EOS概率'),[BLUE,TEAL])
  n.update(supervised=r['response_tokens'],token_loss=r['token']['final_loss'],sequence_loss=r['sequence']['final_loss'])
 elif topic=='lora':
  rows=r['runs'];labels=[bi('Rank '+str(v['rank']),'秩'+str(v['rank'])) for v in rows]
  b['loss']=bars(labels,[v['final_loss'] for v in rows],[0,.2],bi('Final squared loss / identity design','最终平方损失 / 单位设计'))
  b['parameters']=bars(labels,[v['trainable'] for v in rows],[0,24],bi('Trainable scalars / dense matrix has 16','可训练标量 / 稠密矩阵有16'))
  p['training']=plot([v['step'] for v in rows[0]['trace']],[series('rank'+str(row['rank']),[v['loss'] for v in row['trace']],'Rank '+str(row['rank']),'秩'+str(row['rank']),c) for row,c in zip(rows,[BLUE,TEAL,ORANGE])],[0,2000,0,.7],bi('Full-batch updates / alpha divided by r=1','全批更新 / alpha除以r=1'),bi('Squared loss / known SVD optimum','平方损失 / SVD最优值已知'))
  n.update(rank1_oracle=rows[0]['oracle_loss'],rank2_oracle=rows[1]['oracle_loss'],zero_both=r['zero_both_loss'])
 elif topic=='qlora':
  b['bits']=bars([bi('One-level scale','一级尺度'),bi('Quantized scales','再量化尺度')],[r['theoretical_bits'][k] for k in ['single','double']],[0,5],bi('Ideal bits per weight / b=64 and g=256','理想每权重位数 / b64、g256'),[BLUE,TEAL])
  p['training']=plot([v['step'] for v in r['trace']],[series('loss',[v['loss'] for v in r['trace']],'Rank-two training','秩二训练')],[0,2000,0,.08],bi('Factor updates / packed base frozen','因子更新 / 打包基座冻结'),bi('Squared loss / float64 teaching model','平方损失 / float64教学模型'))
  b['rmse']=bars([bi('NF4 reconstruction','NF4重建'),bi('With scale proxy','加尺度代理')],[r['quantization_rmse'],r['proxy_weight_rmse']],[0,.08],bi('Weight RMSE / proxy is not FP8','权重RMSE / 代理不是FP8'))
  n.update(packed_bytes=r['packed_bytes'],scales=r['scale_count'],final_loss=r['final_loss'],oracle=r['rank2_oracle_loss'])
 elif topic=='adapters':
  p['training']=plot([v['step'] for v in r['trace']],[series('loss',[v['loss'] for v in r['trace']],'Tanh adapter','tanh适配器')],[0,2500,0,.3],bi('Full-batch updates / nine grid points','全批更新 / 九网格点'),bi('Mean squared loss / normalization 1/(2N)','平方损失 / 归一化1/(2N)'))
  b['baseline']=bars([bi('Best affine / train','最佳仿射 / 训练'),bi('Adapter / train','适配器 / 训练'),bi('Adapter / 49-point grid','适配器 / 49点网格')],[r['affine_training_loss'],r['trace'][-1]['loss'],r['grid_loss']],[0,.006],bi('Squared loss / same output target','平方损失 / 相同目标函数'))
  n.update(nonaffinity=r['nonaffinity'],toy_parameters=r['trainable'],large_module=r['large_module_parameters'])
 else:
  p['kl']=plot([v['step'] for v in r['trace']],[series('kl',[v['kl'] for v in r['trace']],'KL from teacher','相对教师的KL')],[0,1800,0,.003],bi('Prompt updates / twelve input vectors','提示更新 / 十二输入向量'),bi('Mean KL / synthetic soft targets','平均KL / 合成软目标'))
  b['parameters']=bars([bi('Prompt / trainable','提示 / 可训练'),bi('Attention + classifier','注意力与分类器')],[r['trainable'],r['frozen_parameters']],[0,36],bi('Scalars / latter 33 stay frozen','标量数 / 后者33个保持冻结'),[BLUE,TEAL])
  n.update(initial_gradient=r['gradient_norm'],final_kl=r['trace'][-1]['kl'],first_target=r['first_target'][0],first_prediction=r['first_prediction'][0])
 return audio.drawing.drawing.clean(d)
PANELS={
'instruction-tuning':(('Which task was learned?','究竟学会哪种任务？'),('Two bit operations share all four inputs. The classifier sees explicit first/second word features.','两个位操作共享四种输入；分类器显式使用first/second词特征。'),[('bar','accuracy','Name the held-out unit','说清留出的单位'),('plot','loss','Fit the eight records','拟合八条记录')],[('training_rows','Training examples','训练样本数'),('coefficients','Conditioned coefficients','带指令的系数数'),('final_loss','Final training loss','最终训练损失')],('New templates retain known keywords. Four-case XOR accuracy does not establish general language understanding.','新模板仍含已知关键词；四例XOR准确率不证明一般语言理解。')),
'supervised-finetuning':(('Who gets the loss?','损失分给了谁？'),('The two responses contain 2 and 4 supervised targets, including EOS. Their shared Y context gets different effective counts.','两回答分别含2和4个监督目标，含EOS；共同Y上下文的有效计数因此不同。'),[('bar','token_weights','Every token counts equally','每个词元同权'),('bar','sequence_weights','Every response counts equally','每条回答同权'),('bar','eos','The optimum shifts','最优概率随之改变')],[('supervised','Supervised targets / total','监督目标总数'),('token_loss','Final token-average loss','最终词元平均损失'),('sequence_loss','Final example-average loss','最终样本平均损失')],('The ideal EOS probabilities are 0.5 and 0.6. The final losses optimize different objectives and are not a quality ranking.','EOS理想概率为0.5与0.6；两种最终损失对应不同目标，不能当质量排名。')),
'lora':(('Rank limits the change','秩限制的是改动'),('A frozen 4x4 matrix needs a diagonal update with singular values 2, 1, 0.5, 0. The input design is the identity.','冻结4x4矩阵需要奇异值2、1、0.5、0的对角增量；输入设计为单位矩阵。'),[('bar','loss','A known residual error','已知的剩余误差'),('bar','parameters','Tiny ranks may not save','小例未必节省参数'),('plot','training','Actually train the factors','真正训练两个因子')],[('rank1_oracle','SVD oracle / rank 1','SVD参照 / 秩1'),('rank2_oracle','SVD oracle / rank 2','SVD参照 / 秩2'),('zero_both','Both factors zero / stuck loss','双因子置零 / 停滞损失')],('The rank 3 loss is numerical zero. SVD is an oracle for this squared-loss design, not for a general language model.','秩3损失为数值零；SVD只为本平方损失设计提供参照，不适用于一般语言模型。')),
'qlora':(('Codes stay; factors learn','编码固定，因子学习'),('36 weights use 18 code bytes plus 5 scales. Arithmetic is float64; scale compression is a uniform teaching proxy.','36权重用18编码字节加5尺度；计算为float64，尺度压缩为均匀教学代理。'),[('bar','bits','Scale storage also counts','尺度存储也要算'),('plot','training','Adapt the frozen base','适配冻结基座'),('bar','rmse','Scale compression has error','尺度压缩也有误差')],[('packed_bytes','Packed code bytes only','只计编码打包字节'),('scales','Additional block scales','额外块尺度数'),('final_loss','Final rank 2 regression loss','最终秩2回归损失'),('oracle','Rank 2 SVD oracle loss','秩2的SVD参照损失')],('The bit formula uses 64/256 blocks; the toy uses 8-weight blocks. Neither predicts peak GPU memory. No paging or FP8 kernel is implemented.','位数公式用64/256分块，小例用8权重块；都不预测GPU峰值内存，未实现分页或FP8内核。')),
'adapters':(('A nonlinear detour','一条非线性支路'),('One residual tanh bottleneck learns an authored target. Compare a best affine fit and an additional 49-point grid.','一个残差tanh瓶颈学习原创目标，对照最佳仿射拟合及另49点网格。'),[('plot','training','Learn the curved target','学习弯曲目标'),('bar','baseline','A simpler baseline falls short','更简单的基线仍有误差')],[('nonaffinity','Affine-identity residual norm','仿射恒等式残差范数'),('toy_parameters','Toy module parameters','小模块参数数'),('large_module','Module parameters / d=768 m=64','模块参数 / d768、m64')],('Near-zero losses remain labeled numerically. The 7-parameter toy is not a storage-saving demonstration; no BERT benchmark is run.','近零损失仍用数字标出；七参数小例不演示存储节省，也没运行BERT基准。')),
'prompt-tuning':(('Train the input vectors','训练输入向量'),('Two 3D prompt vectors learn soft targets through frozen attention. There is no pretrained language model.','两个三维提示向量经过冻结注意力学习软目标；没有预训练语言模型。'),[('plot','kl','Keep the backward path','保留反向路径'),('bar','parameters','Only the prompt changes','只更新提示')],[('initial_gradient','Initial prompt gradient norm','初始提示梯度范数'),('final_kl','Final mean KL','最终平均KL'),('first_target','First target / class 0 probability','首条目标 / 类0概率'),('first_prediction','First prediction / class 0 probability','首条预测 / 类0概率')],('Frozen weights still transmit derivatives. A small KL on this teacher-generated dataset is not evidence of natural-language transfer.','冻结权重仍传递导数；教师生成数据上的小KL，不是自然语言迁移证据。'))}
def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的小型适配实验；没有真实语言模型训练或硬件基准。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Small adaptation experiments from the article programs; no real language-model training or hardware benchmark.')
 c.para(intro[zh])
 for kind,key,en,cn in panels:
  c.heading(en,cn)
  if kind=='plot':c.chart(key,d['plots'][key])
  else:shared.draw_bars(c,key,d['bars'][key])
 for key,en,cn in numbers:c.number(d,key,en,cn)
 c.para(ending[zh]);return c.finish()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
 for topic in TOPICS:
  d=compute(topic,args.production);folder=R/'public/examples/generative'/topic;folder.mkdir(parents=True,exist_ok=True)
  outputs={folder/'data.json':json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'}
  for lang in ['en','zh']:
   for mobile in [False,True]:outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')]=render(topic,d,lang=='zh',mobile)
  for path,value in outputs.items():
   if path.exists():
    if path.read_text()!=value:raise ValueError('Preserve prior output: '+str(path))
   else:
    with path.open('x') as f:f.write(value)
  print(topic+': four computed SVG variants')
if __name__=='__main__':main()
