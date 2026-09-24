"""Preserve directly viewed 015g figure evidence and insert four reversible blocks."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
CAPTIONS={
'offline-rl':('All-seed real returns expose unsupported-action failures and the cost of a stronger conservative penalty. Predictions and actual returns stay separate; tables show three significant digits.','全部种子的真实回报展示未支持动作的失败与过强保守惩罚的代价。预测和真实回报分开，表格保留三位有效数字。'),
'off-policy-evaluation':('Large importance weights and missing rare actions affect the same fixed target. All eight estimates and coverage diagnostics are retained; tables show three significant digits.','较大的重要性权重与罕见动作缺失影响同一个固定目标。保留全部八个种子的估计和覆盖诊断，表格保留三位有效数字。')}


sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 dest=P/'figure-evidence-015g';archive=P/'draft-revisions-015g/before-figures';target=P/'figure-insertion-015g.json'
 assert not dest.exists() and not archive.exists() and not target.exists()
 cache=Path('/private/tmp/aiwiki-015g-figures-initial');report=json.loads((cache/'report.json').read_text())
 assert report['status']=='passed' and len(report['results'])==12 and not report['errors']
 assert all(not r['clipped'] for r in report['results'])
 assert (P/'figure-tests-015g-initial.txt').read_text().rstrip().endswith('OK')
 shutil.copytree(cache,dest);shutil.copy2(Path('/private/tmp/aiwiki-015g-figures-initial.log'),dest/'capture.txt')
 observations={}
 notes={'offline-rl':'Default counts, all8seeds under3coverage settings, five-method means and predicted-versus-real values readable. No numerical failure hidden by the mean table.',
        'off-policy-evaluation':'Behavior/target probabilities, large actual weight, all8estimates and high-ESS/missing-action rows readable. Diagnostics are not a coverage certificate.'}
 for topic in CAPTIONS:
  observations[topic]=dict(reviewer='Single AI author',screenshots=[dict(file=topic+'-'+suffix+'.png',sha256=sha(cache/(topic+'-'+suffix+'.png')),method='Directly viewed this exact capture; no PNG identity inferred from SVG equality') for suffix in ('zh-390','en-390','en-1536')],observations=notes[topic]+' No overlap or clipping observed in these selected captures. Isolated figure harness, not full article acceptance.')
 (dest/'observations.json').write_text(json.dumps(observations,ensure_ascii=False,indent=2)+'\n')
 records={};diff=[]
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(('en','zh'),captions):
   path=P/'drafts-015g'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   backup=archive/topic/path.name;backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,backup)
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block,backup=str(backup.relative_to(R)))
   diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name));path.write_text(after)
 (P/'figure-insertion-015g.patch').write_text(''.join(diff))
 target.write_text(json.dumps(dict(status='passed',numericTests=9,responsiveCases=12,directlyViewedCurrentCaptures=6,scope='Four reversible insertions only; all original prose/math/code/metadata preserved. Figure harness is not full article acceptance.',files=records),ensure_ascii=False,indent=2)+'\n')
 print('Four reversible figure insertions;12 responsive cases;6 selected exact captures viewed.')

if __name__=='__main__':main()
