"""Reversible 015b corrections found by directly viewing the first captures."""
from pathlib import Path
import hashlib
import importlib.util
import json
import shutil

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
TOPICS=('policy-gradients','reinforce','actor-critic','advantage-estimation','trpo','ppo')


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    archive=P/'figure-revisions-015b/before-visual-corrections';assert not archive.exists()
    archive.mkdir()
    renderer=R/'scripts/render-policy-optimization-examples.py'
    paths=[renderer,R/'tests/test_policy_optimization_figures.py',R/'scripts/check-figure-group.mjs']
    paths += [p for t in TOPICS for p in (R/'public/examples/generative'/t).glob('*')]
    paths += [P/'drafts-015b'/t/(l+'.mdx') for t in TOPICS for l in ('en','zh')]
    with (P/'figure-inputs-015b-initial.json').open('x') as f:json.dump({str(p.relative_to(R)):sha(p) for p in paths},f,indent=2);f.write('\n')
    shutil.copy2(renderer,archive/renderer.name)
    revisions={
      '[0,1,-.05,.125]':'[0,1,-.05,.15]',
      "bi('Exact logit-gradient variance','精确logit梯度方差')":"bi('Logit-gradient variance / float arithmetic','logit梯度方差 / 浮点计算')",
      "bar('variance');num('mean_gradient'":"bar('variance');c.para(t('At b=0.2, exact variance is zero; the tiny residue is roundoff.', 'b=0.2时精确方差为零，极小残差来自浮点舍入。'));num('mean_gradient'",
      "num('biased_gradient_increment'":"c.heading('Separate case: zero logits','另例：三个logit为零');num('biased_gradient_increment'",
    }
    text=renderer.read_text()
    for old,new in revisions.items():assert text.count(old)==1,old;text=text.replace(old,new)
    renderer.write_text(text)
    spec=importlib.util.spec_from_file_location('policy_revised',renderer);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    changes=[]
    for topic in TOPICS:
        d=m.compute(topic);folder=R/'public/examples/generative'/topic
        outputs={folder/'data.json':json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'}
        for lang in ('en','zh'):
            for mobile in (False,True):outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')]=m.render(topic,d,lang=='zh',mobile)
        for path,value in outputs.items():
            if path.read_text()!=value:
                assert topic in TOPICS[:3]
                before=sha(path);dest=archive/topic/path.name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
                path.write_text(value);changes.append(dict(file=str(path.relative_to(R)),before=before,after=sha(path),backup=str(dest.relative_to(R))))
    (archive/'changes.json').write_text(json.dumps({'changes':changes,'reason':'PG axis tick rounded0.125 to0.12: widen upper bound to0.15. REINFORCE floating residue explained as roundoff instead of exact nonzero variance. Actor-critic0.225 bias now labeled a separate zero-logit example, not the fitted seed0 table.'},indent=2)+'\n')
    (P/'figure-settings-015b-reviewed.json').write_text(json.dumps({t:{} for t in TOPICS[:3]},indent=2)+'\n')
    print('Three groups revised from viewed captures; other three groups byte-identical.')


if __name__=='__main__':main()
