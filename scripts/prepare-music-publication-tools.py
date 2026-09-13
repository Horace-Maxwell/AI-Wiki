"""Create music publication tools once; never overwrite applied publishers."""
from pathlib import Path
import ast,re
R=Path(__file__).resolve().parents[1]
def write(path,s):
 with (R/path).open('x') as f:f.write(s)
def adapt(path):
 s=(R/path).read_text()
 for a,b in [('011m','011n'),('codecs-metrics','music'),('codecs_metrics','music'),('neural-audio-codecs','music-information-retrieval'),('speech-metrics','music-generation')]:s=s.replace(a,b)
 return s
def cls(path,name):
 s=(R/path).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,ast.ClassDef) and n.name==name);return ast.get_source_segment(s,n)
s=adapt('scripts/insert-codecs-metrics-figures.py');a=s.index('CAPTIONS=');b=s.index('\n\ndef sha',a)
s=s[:a]+'''CAPTIONS={'music-information-retrieval': ('Computed chroma, a returned DTW path, tempo ambiguity and relevant-rank precision show which musical differences a retrieval method ignores.', '实际色度、DTW返回路径、速度歧义与相关项精确率，展示检索方法忽略哪些音乐差异。'), 'music-generation': ('Causal attention, training loss, conditional token probabilities and a delay table connect a small symbolic model to explicit modeling assumptions.', '因果注意力、训练损失、条件token概率与延迟表，把小型符号模型和具体建模假设连起来。')}'''+s[b:]
write('scripts/insert-music-figures.py',s)
s=adapt('scripts/record-codecs-metrics-integrated-checkpoint.py').replace('the ten numeric','the eleven numeric').replace('Ran 10 tests','Ran 11 tests').replace('numericTests=10','numericTests=11').replace('totalTests=54','totalTests=55')
s=s.replace("'render-music-examples.py',","'render-music-examples.py','render-codecs-metrics-examples.py',")
write('scripts/record-music-integrated-checkpoint.py',s)
head=(R/'tests/test_neural_audio_codecs_ml_articles.py').read_text().split('class CodecTests')[0]
publication=cls('tests/test_neural_audio_codecs_ml_articles.py','PublicationChecks').replace('codecs-metrics','music')
examples=cls('scripts/check-music-drafts.py','ArticleExamples')
for topic,name,classname,formulas in [('music-information-retrieval','mir','MIRTests',8),('music-generation','generation','GenerationTests',10)]:
 count=len((R/f'editorial/pending-011/preflight-011n/{name}.py').read_text().splitlines())
 h=re.sub(r"TOPIC='neural-audio-codecs';FORMULAS=8;CODE_LINES=133;name='codec'",f'TOPIC={topic!r};FORMULAS={formulas};CODE_LINES={count};name={name!r}',head)
 algorithm=cls('editorial/pending-011/preflight-011n/test_prototypes.py',classname)
 algorithm=re.sub(r'\b'+name+r'\.', 'm.',algorithm)
 algorithm=algorithm.replace("ROOT/'mir.stdout.json'","FOLDER/'example.stdout.txt'")
 # The module replacement also affects filenames inside string literals; repair explicitly.
 algorithm=algorithm.replace("ROOT/'m.stdout.json'","FOLDER/'example.stdout.txt'")
 assert 'stdout.json' not in algorithm
 write(f'tests/test_{topic.replace("-","_")}_ml_articles.py',h+algorithm+'\n\n'+examples+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n")
write('tests/test_music_figure_bindings_ml_articles.py','''"""Eleven music figure checks execute actual production MDX without fallback."""
class ProductionMusicFigureChecks(__import__('test_music_figures').MusicFigureChecks):
    production=True
''')
s=adapt('scripts/publish-codecs-metrics-011m.py');a=s.index('METHODS=');b=s.index('\ndef sha',a)
s=s[:a]+'''METHODS={'music-information-retrieval':'Single AI author checked scoped FMP definitions and fixed libfmp code: pitch-class power pooling, subsequence DTW, novelty conventions, periodicity and AP. Eight paired equations, four explained exercises; actual synthetic-audio pipeline, independent path oracle, duration collapse and octave/tempo ambiguity. No music-corpus benchmark.', 'music-generation':'Single AI author checked specified Music Transformer v3 and MusicGen v3 sections and fixed AudioCraft pattern code. Ten paired equations and four explained exercises; all 143 derivatives of an original conditional symbolic model, causal shift, 300 training steps, finite delayed codebook tail and independence counterexample. No audio model or listening evaluation.'}
CHECKS={'music-information-retrieval':[{'en':'Verified actual shift10/path3..8, twelve independent small path oracles, zero-cost duration collapse, finite FFT octave difference,16Hz pulse120/60BPM ambiguity andAP5/6/None policies. Integer pitch bounds reviewed.','zh':'核验实际移调10/路径3..8、12独立小路径对照、零成本时长坍缩、有限FFT八度差、16Hz脉冲120/60BPM歧义及AP5/6/None政策；复核整数音高边界。'}], 'music-generation':[{'en':'Verified all143 central-difference gradients, causal shifted inputs, conditional probabilities,300-step same-pattern NLL,6-second symbolic event lists,4-frame/3-codebook six-step layout and0.5 impossible mass under marginal independence.','zh':'核验全部143中央差分梯度、因果移位输入、条件概率、300步同模式NLL、6秒符号事件、4帧3码本的6步延迟表及边缘独立下.5不可能质量。'}]}
'''+s[b:]
s=s.replace("evidence['totalTests']==54","evidence['totalTests']==55").replace('assert len(rows)==10','assert len(rows)==12').replace("acceptance['formalTests']==58","acceptance['formalTests']==59").replace('two topics and ten','two topics and twelve')
s=s.replace('passed10 numeric/encoding','passed11 numeric/encoding').replace('Mobile heading clipping and bar spacing corrected with originals preserved.','Condition-prefix labeling corrected against actual shifted-input code with original figures preserved.').replace('本组10项数值','本组11项数值').replace('手机标题越界与条形间距修正均保留原图。','条件前缀标注按真实移位输入修正并保留原图。')
s=s.replace("'render-music-examples.py',","'render-music-examples.py','render-codecs-metrics-examples.py',")
write('scripts/publish-music-011n.py',s)
s=adapt('scripts/validate-codecs-metrics-stage.py').replace('testsRun==58','testsRun==59').replace("'formalTests':58","'formalTests':59").replace(';58 tests',';59 tests')
s=s.replace("'render-music-examples.py',","'render-music-examples.py','render-codecs-metrics-examples.py',")
write('scripts/validate-music-stage.py',s)
print('Created music insertion, integration, 59 formal checks, publisher and stage validation tools.')
