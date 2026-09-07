from pathlib import Path
import contextlib,io,json
p=Path(__file__).parent;code=(p/'example.py').read_text().rstrip();out=io.StringIO()
with contextlib.redirect_stdout(out):exec(code,{'__name__':'__main__'})
(p/'stdout.txt').write_text(out.getvalue())
for lang,title,description in [('en','Git and reproducibility: retain the version that actually ran','Run a disposable Git experiment to distinguish committed snapshots, staged edits, ignored data and retained evidence.'),('zh','Git 与实验复现：保留实际运行的版本','运行一次性 Git 实验，区分提交快照、暂存改动、被忽略数据与可重建证据。')]:
 fm=dict(topic='git-reproducibility',locale=lang,title=title,description=description,kind='engineering',level='beginner',sources=['pro-git-three-states','git-diff-2-52','git-status','gitignore-2-52'],version=1,review='written')
 body=(p/(lang+'.body.md')).read_text().replace('@@CODE@@','```python\n'+code+'\n```').replace('@@OUTPUT@@','```text\n'+out.getvalue().rstrip()+'\n```')
 (p/(lang+'.mdx')).write_text('---\n'+json.dumps(fm,ensure_ascii=False)+'\n---\n\n'+body)
