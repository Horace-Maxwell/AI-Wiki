"""Create 011m-specific publication/check tools once; do not execute old publishers."""
from pathlib import Path
import ast,re
R=Path(__file__).resolve().parents[1]
def write(path,s):
    p=R/path
    with p.open('x') as out:out.write(s)
def adapt(source):
    s=(R/source).read_text().replace('011l','011m').replace('tts-vocoders','codecs-metrics').replace('test_tts_vocoder_figures','test_codecs_metrics_figures').replace('test_tts_vocoders_figure_bindings','test_codecs_metrics_figure_bindings')
    return s.replace("('text-to-speech','vocoder','wavenet','tacotron')","('neural-audio-codecs','speech-metrics')")
s=adapt('scripts/insert-tts-vocoders-figures.py');a=s.index('CAPTIONS=');b=s.index('\n\ndef sha',a)
s=s[:a]+'''CAPTIONS={'neural-audio-codecs': ('Actual waveform reconstruction, code indices, packet overhead and a distortion counterexample distinguish payload rate from transmitted size.', '实际波形重建、码字编号、包头开销与失真反例，区分索引码率和传输大小。'), 'speech-metrics': ('WER weighting, paired speaker draws, envelope normalization and invented listening dimensions show what each score measures.', 'WER权重、配对说话人抽样、包络归一化与虚构听感维度，展示每个分数衡量什么。')}'''+s[b:]
s=s.replace("len(browser['results'])==24","len(browser['results'])==12").replace('Inserted 8 figure blocks','Inserted 4 figure blocks')
write('scripts/insert-codecs-metrics-figures.py',s)
s=adapt('scripts/record-tts-vocoders-integrated-checkpoint.py').replace('24-case','12-case').replace('fourteen','ten').replace("sum(r['tests'] for r in reports)==88","sum(r['tests'] for r in reports)==44").replace("len(records['files'])==8","len(records['files'])==4").replace("len(r['results'])==8","len(r['results'])==4").replace("compiled:')==8","compiled:')==4").replace('Literal-prose MDX: 8 files','Literal-prose MDX: 4 files').replace('aliases-011m-final.txt','aliases-011m-reviewed.txt').replace("len(r['results'])==24","len(r['results'])==12").replace('Ran 14 tests','Ran 10 tests').replace('topics=4,articles=8,svgFiles=16,numericTests=14,draftTests=88,totalTests=102,browserCases=24','topics=2,articles=4,svgFiles=8,numericTests=10,draftTests=44,totalTests=54,browserCases=12').replace('totalTests=102,browserCases=24,svgFiles=16','totalTests=54,browserCases=12,svgFiles=8')
write('scripts/record-codecs-metrics-integrated-checkpoint.py',s)
# Extract test classes, not imports/loaders, into self-contained formal modules.
def cls(path,name):
    s=(R/path).read_text();tree=ast.parse(s);node=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==name);return ast.get_source_segment(s,node)
