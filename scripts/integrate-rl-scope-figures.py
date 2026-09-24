"""Preserve directly viewed 015i figure evidence and insert six reversible blocks."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
CAPTIONS={
'hierarchical-rl':('Options shorten decision sequences, but model construction still costs transitions. All 24 sampled models and the discounted duration counterexample are retained.','选项能缩短决策序列，建立模型仍须消耗环境步。保留24组采样模型与折扣持续时间的反例。'),
'safe-rl':('An expected cost budget allows rare incidents. All eight empirical models retain true budget violations, and averaged dual iterates are distinguished from the final policy.','期望成本预算仍允许罕见事故。八组经验模型的真实超支完整保留，双重更新的平均策略与末轮策略分开评价。'),
'rl-evaluation':('Mean and IQM rank the same synthetic scores differently. All eight interval estimates are retained; episodes do not replace independent training runs.','同一组合成得分按均值和IQM会得到不同排名。保留八组区间估计；重复回合不能代替独立训练。')}

sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 dest=P/'figure-evidence-015i';archive=P/'draft-revisions-015i/before-figures';target=P/'figure-insertion-015i.json'
 assert not dest.exists() and not archive.exists() and not target.exists()
 cache=Path('/private/tmp/aiwiki-015i-figures-initial');report=json.loads((cache/'report.json').read_text())
 assert report['status']=='passed' and len(report['results'])==18 and not report['errors']
 assert all(not r['clipped'] for r in report['results'])
 assert (P/'figure-tests-015i-initial.txt').read_text().rstrip().endswith('OK')
 shutil.copytree(cache,dest);shutil.copy2(Path('/private/tmp/aiwiki-015i-figures-initial.log'),dest/'capture.txt')
 observations={}
 notes={'hierarchical-rl':'Exact option values, primitive steps and decisions, all24 sampled predictions,875 primitive queries versus576 option runs and discounted duration readable.',
 'safe-rl':'Budget .5, reward3.5, incident probability .05, all8 true violations, average versus last dual policy and192 generative queries readable.',
 'rl-evaluation':'Mean/IQM reversal, five strict profile thresholds, all8 difference intervals and proper versus naive resampling readable.'}
 for topic in CAPTIONS:
  observations[topic]=dict(reviewer='Single AI author',screenshots=[dict(file=topic+'-'+suffix+'.png',sha256=sha(cache/(topic+'-'+suffix+'.png')),method='Directly viewed this exact capture; no PNG identity inferred from SVG equality') for suffix in ('zh-390','en-390','en-1536')],observations=notes[topic]+' No overlap or clipping observed in these selected captures. Isolated figure harness, not full article acceptance.')
 (dest/'observations.json').write_text(json.dumps(observations,ensure_ascii=False,indent=2)+'\n')
 records={};diff=[]
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(('en','zh'),captions):
   path=P/'drafts-015i'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   backup=archive/topic/path.name;backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,backup)
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block,backup=str(backup.relative_to(R)))
   diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name));path.write_text(after)
 (P/'figure-insertion-015i.patch').write_text(''.join(diff))
 target.write_text(json.dumps(dict(status='passed',numericTests=10,responsiveCases=18,directlyViewedCurrentCaptures=9,scope='Six reversible insertions only; all original prose/math/code/metadata preserved. Figure harness is not full article acceptance.',files=records),ensure_ascii=False,indent=2)+'\n')
 print('Six reversible figure insertions;18 responsive cases;9 selected exact captures viewed.')

if __name__=='__main__':main()
