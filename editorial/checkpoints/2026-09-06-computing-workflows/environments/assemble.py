from pathlib import Path
import contextlib,io,json
p=Path(__file__).parent;code=(p/'example.py').read_text().rstrip();out=io.StringIO()
with contextlib.redirect_stdout(out):exec(code,{'__name__':'__main__'})
(p/'stdout.txt').write_text(out.getvalue())
for lang,title,description in [('en','Environments: identify the interpreter, then test the workload','Inspect real Python and distribution versions, create an empty virtual environment and separate identity checks from execution.'),('zh','环境与依赖管理：确认解释器，再测试任务','检查真实 Python 与发行包版本，创建空虚拟环境，区分身份核验和实际运行。')]:
 fm=dict(topic='environments',locale=lang,title=title,description=description,kind='engineering',level='beginner',sources=['python-venv-3-12','pip-repeatable-installs','python-importlib-metadata-3-12','pip-check'],version=1,review='written')
 body=(p/(lang+'.body.md')).read_text().replace('@@CODE@@','```python\n'+code+'\n```').replace('@@OUTPUT@@','```text\n'+out.getvalue().rstrip()+'\n```')
 (p/(lang+'.mdx')).write_text('---\n'+json.dumps(fm,ensure_ascii=False)+'\n---\n\n'+body)
