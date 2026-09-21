"""Bind the inspected 013h figure evidence and add reversible figure blocks once."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
CAPTIONS={'llm-hallucinations': ('Repeated answers can share the same factual mistake.', '重复的回答可能共享同一个事实错误。'), 'llm-calibration': ('Temperature changes the confidence scale while preserving the exact ranking.', '温度改变置信度刻度，保留精确排序。'), 'llm-distillation': ('KL direction changes which approximation a restricted student selects.', 'KL方向改变受限学生选择的近似。'), 'model-merging': ('A hidden-unit permutation can break naive parameter averaging.', '隐藏单元置换就可能破坏直接参数平均。'), 'reasoning-evaluation': ('Equal aggregate accuracy hides different failure slices.', '相同总体准确率掩盖不同错误切片。'), 'llm-limitations': ('Relevant evidence changes a finite information ceiling; irrelevant evidence does not.', '相关证据改变有限信息上限，无关证据则不改变。')}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 report=P/'figure-insertion-013h.json';assert not report.exists()
 old=json.loads((P/'checkpoint-013h-drafts.json').read_text())
 for name,h in old['files'].items():assert sha(R/name)==h,('Stale draft',name)
 source=Path('/private/tmp/aiwiki-013h-figures-reviewed');browser=json.loads((source/'report.json').read_text())
 assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
 dest=P/'figure-evidence-013h';shutil.copytree(source,dest)
 observations={t:dict(screenshots=[str((dest/f'{t}-{suffix}.png').relative_to(R)) for suffix in ['zh-390','en-1536']],method='Single AI author directly viewed all12 selected final captures. Checked shared factual errors, probability calibration, finite KL tradeoffs, permutation collapse, paired failure slices and observation bounds; all36 variants checked geometrically.') for t in CAPTIONS}
 with (dest/'observations.json').open('x') as f:json.dump(observations,f,ensure_ascii=False,indent=2);f.write('\n')
 scripts=['render-reliability-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-figure-group.mjs']
 files=list(dest.glob('*'))+[p for p in (P/'figure-revisions-013h').rglob('*') if p.is_file()]+[R/'scripts'/n for n in scripts]+[R/'tests/test_reliability_figures.py',R/'tests/computed_figure_checks.py',P/'figure-tests-013h-reviewed.txt',P/'settings-013h.json',R/'requirements-examples.txt']
 for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
 with (P/'checkpoint-013h-figures.json').open('x') as f:json.dump(dict(status='passed',numericTests=11,responsiveCases=36,actuallyViewedScreenshots=12,scope='Computed figures and isolated browser harness; no full article acceptance yet.',files={str(p.relative_to(R)):sha(p) for p in files}),f,indent=2);f.write('\n')
 records={};patch=[];changes={}
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(['en','zh'],captions):
   path=P/'drafts-013h'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
   patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[path]=after
 with (P/'figure-insertion-013h.patch').open('x') as f:f.write(''.join(patch))
 for path,text in changes.items():path.write_text(text)
 with report.open('x') as f:json.dump(dict(status='passed',scope='Twelve reversible figure blocks; original manuscript bytes recover exactly.',files=records),f,ensure_ascii=False,indent=2);f.write('\n')
 print('Twelve figure blocks inserted; no publication.')
if __name__=='__main__':main()
