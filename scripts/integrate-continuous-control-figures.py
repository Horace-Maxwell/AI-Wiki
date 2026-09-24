"""Preserve directly viewed 015c figure evidence and insert eight reversible blocks."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
CAPTIONS={
'ddpg':('A trained quadratic critic approaches the task optimum; a separate oscillating function has small value error but a wrong derivative.','训练后的二次评论家接近任务最优值；另一个振荡函数展示小值误差与错误导数。'),
 'td3':('Noise clipping, action bounds and a persistent update clock affect different calculations; the eight-seed returns here are nearly equal.','噪声裁剪、动作边界和持久更新时钟分别改变不同计算；本例八种子回报几乎相同。'),
 'maximum-entropy-rl':('Exact soft Bellman iteration changes action probabilities and adds entropy to value; higher soft value is not higher environmental reward.','精确软Bellman迭代改变动作概率并把熵计入价值；软价值上涨不代表环境奖励上涨。'),
 'sac':('The action density needs its Jacobian correction. Temperature gradients and fixed-temperature training are separate examples; the seed table displays three significant digits.','动作密度需要Jacobian修正。温度梯度与固定温度训练是两个例子；种子表显示三位有效数字。')}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 dest=P/'figure-evidence-015c';archive=P/'draft-revisions-015c/before-figures';target=P/'figure-insertion-015c.json'
 assert not dest.exists() and not archive.exists() and not target.exists()
 cache=Path('/private/tmp/aiwiki-015c-figures-initial');report=json.loads((cache/'report.json').read_text())
 assert report['status']=='passed' and len(report['results'])==24 and not report['errors']
 assert all(not r['clipped'] for r in report['results'])
 assert (P/'figure-tests-015c-initial.txt').read_text().rstrip().endswith('OK')
 shutil.copytree(cache,dest);shutil.copy2(Path('/private/tmp/aiwiki-015c-figures-initial.log'),dest/'capture.txt')
 observations={}
 notes={'ddpg':'Learned/optimal curves nearly overlap; separate small-amplitude counterexample and derivative10 clearly distinguished.',
        'td3':'Both clips, persistent counter matrix, actor counts and almost-equal returns readable; no true-bound claim.',
        'maximum-entropy-rl':'Policy curves and entropy-inclusive values readable; small residual retained in scientific notation.',
        'sac':'Correct and uncorrected densities distinguished; signed temperature gradients, all8seeds and negative entropy readable. Seed table rounds to3significant digits, made explicit in article caption.'}
 for topic in CAPTIONS:
  observations[topic]=dict(reviewer='Single AI author',screenshots=[dict(file=topic+'-'+suffix+'.png',sha256=sha(cache/(topic+'-'+suffix+'.png')),method='Directly viewed this exact capture; no PNG identity inferred from SVG equality') for suffix in ('zh-390','en-1536')],observations=notes[topic]+' No overlap or clipping observed in these selected captures. Isolated figure harness, not full article acceptance.')
 (dest/'observations.json').write_text(json.dumps(observations,ensure_ascii=False,indent=2)+'\n')
 records={};diff=[]
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(('en','zh'),captions):
   path=P/'drafts-015c'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   backup=archive/topic/path.name;backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,backup)
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block,backup=str(backup.relative_to(R)))
   diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name));path.write_text(after)
 (P/'figure-insertion-015c.patch').write_text(''.join(diff))
 target.write_text(json.dumps(dict(status='passed',numericTests=10,responsiveCases=24,directlyViewedCurrentCaptures=8,scope='Eight reversible insertions only; all original prose/math/code/metadata preserved. Figure harness is not full article acceptance.',files=records),ensure_ascii=False,indent=2)+'\n')
 print('Eight reversible figure insertions;24 responsive cases;8 selected exact captures viewed.')

if __name__=='__main__':main()