template=(R/'tests/test_vocoder_ml_articles.py').read_text();head=template[:template.index('class VocoderChecks')];publication=cls('tests/test_vocoder_ml_articles.py','PublicationChecks').replace('tts-vocoders','codecs-metrics')
examples=cls('scripts/check-codecs-metrics-drafts.py','ArticleExamples')
for topic,name,classname,formulas in [('neural-audio-codecs','codec','CodecTests',8),('speech-metrics','metrics','MetricsTests',7)]:
    count=len((R/f'editorial/pending-011/preflight-011m/{name}.py').read_text().splitlines())
    h=head.replace("TOPIC='vocoder';FORMULAS=7;CODE_LINES=81;name='vocoder'",f'TOPIC={topic!r};FORMULAS={formulas};CODE_LINES={count};name={name!r}')
    algorithm=cls('editorial/pending-011/preflight-011m/test_prototypes.py',classname)
    algorithm=re.sub(r'\b'+name+r'\.', 'm.', algorithm)
    write(f'tests/test_{topic.replace("-","_")}_ml_articles.py',h+'import copy,itertools\n\n'+algorithm+'\n\n'+examples+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n")
write('tests/test_codecs_metrics_figure_bindings_ml_articles.py','''"""Ten figure checks execute production codec/metrics MDX without fallback."""
class ProductionCodecsMetricsFigureChecks(__import__('test_codecs_metrics_figures').CodecsMetricsFigureChecks):
    production=True
''')
s=adapt('scripts/publish-tts-vocoders-011l.py');a=s.index('METHODS=');b=s.index('\ndef sha',a)
s=s[:a]+'''METHODS={'neural-audio-codecs':'Single AI author checked scoped SoundStream and EnCodec architecture, rates and fixed-code discrepancies. Eight paired equations, four explained exercises; original bounded linear RVQ, all encoder surrogate and decoder true gradients, real AWC1 packets, nonmonotonic synthetic fitting and distortion counterexample. Not full neural audio compression or a listening benchmark.', 'speech-metrics':'Single AI author checked jiwer fixed edit/empty-reference policies, STOI2010 envelope conditions and DNSMOSv1 label/prediction distinctions. Seven paired equations, four explained exercises, independent edit oracle, aggregation reversal, paired cluster enumeration and invented rating dimensions. ITU normative text unavailable; no complete STOI, DNSMOS or human study.'}
CHECKS={'neural-audio-codecs':[{'en':'Verified eight encoder anchored-surrogate and eight decoder true derivatives, zero discrete derivative counterexample, bounded Lloyd updates and packet roundtrips. Nominal4/8kbps versus packet10/14kbps for128 samples,192 out-of-band model bytes and latent/decoded distortion reversal computed.','zh':'核验8个编码器锚定替代梯度、8个解码器真实梯度、离散导数0反例、约束Lloyd与包往返；128点名义4/8kbps、包率10/14kbps及包外192字节模型，潜/解码失真反转均实际计算。'}], 'speech-metrics':[{'en':'Verified225 short-string pairs against independent recursive distance, H/S/D/I conservation, None empty-reference policy, pooled/macro rank reversal, four paired speaker draws, envelope degeneracy and27 invented-listener resamples.','zh':'用独立递归距离核225短串对，检查H/S/D/I守恒、空参考None、pooled/macro排名反转、4配对说话人复本、包络退化及27虚构听者重采样。'}]}
'''+s[b:]
s=s.replace("evidence['totalTests']==102","evidence['totalTests']==54").replace("len(browser['results'])==24","len(browser['results'])==12").replace('assert len(rows)==12','assert len(rows)==10').replace("acceptance['formalTests']==110","acceptance['formalTests']==58").replace('Registered four topics and twelve deduplicated sources','Registered two topics and ten deduplicated sources')
s=s.replace('The four-topic group passed14 numeric/encoding checks and24 isolated language/width cases with four fallback fonts; eight representative actual screenshots inspected by the AI author.','The two-topic group passed10 numeric/encoding checks and12 isolated language/width cases with four fallback fonts; four representative final screenshots inspected by the AI author. Mobile heading clipping and bar spacing corrected with originals preserved.')
s=s.replace('本组14项数值/编码检查、24组语言/宽度及四字体检查通过，AI作者实际查看八张代表截图。','本组10项数值/编码检查、12组语言/宽度及四字体检查通过，AI作者实际查看四张最终代表截图；手机标题越界与条形间距修正均保留原图。')
write('scripts/publish-codecs-metrics-011m.py',s)
s=adapt('scripts/validate-tts-vocoders-stage.py').replace('testsRun==110','testsRun==58').replace("'formalTests':110","'formalTests':58").replace(';110 tests',';58 tests')
write('scripts/validate-codecs-metrics-stage.py',s)
print('Created insertion, integration, formal tests, publisher and stage validator.')
