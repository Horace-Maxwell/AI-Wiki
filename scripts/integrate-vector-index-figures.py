"""Bind the inspected 014a figure evidence and add reversible figure blocks once."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
CAPTIONS={'late-interaction': ('Token maxima preserve distinctions that a pooled direction can lose.', '词元最大匹配保留了平均方向可能丢失的区别。'), 'ann-search': ('Probe more cells to recover neighbors, and count centroid comparisons too.', '多探查分区能找回邻居，也要计入中心比较。'), 'hnsw': ('A wider result set can improve recall while spending more distance evaluations.', '更宽结果集可能提高召回，也消耗更多距离计算。'), 'product-quantization': ('Compression changes distances; codebooks and actual array bytes still count.', '压缩会改变距离；码本与实际数组字节都要计数。')}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 report=P/'figure-insertion-014a.json';assert not report.exists()
 old=json.loads((P/'checkpoint-014a-drafts.json').read_text())
 for name,h in old['files'].items():assert sha(R/name)==h,('Stale draft',name)
 source=Path('/private/tmp/aiwiki-014a-figures-reviewed');browser=json.loads((source/'report.json').read_text())
 assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
 dest=P/'figure-evidence-014a';shutil.copytree(source,dest)
 observations={t:dict(screenshots=[str((dest/f'{t}-{suffix}.png').relative_to(R)) for suffix in ['zh-390','en-1536']],method='Single AI author directly viewed all8 selected final captures. Checked MaxSim and pooling, signed mask values, coarse-index/HNSW recall and distance costs, PQ lookup and actual bytes; all24 variants checked geometrically. Browser plugin not available; installed Chrome via repository Playwright.') for t in CAPTIONS}
 with (dest/'observations.json').open('x') as f:json.dump(observations,f,ensure_ascii=False,indent=2);f.write('\n')
 scripts=['render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-figure-group.mjs']
 files=list(dest.glob('*'))+[p for p in (P/'figure-revisions-014a').rglob('*') if p.is_file()]+[R/'scripts'/n for n in scripts]+[R/'tests/test_vector_index_figures.py',R/'tests/computed_figure_checks.py',P/'figure-tests-014a-reviewed.txt',P/'settings-014a.json',R/'requirements-examples.txt']
 for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
 with (P/'checkpoint-014a-figures.json').open('x') as f:json.dump(dict(status='passed',numericTests=9,responsiveCases=24,actuallyViewedScreenshots=8,scope='Computed figures and isolated browser harness; no full article acceptance yet.',files={str(p.relative_to(R)):sha(p) for p in files}),f,indent=2);f.write('\n')
 records={};patch=[];changes={}
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(['en','zh'],captions):
   path=P/'drafts-014a'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
   patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[path]=after
 with (P/'figure-insertion-014a.patch').open('x') as f:f.write(''.join(patch))
 for path,text in changes.items():path.write_text(text)
 with report.open('x') as f:json.dump(dict(status='passed',scope='Eight reversible figure blocks; original manuscript bytes recover exactly.',files=records),f,ensure_ascii=False,indent=2);f.write('\n')
 print('Eight figure blocks inserted; no publication.')
if __name__=='__main__':main()
