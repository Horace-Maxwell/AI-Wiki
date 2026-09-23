"""Bind the inspected 014d figure evidence and add reversible figure blocks once."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
CAPTIONS={'two-tower-models': ('Joint nonlinear training, a separate importance-weight calculation, and stale versus refreshed item encodings.', '非线性联合训练、独立的重要性权重计算，以及旧缓存与刷新编码。'), 'sequential-recommendation': ('A second previous item separates two prefixes that share the same last item in this synthetic fixture.', '合成例子中，再看前一项能区分末项相同的两段前缀。'), 'ranking-objectives': ('Three training objectives fit different priorities; a common score shift preserves ordering but changes squared error.', '三种训练目标各有重点；共同分数平移保留顺序，却改变平方误差。'), 'cold-start': ('Four test groups compare identity-bias and attribute-cross baselines under an explicitly favorable synthetic generator.', '四组测试比较身份偏置与属性交叉基线；合成生成机制明确有利于后者。'), 'recommendation-diversity': ('Greater pair dissimilarity can accompany lower relevance, even when category coverage stays the same.', '类别覆盖不变时，更大的配对不相似度仍可能伴随更低相关性。')}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 report=P/'figure-insertion-014d.json';assert not report.exists()
 old=json.loads((P/'checkpoint-014d-drafts.json').read_text())
 for name,h in old['files'].items():assert sha(R/name)==h,('Stale draft',name)
 source=Path('/private/tmp/aiwiki-014d-figures');browser=json.loads((source/'report.json').read_text())
 assert browser['status']=='passed' and len(browser['results'])==30 and not browser['errors']
 dest=P/'figure-evidence-014d';shutil.copytree(source,dest)
 observations={t:dict(screenshots=[str((dest/f'{t}-{suffix}.png').relative_to(R)) for suffix in ['zh-390','en-1536']],method='Single AI author directly viewed all10 selected zh390/en1536 captures. Checked joint tower loss versus separate sampling example, sequence-order metrics, score-shift invariance, four cold-start groups and relevance-diversity tradeoffs. All30 size/language cases passed geometry and console checks. Browser plugin not available; installed Chrome via repository Playwright.') for t in CAPTIONS}
 with (dest/'observations.json').open('x') as f:json.dump(observations,f,ensure_ascii=False,indent=2);f.write('\n')
 scripts=['render-recommendation-advanced-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-figure-group.mjs','materialize-paired-equations.py']
 files=list(dest.glob('*'))+[p for p in (P/'figure-revisions-014d').rglob('*') if p.is_file()]+[R/'scripts'/n for n in scripts]+[R/'tests/test_recommendation_advanced_figures.py',R/'tests/computed_figure_checks.py',P/'figure-tests-014d-reviewed.txt',P/'settings-014d.json',R/'requirements-examples.txt']
 for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
 with (P/'checkpoint-014d-figures.json').open('x') as f:json.dump(dict(status='passed',numericTests=10,responsiveCases=30,actuallyViewedScreenshots=10,scope='Computed figures and isolated browser harness; no full article acceptance yet.',files={str(p.relative_to(R)):sha(p) for p in files}),f,indent=2);f.write('\n')
 records={};patch=[];changes={}
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(['en','zh'],captions):
   path=P/'drafts-014d'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
   patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[path]=after
 with (P/'figure-insertion-014d.patch').open('x') as f:f.write(''.join(patch))
 for path,text in changes.items():path.write_text(text)
 with report.open('x') as f:json.dump(dict(status='passed',scope='Ten reversible figure blocks; original manuscript bytes recover exactly.',files=records),f,ensure_ascii=False,indent=2);f.write('\n')
 print('Ten figure blocks inserted; no publication.')
if __name__=='__main__':main()
