"""Remove an orphan punctuation line seen in the reviewed Chinese mobile figure."""
from pathlib import Path
import importlib.util,json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
archive=P/'figure-revisions-015b/before-caption-wrap';assert not archive.exists();archive.mkdir()
renderer=R/'scripts/render-policy-optimization-examples.py';shutil.copy2(renderer,archive/renderer.name)
old='b=0.2时精确方差为零，极小残差来自浮点舍入。';new='b=0.2：精确方差为零，残差来自舍入。'
s=renderer.read_text();assert s.count(old)==1;renderer.write_text(s.replace(old,new))
spec=importlib.util.spec_from_file_location('caption_fix',renderer);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
d=m.compute('reinforce')
for mobile in (False,True):
 path=R/'public/examples/generative/reinforce'/('zh'+('-mobile' if mobile else '')+'.svg')
 shutil.copy2(path,archive/path.name);path.write_text(m.render('reinforce',d,True,mobile))
(P/'figure-settings-015b-caption.json').write_text(json.dumps({'reinforce':{}},indent=2)+'\n')
(archive/'reason.md').write_text('直接查看reviewed中文手机图发现说明句句号独占一行。只缩短同义中文说明，保留数值、英文图和全部前版；不修改正文。\n')
