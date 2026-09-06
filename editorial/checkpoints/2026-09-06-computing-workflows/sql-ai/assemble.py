from pathlib import Path
import contextlib,io,json
p=Path(__file__).parent;code=(p/'example.py').read_text().rstrip();out=io.StringIO()
with contextlib.redirect_stdout(out):exec(code,{'__name__':'__main__'})
(p/'stdout.txt').write_text(out.getvalue())
for lang,title,description in [('en','SQL for AI data work: one row, one prediction','Build point-in-time features in SQLite while checking join multiplicity, late arrivals, missing history and labels.'),('zh','AI 数据工作的 SQL：一行对应一次预测','在真实 SQLite 中构造时点特征，检查连接重复、迟到数据、空历史与标签分离。')]:
 fm=dict(topic='sql-ai',locale=lang,title=title,description=description,kind='engineering',level='beginner',sources=['sqlite-select','sqlite-aggregate-functions','python-sqlite-3-12','sqlite-foreign-keys'],version=1,review='written')
 body=(p/(lang+'.body.md')).read_text().replace('@@CODE@@','```python\n'+code+'\n```').replace('@@OUTPUT@@','```text\n'+out.getvalue().rstrip()+'\n```')
 (p/(lang+'.mdx')).write_text('---\n'+json.dumps(fm,ensure_ascii=False)+'\n---\n\n'+body)
