"""Archive directly viewed 015b captures and insert reversible bilingual figures."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
CAPTIONS={
 'policy-gradients':('Four trajectories check the score gradient against finite differences; changing gamma changes the start-state objective.','四条轨迹将得分梯度与有限差分对照；改变gamma也改变起点目标。'),
 'reinforce':('At p=0.8 the value baseline increases this one-step gradient variance; separate two-step runs retain every seed.','p=0.8时，价值基线增加了该单步例的梯度方差；另一个两步训练例保留全部种子。'),
 'actor-critic':('Termination and truncation give different TD errors; a high policy return can coexist with inaccurate state values.','真终止与截断给出不同TD误差；策略回报高时，部分状态值仍可能不准。'),
 'advantage-estimation':('Finite GAE retains endpoint bootstrap while cutting traces before a reset episode.','有限片段GAE保留末值自举，同时在重置前切断残差链。'),
 'trpo':('Exact contextual updates check measured KL; a rare state and a rejected full step expose two different limits.','精确上下文更新检查实际KL；稀有状态与被拒绝的完整步展示两种不同限制。'),
 'ppo':('Positive and negative advantages flatten opposite sides; one large update still overshoots the clipping interval.','正负优势在相反方向剪平；一次大步更新仍可越过剪切区间。')}


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    dest=P/'figure-evidence-015b';archive=P/'draft-revisions-015b/before-figures';target=P/'figure-insertion-015b.json'
    assert not dest.exists() and not archive.exists() and not target.exists()
    caches={k:Path('/private/tmp/aiwiki-015b-figures-'+k) for k in ('initial','reviewed','caption')}
    reports={k:json.loads((v/'report.json').read_text()) for k,v in caches.items()}
    for k,count in [('initial',36),('reviewed',18),('caption',6)]:
        assert reports[k]['status']=='passed' and len(reports[k]['results'])==count and not reports[k]['errors']
    assert (P/'figure-tests-015b-final.txt').read_text().rstrip().endswith('OK')
    dest.mkdir()
    for k,v in caches.items():shutil.copytree(v,dest/k)
    current=[];observations={}
    for topic in CAPTIONS:
        version='caption' if topic=='reinforce' else 'reviewed' if topic in ('policy-gradients','actor-critic') else 'initial'
        rows=[r for r in reports[version]['results'] if r['topic']==topic]
        assert len(rows)==6 and not any(r['clipped'] for r in rows)
        current.extend(dict(r,evidenceSet=version) for r in rows)
        observations[topic]=dict(reviewer='Single AI author',screenshots=[
            dict(file=version+'/'+topic+'-'+suffix+'.png',sha256=sha(caches[version]/(topic+'-'+suffix+'.png')),
                 method='Directly viewed this exact current capture; no PNG identity inferred from equal SVGs')
            for suffix in ('zh-390','en-1536')],
            observations='Checked text, chart ranges, signed values, branch/seed labels and mobile wrapping. PG axis now0.15; baseline roundoff explicitly explained; critic bias separated from fitted-state table. No clipping/overlap observed in selected current captures. Isolated harness is not full article acceptance.')
    (dest/'observations.json').write_text(json.dumps(observations,ensure_ascii=False,indent=2)+'\n')
    (dest/'report.json').write_text(json.dumps(dict(status='passed',results=current,errors=[],currentResponsiveCases=36,currentSelectedCapturesViewed=12,
        scope='Three unchanged groups use directly viewed initial captures, two use reviewed captures, REINFORCE uses caption captures. Browser plugin not available; installed Chrome through Playwright.'),indent=2)+'\n')
    records={};diff=[]
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-015b'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
            assert before.count(anchor)==1 and 'data-generative-figure' not in before
            height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
            block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            backup=archive/topic/path.name;backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,backup)
            name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block,backup=str(backup.relative_to(R)))
            diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
            path.write_text(after)
    (P/'figure-insertion-015b.patch').write_text(''.join(diff))
    target.write_text(json.dumps(dict(status='passed',numericTests=16,responsiveCases=36,directlyViewedCurrentCaptures=12,
        scope='Twelve reversible figure insertions only; original prose, math, programs, references and metadata retained.',files=records),ensure_ascii=False,indent=2)+'\n')
    names=json.loads((P/'figure-inputs-015b-initial.json').read_text())
    (P/'figure-inputs-015b-integrated.json').write_text(json.dumps({n:sha(R/n) for n in names},indent=2)+'\n')
    print('12 reversible insertions;36 current responsive cases;12 actual current captures viewed.')


if __name__=='__main__':main()
