"""Bind the inspected 013i figure evidence and add reversible figure blocks once."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
CAPTIONS={'information-retrieval': ('A vocabulary rule can help one need and harm another.', '同一词汇规则可能帮助一种需求、伤害另一种。'), 'inverted-index': ('Document entries, positions and encoded ID bytes measure different things.', '文档项、位置与编号编码字节衡量不同对象。'), 'boolean-retrieval': ('Parentheses change results; intersection order changes work.', '括号改变结果，求交顺序改变工作量。'), 'bm25': ('Frequency gains saturate; length normalization is a separate choice.', '词频收益会饱和，长度归一是另一项选择。'), 'vector-space-retrieval': ('Cosine preserves vector direction but cannot restore missing word order.', '余弦保留向量方向，却不能恢复缺失词序。')}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 report=P/'figure-insertion-013i.json';assert not report.exists()
 old=json.loads((P/'checkpoint-013i-drafts.json').read_text())
 for name,h in old['files'].items():assert sha(R/name)==h,('Stale draft',name)
 source=Path('/private/tmp/aiwiki-013i-figures');browser=json.loads((source/'report.json').read_text())
 assert browser['status']=='passed' and len(browser['results'])==30 and not browser['errors']
 dest=P/'figure-evidence-013i';shutil.copytree(source,dest)
 observations={t:dict(screenshots=[str((dest/f'{t}-{suffix}.png').relative_to(R)) for suffix in ['zh-390','en-1536']],method='Single AI author directly viewed all10 selected final captures. Checked need-specific recall, positional counts, byte units, Boolean semantics/cost, BM25 factors and cosine geometry; all30 variants checked geometrically.') for t in CAPTIONS}
 with (dest/'observations.json').open('x') as f:json.dump(observations,f,ensure_ascii=False,indent=2);f.write('\n')
 scripts=['render-classic-retrieval-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-figure-group.mjs']
 files=list(dest.glob('*'))+[p for p in (P/'figure-revisions-013i').rglob('*') if p.is_file()]+[R/'scripts'/n for n in scripts]+[R/'tests/test_classic_retrieval_figures.py',R/'tests/computed_figure_checks.py',P/'figure-tests-013i-initial.txt',P/'settings-013i.json',R/'requirements-examples.txt']
 for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
 with (P/'checkpoint-013i-figures.json').open('x') as f:json.dump(dict(status='passed',numericTests=10,responsiveCases=30,actuallyViewedScreenshots=10,scope='Computed figures and isolated browser harness; no full article acceptance yet.',files={str(p.relative_to(R)):sha(p) for p in files}),f,indent=2);f.write('\n')
 records={};patch=[];changes={}
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(['en','zh'],captions):
   path=P/'drafts-013i'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
   patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[path]=after
 with (P/'figure-insertion-013i.patch').open('x') as f:f.write(''.join(patch))
 for path,text in changes.items():path.write_text(text)
 with report.open('x') as f:json.dump(dict(status='passed',scope='Ten reversible figure blocks; original manuscript bytes recover exactly.',files=records),f,ensure_ascii=False,indent=2);f.write('\n')
 print('Ten figure blocks inserted; no publication.')
if __name__=='__main__':main()
