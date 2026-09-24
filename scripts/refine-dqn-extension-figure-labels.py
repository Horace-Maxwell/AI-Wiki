"""Preserve initial figures and clarify fitted predictions, probability rows and color bounds."""
from pathlib import Path
import importlib.util
import json
import shutil

R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-015'
A = P / 'figure-revisions-015a/labels-and-range'
assert not A.exists()
A.mkdir(parents=True)
renderer = R / 'scripts/render-dqn-extension-examples.py'
tests = R / 'tests/test_dqn_extension_figures.py'
shutil.copy2(renderer,A/renderer.name)
shutil.copy2(tests,A/tests.name)
for topic in ['dueling-dqn','prioritized-replay']:
    shutil.copytree(R/'public/examples/generative'/topic,A/topic)
text = renderer.read_text()
edits = [
    ("g['fitted'] = grid(r['predictions'], [('s0','s0'),('s1','s1'),('s2','s2')], [('a0','a0'),('a1','a1'),('a2','a2')], [-4,4])",
     "g['fitted'] = grid(r['predictions'], [('s0','s0'),('s1','s1'),('s2','s2')], [('a0','a0'),('a1','a1'),('a2','a2')], [-5,5])"),
    ("        matrix('fitted');bar('value')", "        c.para(t('Matrix: fitted Q, not supplied targets.', '矩阵为拟合Q，不是给定目标。'))\n        matrix('fitted');bar('value')"),
    ("        matrix('updates')", "        c.para(t('Rows show the new sampling probabilities.', '各行显示更新后的抽样概率。'))\n        matrix('updates')"),
]
for old,new in edits:
    assert text.count(old)==1
    text=text.replace(old,new)
renderer.write_text(text)
text = tests.read_text()
old = "                value = grids[key]['values'][i][j]\n"
assert text.count(old)==1
tests.write_text(text.replace(old,old+"                self.assertGreaterEqual(value,grids[key]['domain'][0])\n                self.assertLessEqual(value,grids[key]['domain'][1])\n"))
spec=importlib.util.spec_from_file_location('reviewed_renderer',renderer)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
for topic in ['dueling-dqn','prioritized-replay']:
    d=m.compute(topic)
    folder=R/'public/examples/generative'/topic
    (folder/'data.json').write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    for lang in ['en','zh']:
        for mobile in [False,True]:
            (folder/(lang+('-mobile' if mobile else '')+'.svg')).write_text(m.render(topic,d,lang=='zh',mobile))
(A/'reason.json').write_text(json.dumps(dict(
    findings=['Dueling matrix should explicitly name fitted Q rather than letting the surrounding fixed-target heading imply supplied answers.',
              'Fitted maximum4.000014 exceeded the old color-domain4; use5 and test every value lies within its color domain.',
              'Replay update matrix needs an explicit sampling-probability label.'],
    evidence='Initial8 selected captures actually viewed; range check identified from actual fitted values. Earlier14-test run retained, no fabricated failing run.',
    preserved='Initial renderer, tests and both changed asset groups; numeric programs and article text unchanged.'),indent=2)+'\n')
settings=json.loads((P/'settings-015a.json').read_text())
with (P/'figure-settings-015a-reviewed.json').open('x') as f:
    json.dump({t:settings[t] for t in ['dueling-dqn','prioritized-replay']},f,ensure_ascii=False,indent=2);f.write('\n')
print('Two figure groups clarified; initial versions retained, other groups unchanged.')
