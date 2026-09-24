"""Preserve directly viewed 015f figure evidence and insert two reversible blocks."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
CAPTIONS={'world-models':('Two observation histories share a current position but imply different futures. Measured compression, prediction and real policy returns use all eight seeds; tables show three significant digits.','两段观察历史的位置相同，未来却不同。图中压缩、预测与策略真实回报来自完整八种子计算，表格保留三位有效数字。')}

sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 dest=P/'figure-evidence-015f';archive=P/'draft-revisions-015f/before-figures';target=P/'figure-insertion-015f.json'
 assert not dest.exists() and not archive.exists() and not target.exists()
 cache=Path('/private/tmp/aiwiki-015f-figure-review');report=json.loads((cache/'report.json').read_text())
 assert report['status']=='passed' and len(report['results'])==6 and not report['errors']
 assert all(not r['clipped'] for r in report['results'])
 assert (P/'figure-tests-015f-reviewed.txt').read_text().rstrip().endswith('OK')
 shutil.copytree(cache,dest);shutil.copy2(Path('/private/tmp/aiwiki-015f-figures-reviewed.log'),dest/'capture.txt')
 observations={}
 notes={'world-models':'Two histories, held-out prediction errors, all-seed real returns, seed0 transfer and separate budgets readable. Tiny nonzero errors retained in scientific notation; signed domains correct.'}
 for topic in CAPTIONS:
  observations[topic]=dict(reviewer='Single AI author',screenshots=[dict(file=topic+'-'+suffix+'.png',sha256=sha(cache/(topic+'-'+suffix+'.png')),method='Directly viewed this exact capture; no PNG identity inferred from SVG equality') for suffix in ('zh-390','en-390','en-1536')],observations=notes[topic]+' No overlap or clipping observed in these selected captures. Isolated figure harness, not full article acceptance.')
 (dest/'observations.json').write_text(json.dumps(observations,ensure_ascii=False,indent=2)+'\n')
 records={};diff=[]
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(('en','zh'),captions):
   path=P/'drafts-015f'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   backup=archive/topic/path.name;backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,backup)
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block,backup=str(backup.relative_to(R)))
   diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name));path.write_text(after)
 (P/'figure-insertion-015f.patch').write_text(''.join(diff))
 target.write_text(json.dumps(dict(status='passed',numericTests=8,responsiveCases=6,directlyViewedCurrentCaptures=3,scope='Two reversible insertions only; all original prose/math/code/metadata preserved. Figure harness is not full article acceptance.',files=records),ensure_ascii=False,indent=2)+'\n')
 print('Two reversible figure insertions;6 responsive cases;3 selected exact captures viewed.')

if __name__=='__main__':main()
