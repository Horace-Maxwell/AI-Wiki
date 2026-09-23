"""Bind the inspected 014b figure evidence and add reversible figure blocks once."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
CAPTIONS={'vector-databases': ('Updates, deletion and a retained backup change which records are visible.', '更新、删除与保留备份改变可见记录。'), 'chunking': ('Full-index evidence coverage can fall after redundant chunks consume the context budget.', '重叠块占用上下文预算后，全索引的证据覆盖可能下降。'), 'query-expansion': ('Curated vocabulary resolves this animal query; wrong pseudo feedback reinforces automotive results.', '人工词汇解开动物查询的歧义；错误伪反馈强化汽车结果。'), 'rag': ('Equal document priors expose the difference between whole-answer and per-token marginalization.', '两个文档先验各半，展示整段答案与逐词元边际化的区别。'), 'rag-evaluation': ('Faithfulness follows context; correctness follows the independently specified truth.', '忠实性参照上下文；正确性参照独立指定的事实。'), 'graph-rag': ('A complete node partition can still lose bridge evidence during aggregation.', '节点分区完整，聚合仍可能丢失跨组证据。'), 'retrieval-feedback': ('Explicit judgments and wrong pseudo positives move the query in different directions.', '明确判断与错误伪正例把查询推向不同方向。')}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 report=P/'figure-insertion-014b.json';assert not report.exists()
 old=json.loads((P/'checkpoint-014b-drafts.json').read_text())
 for name,h in old['files'].items():assert sha(R/name)==h,('Stale draft',name)
 source=Path('/private/tmp/aiwiki-014b-figures-reviewed');browser=json.loads((source/'report.json').read_text())
 assert browser['status']=='passed' and len(browser['results'])==42 and not browser['errors']
 dest=P/'figure-evidence-014b';shutil.copytree(source,dest)
 observations={t:dict(screenshots=[str((dest/f'{t}-{suffix}.png').relative_to(R)) for suffix in ['zh-390','en-1536']],method='Single AI author directly viewed all14 selected final captures. Checked database lifecycle, budgeted evidence, query drift, equal-prior generation mixtures, distinct evaluation dimensions, bridge retention and feedback directions; all42 variants checked geometrically. Browser plugin not available; installed Chrome via repository Playwright.') for t in CAPTIONS}
 with (dest/'observations.json').open('x') as f:json.dump(observations,f,ensure_ascii=False,indent=2);f.write('\n')
 scripts=['render-rag-systems-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-figure-group.mjs']
 files=list(dest.glob('*'))+[p for p in (P/'figure-revisions-014b').rglob('*') if p.is_file()]+[R/'scripts'/n for n in scripts]+[R/'tests/test_rag_system_figures.py',R/'tests/computed_figure_checks.py',P/'figure-tests-014b-reviewed.txt',P/'settings-014b.json',R/'requirements-examples.txt']
 for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
 with (P/'checkpoint-014b-figures.json').open('x') as f:json.dump(dict(status='passed',numericTests=12,responsiveCases=42,actuallyViewedScreenshots=14,scope='Computed figures and isolated browser harness; no full article acceptance yet.',files={str(p.relative_to(R)):sha(p) for p in files}),f,indent=2);f.write('\n')
 records={};patch=[];changes={}
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(['en','zh'],captions):
   path=P/'drafts-014b'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
   patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[path]=after
 with (P/'figure-insertion-014b.patch').open('x') as f:f.write(''.join(patch))
 for path,text in changes.items():path.write_text(text)
 with report.open('x') as f:json.dump(dict(status='passed',scope='Fourteen reversible figure blocks; original manuscript bytes recover exactly.',files=records),f,ensure_ascii=False,indent=2);f.write('\n')
 print('Fourteen figure blocks inserted; no publication.')
if __name__=='__main__':main()
