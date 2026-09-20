"""Bind the inspected 012j figure evidence and add reversible figure blocks once."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012'
CAPTIONS={
'tokenizer-bpe':('Weighted symbol counts fall as learned merges are applied; overlapping matches cannot both consume the same character.','学习合并使加权符号数下降；重叠匹配不能同时消耗同一字符。'),
'sentencepiece':('Real tokenizer models expose normalization losses, model-local token counts and vocabulary sizes under the same requested ceiling.','真实分词模型显示正规化损失、各模型词元数，以及同一请求上限下的实际词表大小。'),
'tokenizer-unigram':('Two valid paths contribute to the marginal; expected piece counts and a fixed-vocabulary EM run are computed separately.','两条有效路径共同贡献边缘量；分别计算词片期望次数与固定词表EM过程。'),
'scaling-laws':('A floor-aware synthetic fit predicts two withheld sizes, but a constructed regime change raises its error without changing the fit.','带下限的合成拟合预测两个留出规模；人为改变条件后，拟合不变而误差增大。')}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 report=P/'figure-insertion-012j.json';assert not report.exists()
 old=json.loads((P/'checkpoint-012j-drafts.json').read_text())
 for name,h in old['files'].items():assert sha(R/name)==h,('Stale draft',name)
 source=Path('/private/tmp/aiwiki-012j-figures-initial');browser=json.loads((source/'report.json').read_text())
 assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
 dest=P/'figure-evidence-012j';shutil.copytree(source,dest)
 observations={t:dict(screenshots=[str((dest/f'{t}-{suffix}.png').relative_to(R)) for suffix in ['zh-390','en-1536']],method='Single AI author actually viewed both screenshots; checked labels, units, token order, overlap counterexample, unknown IDs, residual size and unclipped text. Remaining variants checked geometrically.') for t in CAPTIONS}
 with (dest/'observations.json').open('x') as f:json.dump(observations,f,ensure_ascii=False,indent=2);f.write('\n')
 scripts=['render-tokenization-scaling-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-figure-group.mjs']
 files=list(dest.glob('*'))+[R/'scripts'/n for n in scripts]+[R/'tests/test_tokenization_scaling_figures.py',R/'tests/computed_figure_checks.py',P/'figure-tests-012j-initial.txt',P/'settings-012j.json',R/'requirements-examples.txt']
 for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
 with (P/'checkpoint-012j-figures.json').open('x') as f:json.dump(dict(status='passed',numericTests=10,responsiveCases=24,actuallyViewedScreenshots=8,scope='Computed figures and isolated browser harness; no full article acceptance yet. Native SentencePiece binding emits a shutdown DeprecationWarning; checks pass.',files={str(p.relative_to(R)):sha(p) for p in files}),f,indent=2);f.write('\n')
 records={};patch=[];changes={}
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(['en','zh'],captions):
   path=P/'drafts-012j'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
   patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[path]=after
 with (P/'figure-insertion-012j.patch').open('x') as f:f.write(''.join(patch))
 for path,text in changes.items():path.write_text(text)
 with report.open('x') as f:json.dump(dict(status='passed',scope='Eight reversible figure blocks; original manuscript bytes recover exactly.',files=records),f,ensure_ascii=False,indent=2);f.write('\n')
 print('Eight figure blocks inserted; no publication.')
if __name__=='__main__':main()
