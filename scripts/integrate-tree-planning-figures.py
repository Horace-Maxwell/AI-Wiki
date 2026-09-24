"""Preserve directly viewed 015e figure evidence and insert six reversible blocks."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
CAPTIONS={
'mcts':('A separate UCT calculation distinguishes the next simulation from the final move. Actual search results retain all seeds and a missed winning move. Tables show three significant digits.','独立UCT算例区分下一次模拟与最终落子；真实搜索结果保留全部种子和错过必胜动作的案例。表格显示三位有效数字。'),
'alphazero':('Visit counts become policy targets; actual self-play training reduces errors on this finite stone game. Counts and training budgets cover all eight seeds. Tables show three significant digits.','访问次数变成策略目标；实际自博弈训练减少了这个有限取石游戏中的错误。计数与训练预算覆盖全部八个种子，表格显示三位有效数字。'),
'muzero':('The learned model reverses the ranking of two action sequences for seed 1. All-seed real returns and separate interaction, search and update budgets retain this failure. Tables show three significant digits.','种子1的模型颠倒了两条动作序列的优劣。全部种子的真实回报与交互、搜索、更新预算保留了这次失败，表格显示三位有效数字。')}


sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 dest=P/'figure-evidence-015e';archive=P/'draft-revisions-015e/before-figures';target=P/'figure-insertion-015e.json'
 assert not dest.exists() and not archive.exists() and not target.exists()
 cache=Path('/private/tmp/aiwiki-015e-figures-reviewed');report=json.loads((cache/'report.json').read_text())
 assert report['status']=='passed' and len(report['results'])==18 and not report['errors']
 assert all(not r['clipped'] for r in report['results'])
 assert (P/'figure-tests-015e-reviewed.txt').read_text().rstrip().endswith('OK')
 shutil.copytree(cache,dest);shutil.copy2(Path('/private/tmp/aiwiki-015e-figures-reviewed.log'),dest/'capture.txt')
 observations={}
 notes={'mcts':'UCT example, all-seed errors, root visits and signed mean-value table are readable. Negative means now use the correct signed scale; final most-visited losing action retained.',
        'alphazero':'Policy targets, negative logit gradient, all-seed before/after errors and explicit budgets readable. Tiny-game scope retained.',
        'muzero':'Four true/model sequence returns, unequal root visits, all-seed real returns and three separate budgets readable. Seed1 failure retained.'}
 for topic in CAPTIONS:
  observations[topic]=dict(reviewer='Single AI author',screenshots=[dict(file=topic+'-'+suffix+'.png',sha256=sha(cache/(topic+'-'+suffix+'.png')),method='Directly viewed this exact capture; no PNG identity inferred from SVG equality') for suffix in ('zh-390','en-390','en-1536')],observations=notes[topic]+' No overlap or clipping observed in these selected captures. Isolated figure harness, not full article acceptance.')
 (dest/'observations.json').write_text(json.dumps(observations,ensure_ascii=False,indent=2)+'\n')
 records={};diff=[]
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(('en','zh'),captions):
   path=P/'drafts-015e'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   backup=archive/topic/path.name;backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,backup)
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block,backup=str(backup.relative_to(R)))
   diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name));path.write_text(after)
 (P/'figure-insertion-015e.patch').write_text(''.join(diff))
 target.write_text(json.dumps(dict(status='passed',numericTests=9,responsiveCases=18,directlyViewedCurrentCaptures=9,scope='Six reversible insertions only; all original prose/math/code/metadata preserved. Figure harness is not full article acceptance.',files=records),ensure_ascii=False,indent=2)+'\n')
 print('Six reversible figure insertions;18 responsive cases;9 selected exact captures viewed.')

if __name__=='__main__':main()
