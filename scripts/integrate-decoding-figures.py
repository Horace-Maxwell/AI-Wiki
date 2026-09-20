"""Bind the inspected 013c figure evidence and add reversible figure blocks once."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
CAPTIONS={'speculative-decoding': ('Accepted mass plus the corrected residual restores the target; the separate cost model has a finite optimum.', '接受质量加校正剩余分布恢复目标；独立成本模型有有限最优点。'), 'sampling-temperature': ('A lower temperature can reduce the probability of a known correct answer; entropy is not accuracy.', '降温可能减少已知正确答案的概率；熵不是准确率。'), 'top-k-top-p': ('Flat and peaked contexts retain different nucleus sizes; temperature and nucleus order can change support.', '平坦与尖锐上下文保留不同核大小；调温与核采样顺序可能改变支持集。'), 'decoding-constraints': ('Exhaustive valid probabilities expose a search failure and distinguish feasibility masks from conditioning.', '穷举合法概率揭示搜索失误，并区分可行性掩码与条件化。')}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 report=P/'figure-insertion-013c.json';assert not report.exists()
 old=json.loads((P/'checkpoint-013c-drafts.json').read_text())
 for name,h in old['files'].items():assert sha(R/name)==h,('Stale draft',name)
 source=Path('/private/tmp/aiwiki-013c-figures-initial');browser=json.loads((source/'report.json').read_text())
 assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
 dest=P/'figure-evidence-013c';shutil.copytree(source,dest)
 observations={t:dict(screenshots=[str((dest/f'{t}-{suffix}.png').relative_to(R)) for suffix in ['zh-390','en-1536']],method='Single AI author actually viewed both screenshots; checked labels, units, probability conservation, entropy units, tied limits, truncation order, valid sequence probabilities and conditioning and unclipped text. Remaining variants checked geometrically.') for t in CAPTIONS}
 with (dest/'observations.json').open('x') as f:json.dump(observations,f,ensure_ascii=False,indent=2);f.write('\n')
 scripts=['render-decoding-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-figure-group.mjs']
 files=list(dest.glob('*'))+[R/'scripts'/n for n in scripts]+[R/'tests/test_decoding_figures.py',R/'tests/computed_figure_checks.py',P/'figure-tests-013c-initial.txt',P/'settings-013c.json',R/'requirements-examples.txt']
 for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
 with (P/'checkpoint-013c-figures.json').open('x') as f:json.dump(dict(status='passed',numericTests=9,responsiveCases=24,actuallyViewedScreenshots=8,scope='Computed figures and isolated browser harness; no full article acceptance yet.',files={str(p.relative_to(R)):sha(p) for p in files}),f,indent=2);f.write('\n')
 records={};patch=[];changes={}
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(['en','zh'],captions):
   path=P/'drafts-013c'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
   patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[path]=after
 with (P/'figure-insertion-013c.patch').open('x') as f:f.write(''.join(patch))
 for path,text in changes.items():path.write_text(text)
 with report.open('x') as f:json.dump(dict(status='passed',scope='Eight reversible figure blocks; original manuscript bytes recover exactly.',files=records),f,ensure_ascii=False,indent=2);f.write('\n')
 print('Eight figure blocks inserted; no publication.')
if __name__=='__main__':main()
