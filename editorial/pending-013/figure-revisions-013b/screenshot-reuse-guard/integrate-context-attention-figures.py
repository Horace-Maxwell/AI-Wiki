"""Bind the inspected 013b figure evidence and add reversible figure blocks once."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
CAPTIONS={'context-windows': ('Packing order changes evidence inclusion, while local masking independently limits direct access.', '装入顺序改变证据是否进入，局部掩码另行限制直接访问。'), 'long-context': ('A hand-coded edge reader misses middle positions; full scan and exact retrieval are explicit controls.', '手写两端读者漏掉中间位置，完整扫描与精确检索作为明确对照。'), 'kv-cache': ('Full caching preserves the computation; eviction and suffix recomputation can produce different states.', '完整缓存保持计算，淘汰与后缀重算却可能产生不同状态。'), 'multiquery-attention': ('Shared keys and values save logical storage while distinct query heads retain distinct weights.', '共享键值节省逻辑存储，不同查询头仍产生不同权重。'), 'grouped-query-attention': ('Mean pooling reduces KV groups but changes outputs before any adaptation training.', '均值合并减少KV组，但继续训练前输出已经改变。'), 'flash-attention': ('Blocked normalization preserves the output; current score-block size is not total process memory.', '分块归一化保持输出，当前分数块大小不等于进程总内存。')}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 report=P/'figure-insertion-013b.json';assert not report.exists()
 old=json.loads((P/'checkpoint-013b-drafts.json').read_text())
 for name,h in old['files'].items():assert sha(R/name)==h,('Stale draft',name)
 source=Path('/private/tmp/aiwiki-013b-figures-final');browser=json.loads((source/'report.json').read_text())
 assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
 for t in ['context-windows','kv-cache','multiquery-attention','flash-attention']:
  for suffix in ['zh-390','en-1536']:
   assert (source/f'{t}-{suffix}.png').read_bytes()==(P/f'figure-revisions-013b/labels/browser/{t}-{suffix}.png').read_bytes()
 dest=P/'figure-evidence-013b';shutil.copytree(source,dest)
 observations={t:dict(screenshots=[str((dest/f'{t}-{suffix}.png').relative_to(R)) for suffix in ['zh-390','en-1536']],method='Single AI author actually viewed both screenshots; checked budget visibility, positional controls, cache units, head mappings and online normalization. Four final captures freshly viewed; eight unchanged captures match previously viewed final states byte-for-byte; other variants checked geometrically.') for t in CAPTIONS}
 with (dest/'observations.json').open('x') as f:json.dump(observations,f,ensure_ascii=False,indent=2);f.write('\n')
 scripts=['render-context-attention-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-figure-group.mjs']
 files=list(dest.glob('*'))+[R/'scripts'/n for n in scripts]+[R/'tests/test_context_attention_figures.py',R/'tests/computed_figure_checks.py',P/'figure-tests-013b-final.txt',P/'settings-013b.json',R/'requirements-examples.txt']
 for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
 with (P/'checkpoint-013b-figures.json').open('x') as f:json.dump(dict(status='passed',numericTests=12,responsiveCases=36,actuallyViewedScreenshots=12,scope='Computed figures and isolated browser harness; no full article acceptance yet.',files={str(p.relative_to(R)):sha(p) for p in files}),f,indent=2);f.write('\n')
 records={};patch=[];changes={}
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(['en','zh'],captions):
   path=P/'drafts-013b'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
   patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[path]=after
 with (P/'figure-insertion-013b.patch').open('x') as f:f.write(''.join(patch))
 for path,text in changes.items():path.write_text(text)
 with report.open('x') as f:json.dump(dict(status='passed',scope='Twelve reversible figure blocks; original manuscript bytes recover exactly.',files=records),f,ensure_ascii=False,indent=2);f.write('\n')
 print('Twelve figure blocks inserted; no publication.')
if __name__=='__main__':main()
